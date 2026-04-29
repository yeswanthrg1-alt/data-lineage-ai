-- Example: Financial data pipeline with CTEs
WITH raw_transactions AS (
    SELECT
        t.transaction_id,
        t.account_id,
        t.amount,
        t.transaction_date,
        t.transaction_type,
        a.customer_id,
        a.account_type
    FROM transactions t
    JOIN accounts a ON t.account_id = a.account_id
    WHERE t.transaction_date >= DATEADD(day, -90, CURRENT_DATE)
),

customer_aggregates AS (
    SELECT
        r.customer_id,
        COUNT(r.transaction_id)     AS total_transactions,
        SUM(r.amount)               AS total_volume,
        AVG(r.amount)               AS avg_transaction,
        MAX(r.transaction_date)     AS last_transaction_date
    FROM raw_transactions r
    GROUP BY r.customer_id
),

risk_flagged AS (
    SELECT
        ca.customer_id,
        ca.total_transactions,
        ca.total_volume,
        ca.avg_transaction,
        CASE
            WHEN ca.total_volume > 50000 THEN 'HIGH'
            WHEN ca.total_volume > 10000 THEN 'MEDIUM'
            ELSE 'LOW'
        END AS risk_tier
    FROM customer_aggregates ca
    JOIN customer_profile cp ON ca.customer_id = cp.customer_id
)

INSERT INTO analytics.customer_risk_summary
SELECT * FROM risk_flagged;
