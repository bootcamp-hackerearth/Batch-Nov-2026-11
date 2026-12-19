"""RET-CP-05 training exercise: build historical snapshots from MySQL raw tables and train LightGBM.
Run at the churn project root: python models/train_churn.py
This script does NOT modify existing MySQL tables and does NOT update the training API.
"""
import os
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from dotenv import load_dotenv
from lightgbm import LGBMClassifier, early_stopping
from sklearn.metrics import roc_auc_score
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / '.env')

# Do not hard-code secrets. Set DATABASE_URL in churn/.env, or use individual credentials.
url = os.getenv('DATABASE_URL')
if not url:
    user = os.getenv('MYSQL_USER', 'root')
    password = os.getenv('MYSQL_PASSWORD')
    if password is None:
        raise RuntimeError('Set DATABASE_URL or MYSQL_PASSWORD in churn/.env')
    url = URL.create('mysql+pymysql', username=user, password=password,
                     host=os.getenv('MYSQL_HOST', 'localhost'),
                     database=os.getenv('MYSQL_DATABASE', 'churn_db'))

engine = create_engine(url)
with engine.connect() as conn:
    customers = pd.read_sql(text('SELECT customer_id, signup_date FROM customer'), conn)
    orders = pd.read_sql(text('SELECT customer_id, order_datetime, net_amount, discount_pct FROM orders'), conn)
    emails = pd.read_sql(text('SELECT customer_id, campaign_month, opened FROM email_event'), conn)
    apps = pd.read_sql(text('SELECT customer_id, activity_month, sessions FROM app_activity_month'), conn)
    loyalty = pd.read_sql(text('SELECT customer_id, points_balance, updated_on FROM loyalty_account'), conn)
engine.dispose()

for df, col in [(customers, 'signup_date'), (orders, 'order_datetime'),
                (emails, 'campaign_month'), (apps, 'activity_month'),
                (loyalty, 'updated_on')]:
    df[col] = pd.to_datetime(df[col])

customers = customers.set_index('customer_id').sort_index()
ids = customers.index
rows = []
# Monthly end-of-day snapshots; last one has 90 days of future observation in dataset.
for day in pd.date_range('2024-06-30', '2026-03-31', freq='ME'):
    end = day + pd.Timedelta(days=1)  # exclusive: midnight following snapshot date
    window365 = orders[(orders.order_datetime >= end - pd.Timedelta(days=365)) &
                       (orders.order_datetime < end)]
    window90 = orders[(orders.order_datetime >= end - pd.Timedelta(days=90)) &
                     (orders.order_datetime < end)]
    before = orders[orders.order_datetime < end]
    future = orders[(orders.order_datetime >= end) &
                    (orders.order_datetime < end + pd.Timedelta(days=90))]

    # Only customers signed up on or before snapshot date are included.
    active_ids = customers.index[customers.signup_date < end]
    snap = pd.DataFrame(index=active_ids)
    last = before.groupby('customer_id').order_datetime.max()
    snap['recency_days'] = (end - last.reindex(active_ids)).dt.days
    snap['frequency_365d'] = window365.groupby('customer_id').size().reindex(active_ids, fill_value=0)
    snap['monetary_365d'] = window365.groupby('customer_id').net_amount.sum().reindex(active_ids, fill_value=0)
    snap['avg_basket_365d'] = (snap['monetary_365d'] /
                               snap['frequency_365d'].replace(0, np.nan)).fillna(0)
    discounts = window90.assign(discounted=window90.discount_pct > 0)
    snap['share_discount_orders_90d'] = discounts.groupby('customer_id').discounted.mean().reindex(active_ids).fillna(0)

    email90 = emails[(emails.campaign_month >= end - pd.Timedelta(days=90)) &
                     (emails.campaign_month < end)]
    snap['email_open_rate_90d'] = email90.groupby('customer_id').opened.mean().reindex(active_ids).fillna(0)

    # The source stores monthly session totals, not daily data. This is the
    # latest COMPLETE calendar month's sessions, a proxy for 30-day sessions.
    current_month = day.to_period('M').start_time
    monthly = apps[apps.activity_month == current_month]
    snap['app_sessions_30d'] = monthly.groupby('customer_id').sessions.sum().reindex(active_ids, fill_value=0)

    # Loyalty source only has one dated balance per customer. Do not leak future
    # account balances into earlier snapshots.
    eligible_loyalty = loyalty[loyalty.updated_on < end]
    snap['loyalty_points_balance'] = eligible_loyalty.groupby('customer_id').points_balance.last().reindex(active_ids)

    # The at-risk / churn label: at least one order in previous 365 days and
    # zero orders in following 90 days (don't use future data as features).
    n_future = future.groupby('customer_id').size().reindex(active_ids, fill_value=0)
    snap['label_churn'] = ((snap['frequency_365d'] > 0) & (n_future == 0)).astype(int)
    snap = snap[snap.frequency_365d > 0].copy()  # eligible histories only
    snap['snapshot_date'] = day.date()
    snap['customer_id'] = snap.index
    rows.append(snap.reset_index(drop=True))

features = pd.concat(rows, ignore_index=True)
output = ROOT / 'data'
output.mkdir(exist_ok=True)
features.to_csv(output / 'training_snapshots.csv', index=False)
print('Snapshot rows:', len(features))
print('Overall churn counts:', features.label_churn.value_counts().to_dict())

# Purge windows so the 90-day label horizons never cross into validation/test.
month = pd.to_datetime(features.snapshot_date)
train = features[month <= '2025-06-30']
valid = features[(month >= '2025-10-01') & (month <= '2025-11-30')]
test = features[(month >= '2026-02-01') & (month <= '2026-03-31')]
cols = ['recency_days', 'frequency_365d', 'monetary_365d',
        'avg_basket_365d', 'share_discount_orders_90d',
        'email_open_rate_90d', 'app_sessions_30d']
for name, section in [('train', train), ('validation', valid), ('test', test)]:
    counts = section.label_churn.value_counts().to_dict()
    print(f'{name}: {len(section)} rows, labels {counts}')
    if len(section) == 0 or section.label_churn.nunique() < 2:
        raise ValueError(f'{name} is empty or has only one label class; cannot evaluate AUC')

X_train = train[cols].fillna(0)
X_valid = valid[cols].fillna(0)
X_test = test[cols].fillna(0)
y_train, y_valid, y_test = train.label_churn, valid.label_churn, test.label_churn

model = LGBMClassifier(n_estimators=500, learning_rate=0.05, class_weight='balanced',
                       random_state=42, verbosity=-1)
model.fit(X_train, y_train, eval_set=[(X_valid, y_valid)], eval_metric='auc',
          callbacks=[early_stopping(30, first_metric_only=True, verbose=False)])
prob = model.predict_proba(X_test)[:, 1]
auc = roc_auc_score(y_test, prob)
k = max(1, int(np.ceil(len(prob) * 0.1)))
top_idx = np.argsort(-prob)[:k]
precision_top_decile = float(y_test.iloc[top_idx].mean())
print(f'Test AUC: {auc:.4f}')
print(f'Test top-decile precision: {precision_top_decile:.4f}')
artifact = output / 'churn_model.joblib'
joblib.dump({'model': model, 'features': cols, 'snapshot_method': 'month-end'}, artifact)
print('Saved:', artifact)
print('NOTE: Not yet integrated into Flask trainingruns, model_registry, or scoring API.')
