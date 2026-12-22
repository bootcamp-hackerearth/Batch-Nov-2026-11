"""Reproducible evaluation script against RET-CP-05_churn_dataset.sql (SQLite loader + time-split eval)."""

from __future__ import annotations

import argparse
import json
import re
import sqlite3
from datetime import date, timedelta
from pathlib import Path
from typing import Any

from sklearn.metrics import average_precision_score, f1_score, precision_score, recall_score, roc_auc_score

from churn.config import ACTIVE_DAYS, CHURN_DAYS, PROMOTION_LIFT, RANDOM_SEED, SCORE_THRESHOLD
from churn.features.snapshot_feature import SnapshotFeature
from churn.models.classifiers import BaselineChurnModel, LightGBMChurnClassifier, top_decile_precision
from churn.models.model_registry import time_split_snapshots

DEFAULT_SNAPSHOT_DATES: list[str] = [
    "2024-06-30",
    "2024-09-30",
    "2024-12-31",
    "2025-03-31",
    "2025-06-30",
    "2025-09-30",
    "2025-12-31",
    "2026-03-31",
]

# Excludes loyalty_points_balance intentionally because loyalty_account.updated_on is 2026-06-01 only (leakage risk).
HISTORICAL_FEATURES: list[str] = [
    "recency_days",
    "frequency_365d",
    "monetary_365d",
    "avg_basket_365d",
    "share_discount_orders_90d",
    "email_open_rate_90d",
    "app_sessions_30d",
]


def load_dump_into_sqlite(sql_path: Path) -> sqlite3.Connection:
    """Load RET-CP-05_churn_dataset.sql into an in-memory SQLite database."""
    raw = sql_path.read_text(encoding="utf-8")
    conn = sqlite3.connect(":memory:")
    cur = conn.cursor()

    cur.executescript(
        """
        CREATE TABLE product_category (
          category_id INTEGER PRIMARY KEY,
          category_name TEXT NOT NULL
        );
        CREATE TABLE customer (
          customer_id INTEGER PRIMARY KEY,
          mobile_hash TEXT NOT NULL,
          signup_date TEXT NOT NULL,
          age_band TEXT,
          region TEXT,
          marketing_consent INTEGER NOT NULL
        );
        CREATE TABLE orders (
          order_id INTEGER PRIMARY KEY,
          customer_id INTEGER NOT NULL,
          order_datetime TEXT NOT NULL,
          store_id TEXT NOT NULL,
          category_id INTEGER NOT NULL,
          net_amount REAL NOT NULL,
          discount_pct REAL NOT NULL DEFAULT 0,
          FOREIGN KEY (customer_id) REFERENCES customer(customer_id),
          FOREIGN KEY (category_id) REFERENCES product_category(category_id)
        );
        CREATE INDEX idx_orders_customer_date ON orders (customer_id, order_datetime);
        CREATE TABLE email_event (
          email_id INTEGER PRIMARY KEY AUTOINCREMENT,
          customer_id INTEGER NOT NULL,
          campaign_month TEXT NOT NULL,
          opened INTEGER NOT NULL,
          UNIQUE (customer_id, campaign_month),
          FOREIGN KEY (customer_id) REFERENCES customer(customer_id)
        );
        CREATE TABLE app_activity_month (
          customer_id INTEGER NOT NULL,
          activity_month TEXT NOT NULL,
          sessions INTEGER NOT NULL,
          PRIMARY KEY (customer_id, activity_month),
          FOREIGN KEY (customer_id) REFERENCES customer(customer_id)
        );
        CREATE TABLE loyalty_account (
          customer_id INTEGER PRIMARY KEY,
          points_balance INTEGER NOT NULL,
          tier TEXT NOT NULL,
          updated_on TEXT NOT NULL,
          FOREIGN KEY (customer_id) REFERENCES customer(customer_id)
        );
        """
    )

    for block in re.findall(r"(INSERT INTO .*?;)", raw, re.S):
        cur.execute(block)
    conn.commit()
    return conn


