-- 1. Churn labels by snapshot date
SELECT
    snapshot_date,
    COUNT(*) AS customer_count,
    COUNT(label_churn) AS labeled_customer_count,
    SUM(CASE WHEN label_churn = TRUE THEN 1 ELSE 0 END) AS churned_customer_count
FROM snapshot_feature
GROUP BY snapshot_date
ORDER BY snapshot_date;

-- 2. Snapshot feature averages by date
SELECT
    snapshot_date,
    AVG(recency_days) AS average_recency_days,
    AVG(frequency_365d) AS average_frequency_365d,
    AVG(monetary_365d) AS average_monetary_365d,
    AVG(avg_basket_365d) AS average_basket_365d
FROM snapshot_feature
GROUP BY snapshot_date
ORDER BY snapshot_date;

-- 3. Latest churn score for each customer
SELECT
    customer_id,
    score_date,
    churn_probability,
    reason_1,
    reason_2,
    reason_3,
    model_version
FROM (
    SELECT
        customer_id,
        score_date,
        churn_probability,
        reason_1,
        reason_2,
        reason_3,
        model_version,
        ROW_NUMBER() OVER (
            PARTITION BY customer_id
            ORDER BY score_date DESC
        ) AS rn
    FROM score
) AS ranked_scores
WHERE rn = 1
ORDER BY churn_probability DESC;

-- 4. Score volume and average risk by date and model version
SELECT
    score_date,
    model_version,
    COUNT(*) AS scored_customer_count,
    AVG(churn_probability) AS average_churn_probability,
    MAX(churn_probability) AS highest_churn_probability
FROM score
GROUP BY score_date, model_version
ORDER BY score_date DESC, model_version;

-- 5. Most common recorded score reasons
SELECT
    reason,
    COUNT(*) AS reason_count
FROM (
    SELECT reason_1 AS reason FROM score WHERE reason_1 IS NOT NULL
    UNION ALL
    SELECT reason_2 AS reason FROM score WHERE reason_2 IS NOT NULL
    UNION ALL
    SELECT reason_3 AS reason FROM score WHERE reason_3 IS NOT NULL
) AS score_reasons
GROUP BY reason
ORDER BY reason_count DESC, reason;

-- 6. Model metrics compared with the baseline
SELECT
    model_version,
    trained_at,
    auc_test,
    precision_top_decile,
    baseline_precision_top_decile,
    precision_top_decile - baseline_precision_top_decile AS precision_improvement
FROM model_registry
ORDER BY trained_at DESC;

-- 7. Campaign assignment counts by treatment and control group
SELECT
    c.campaign_id,
    c.min_probability,
    c.control_pct,
    COUNT(ja.customer_id) AS assigned_customer_count,
    SUM(CASE WHEN LOWER(ja.`group`) = 'treatment' THEN 1 ELSE 0 END) AS treatment_count,
    SUM(CASE WHEN LOWER(ja.`group`) = 'control' THEN 1 ELSE 0 END) AS control_count
FROM campaign AS c
LEFT JOIN journey_assignment AS ja
    ON ja.campaign_id = c.campaign_id
GROUP BY c.campaign_id, c.min_probability, c.control_pct
ORDER BY c.campaign_id;

-- 8. Retention outcomes by campaign and group
SELECT
    campaign_id,
    LOWER(`group`) AS assignment_group,
    COUNT(*) AS assigned_customer_count,
    COUNT(retained_90d) AS customers_with_retention_result,
    SUM(CASE WHEN retained_90d = TRUE THEN 1 ELSE 0 END) AS retained_customer_count,
    COALESCE(
        SUM(CASE WHEN retained_90d = TRUE THEN 1 ELSE 0 END)
        / NULLIF(COUNT(retained_90d), 0),
        0
    ) AS retention_rate
FROM journey_assignment
GROUP BY campaign_id, LOWER(`group`)
ORDER BY campaign_id, assignment_group;

-- 9. Campaign uplift using completed retention outcomes
SELECT
    campaign_id,
    treatment_retention_rate,
    control_retention_rate,
    treatment_retention_rate - control_retention_rate AS uplift
FROM (
    SELECT
        campaign_id,
        COALESCE(
            SUM(CASE WHEN LOWER(`group`) = 'treatment' AND retained_90d = TRUE THEN 1 ELSE 0 END)
            / NULLIF(SUM(CASE WHEN LOWER(`group`) = 'treatment' AND retained_90d IS NOT NULL THEN 1 ELSE 0 END), 0),
            0
        ) AS treatment_retention_rate,
        COALESCE(
            SUM(CASE WHEN LOWER(`group`) = 'control' AND retained_90d = TRUE THEN 1 ELSE 0 END)
            / NULLIF(SUM(CASE WHEN LOWER(`group`) = 'control' AND retained_90d IS NOT NULL THEN 1 ELSE 0 END), 0),
            0
        ) AS control_retention_rate
    FROM journey_assignment
    GROUP BY campaign_id
) AS campaign_rates
ORDER BY campaign_id;

-- 10. Customers at or above the campaign creation default risk threshold
WITH latest_snapshots AS (
    SELECT
        customer_id,
        snapshot_date,
        recency_days,
        monetary_365d,
        ROW_NUMBER() OVER (
            PARTITION BY customer_id
            ORDER BY snapshot_date DESC
        ) AS rn
    FROM snapshot_feature
),
latest_scores AS (
    SELECT
        customer_id,
        score_date,
        churn_probability,
        reason_1,
        ROW_NUMBER() OVER (
            PARTITION BY customer_id
            ORDER BY score_date DESC
        ) AS rn
    FROM score
)
SELECT
    ls.customer_id,
    ls.snapshot_date,
    ls.recency_days,
    ls.monetary_365d,
    sc.score_date,
    sc.churn_probability,
    sc.reason_1
FROM latest_snapshots AS ls
JOIN latest_scores AS sc
    ON sc.customer_id = ls.customer_id
WHERE ls.rn = 1
  AND sc.rn = 1
  AND sc.churn_probability >= 0.60
ORDER BY sc.churn_probability DESC;