def build_historical_snapshots(
    conn: sqlite3.Connection,
    snapshot_dates: list[str] = DEFAULT_SNAPSHOT_DATES,
    active_days: int = ACTIVE_DAYS,
    churn_days: int = CHURN_DAYS,
) -> list[SnapshotFeature]:
    """Compute leak-free point-in-time snapshots across `snapshot_dates`.

    Explicitly excludes `loyalty_account` because its `updated_on` column is a single
    future date (`2026-06-01`).
    """
    cur = conn.cursor()
    customer_ids = [row[0] for row in cur.execute("SELECT customer_id FROM customer ORDER BY customer_id")]

    orders_by_cust: dict[int, list[tuple[date, float, bool]]] = {}
    for cid, dt_str, amt, disc in cur.execute(
        "SELECT customer_id, substr(order_datetime, 1, 10), net_amount, discount_pct FROM orders"
    ):
        orders_by_cust.setdefault(cid, []).append((date.fromisoformat(dt_str), float(amt), float(disc) > 0.0))

    emails_by_cust: dict[int, list[tuple[date, int]]] = {}
    for cid, m_str, opened in cur.execute(
        "SELECT customer_id, campaign_month, opened FROM email_event"
    ):
        emails_by_cust.setdefault(cid, []).append((date.fromisoformat(m_str), int(opened)))

    app_by_cust: dict[int, list[tuple[date, int]]] = {}
    for cid, m_str, sessions in cur.execute(
        "SELECT customer_id, activity_month, sessions FROM app_activity_month"
    ):
        app_by_cust.setdefault(cid, []).append((date.fromisoformat(m_str), int(sessions)))

    snapshots: list[SnapshotFeature] = []
    for snap_str in snapshot_dates:
        d = date.fromisoformat(snap_str)
        active_start = d - timedelta(days=active_days)
        window_90_start = d - timedelta(days=90)
        window_30_start = d - timedelta(days=30)
        future_end = d + timedelta(days=churn_days)

        for cid in customer_ids:
            cust_orders = orders_by_cust.get(cid, [])
            active_orders = [o for o in cust_orders if active_start <= o[0] <= d]
            if not active_orders:
                continue

            has_future_order = any(d < o[0] <= future_end for o in cust_orders)
            label_churn = 0 if has_future_order else 1

            last_dt = max(o[0] for o in active_orders)
            recency_days = (d - last_dt).days
            freq_365 = len(active_orders)
            mon_365 = round(sum(o[1] for o in active_orders), 2)
            avg_basket = round(mon_365 / freq_365, 2)

            orders_90 = [o for o in active_orders if window_90_start <= o[0] <= d]
            share_disc_90 = (
                round(sum(1 for o in orders_90 if o[2]) / len(orders_90), 4)
                if orders_90
                else 0.0
            )

            cust_emails = [
                opened for m_dt, opened in emails_by_cust.get(cid, []) if window_90_start <= m_dt <= d
            ]
            email_open_90 = round(sum(cust_emails) / len(cust_emails), 4) if cust_emails else 0.0

            app_sessions_30 = sum(
                sess for m_dt, sess in app_by_cust.get(cid, []) if window_30_start <= m_dt <= d
            )

            snapshots.append(
                SnapshotFeature(
                    customer_id=str(cid),
                    snapshot_date=snap_str,
                    recency_days=recency_days,
                    frequency_365d=freq_365,
                    monetary_365d=mon_365,
                    avg_basket_365d=avg_basket,
                    share_discount_orders_90d=share_disc_90,
                    email_open_rate_90d=email_open_90,
                    app_sessions_30d=app_sessions_30,
                    loyalty_points_balance=0,  # excluded from HISTORICAL_FEATURES to avoid leakage
                    label_churn=label_churn,
                )
            )
    return snapshots


def _compute_metrics(
    name: str, y_true: list[int], probs: list[float], threshold: float = SCORE_THRESHOLD
) -> dict[str, Any]:
    preds = [1 if p >= threshold else 0 for p in probs]
    return {
        "model": name,
        "roc_auc": round(float(roc_auc_score(y_true, probs)), 4),
        "pr_auc": round(float(average_precision_score(y_true, probs)), 4),
        "top_decile_precision": round(float(top_decile_precision(y_true, probs)), 4),
        "precision_at_threshold": round(float(precision_score(y_true, preds, zero_division=0)), 4),
        "recall_at_threshold": round(float(recall_score(y_true, preds, zero_division=0)), 4),
        "f1_at_threshold": round(float(f1_score(y_true, preds, zero_division=0)), 4),
        "prob_min": round(float(min(probs)), 4),
        "prob_mean": round(float(sum(probs) / len(probs)), 4),
        "prob_max": round(float(max(probs)), 4),
        "share_ge_threshold": round(float(sum(preds) / len(preds)), 4),
    }


def run_evaluation(
    sql_path: Path,
    train_cutoff: str = "2025-12-31",
    output_dir: Path = Path("artifacts"),
) -> dict[str, Any]:
    """Run full SQLite load -> point-in-time feature build -> time-split model evaluation."""
    conn = load_dump_into_sqlite(sql_path)
    snapshots = build_historical_snapshots(conn)
    train_snaps, _, test_snaps = time_split_snapshots(snapshots, train_cutoff=train_cutoff)

    y_train = [s.label_churn for s in train_snaps]
    y_test = [s.label_churn for s in test_snaps]

    baseline = BaselineChurnModel()
    base_probs = baseline.predict_proba(test_snaps)
    base_metrics = _compute_metrics("BaselineChurnModel", y_test, base_probs, threshold=SCORE_THRESHOLD)

    clf = LightGBMChurnClassifier(
        model_version="dump-eval-v1",
        features=HISTORICAL_FEATURES,
        random_state=RANDOM_SEED,
    ).fit(train_snaps)
    ml_probs = clf.predict_proba(test_snaps)
    ml_backend = "lightgbm.LGBMClassifier" if clf.using_lightgbm else "logistic_regression_fallback"
    ml_metrics = _compute_metrics(f"LightGBMChurnClassifier ({ml_backend})", y_test, ml_probs, threshold=SCORE_THRESHOLD)

    lift_abs = round(ml_metrics["top_decile_precision"] - base_metrics["top_decile_precision"], 4)
    lift_ratio = (
        round(ml_metrics["top_decile_precision"] / base_metrics["top_decile_precision"], 4)
        if base_metrics["top_decile_precision"] > 0
        else None
    )

    summary: dict[str, Any] = {
        "dataset": str(sql_path.name),
        "active_days": ACTIVE_DAYS,
        "churn_days": CHURN_DAYS,
        "threshold": SCORE_THRESHOLD,
        "features_used": HISTORICAL_FEATURES,
        "excluded_feature_note": "loyalty_account excluded (updated_on=2026-06-01 only, would leak future info).",
        "regime_shift_note": "Churn rate shifts from ~9-11% (<= 2025-03-31) to ~23-25% (>= 2025-06-30).",
        "train_cutoff": train_cutoff,
        "train_rows": len(train_snaps),
        "train_positive_rate": round(sum(y_train) / len(y_train), 4),
        "test_rows": len(test_snaps),
        "test_positive_rate": round(sum(y_test) / len(y_test), 4),
        "ml_backend": ml_backend,
        "baseline": base_metrics,
        "ml_model": ml_metrics,
        "r03_top_decile_lift_abs": lift_abs,
        "r03_top_decile_lift_ratio": lift_ratio,
        "r03_passed": (lift_abs >= PROMOTION_LIFT) or (lift_ratio is not None and lift_ratio >= 1.10),
    }

    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / "eval_summary.json"
    md_path = output_dir / "eval_summary.md"
    json_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    md = (
        f"# RET-CP-05 Churn Dataset Evaluation Summary\n\n"
        f"- **Dataset:** `{summary['dataset']}`\n"
        f"- **Train split:** `<= {train_cutoff}` ({summary['train_rows']} rows, positive rate `{summary['train_positive_rate']:.2%}`)\n"
        f"- **Test split:** `> {train_cutoff}` ({summary['test_rows']} rows, positive rate `{summary['test_positive_rate']:.2%}`)\n"
        f"- **ML backend:** `{ml_backend}`\n"
        f"- **Threshold:** `{SCORE_THRESHOLD}`\n"
        f"- **Leakage guardrail:** {summary['excluded_feature_note']}\n"
        f"- **Regime shift note:** {summary['regime_shift_note']}\n\n"
        f"| Model | ROC-AUC | PR-AUC | Top-Decile Prec | Precision@{SCORE_THRESHOLD} | Recall@{SCORE_THRESHOLD} | F1@{SCORE_THRESHOLD} | Prob Min | Prob Mean | Prob Max | Share >= {SCORE_THRESHOLD} |\n"
        f"|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|\n"
        f"| {base_metrics['model']} | {base_metrics['roc_auc']} | {base_metrics['pr_auc']} | {base_metrics['top_decile_precision']} | {base_metrics['precision_at_threshold']} | {base_metrics['recall_at_threshold']} | {base_metrics['f1_at_threshold']} | {base_metrics['prob_min']} | {base_metrics['prob_mean']} | {base_metrics['prob_max']} | {base_metrics['share_ge_threshold']:.2%} |\n"
        f"| {ml_metrics['model']} | {ml_metrics['roc_auc']} | {ml_metrics['pr_auc']} | {ml_metrics['top_decile_precision']} | {ml_metrics['precision_at_threshold']} | {ml_metrics['recall_at_threshold']} | {ml_metrics['f1_at_threshold']} | {ml_metrics['prob_min']} | {ml_metrics['prob_mean']} | {ml_metrics['prob_max']} | {ml_metrics['share_ge_threshold']:.2%} |\n\n"
        f"- **R-03 Top-Decile Lift (abs):** `{lift_abs:+.4f}` | **Ratio:** `{lift_ratio}` | **Passed:** `{summary['r03_passed']}`\n"
    )
    md_path.write_text(md, encoding="utf-8")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate churn models on RET-CP-05_churn_dataset.sql")
    parser.add_argument("--sql", default="RET-CP-05_churn_dataset.sql", help="Path to SQL dump")
    parser.add_argument("--train-cutoff", default="2025-12-31", help="ISO cutoff date for training split")
    parser.add_argument("--output-dir", default="artifacts", help="Directory for JSON/Markdown reports")
    args = parser.parse_args()

    summary = run_evaluation(Path(args.sql), train_cutoff=args.train_cutoff, output_dir=Path(args.output_dir))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
