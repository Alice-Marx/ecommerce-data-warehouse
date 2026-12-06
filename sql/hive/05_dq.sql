CREATE DATABASE IF NOT EXISTS ecommerce_dw;
USE ecommerce_dw;

CREATE TABLE IF NOT EXISTS data_quality_result (
    rule_name STRING,
    actual_value BIGINT,
    expected_value BIGINT,
    status STRING
)
PARTITIONED BY (batch_dt STRING)
STORED AS PARQUET
LOCATION '${warehouse_base}/dq/result';

INSERT OVERWRITE TABLE data_quality_result PARTITION (batch_dt = '${batch_date}')
SELECT 'duplicate_order_item_id', count(*) - count(DISTINCT order_item_id), 0,
       CASE WHEN count(*) = count(DISTINCT order_item_id) THEN 'PASS' ELSE 'FAIL' END
FROM fact_order_item
UNION ALL
SELECT 'orphan_order_item_user', count(*), 0,
       CASE WHEN count(*) = 0 THEN 'PASS' ELSE 'FAIL' END
FROM fact_order_item f
LEFT JOIN dim_user u ON f.user_sk = u.user_sk
WHERE u.user_sk IS NULL
UNION ALL
SELECT 'orphan_order_item_product', count(*), 0,
       CASE WHEN count(*) = 0 THEN 'PASS' ELSE 'FAIL' END
FROM fact_order_item f
LEFT JOIN dim_product p ON f.product_sk = p.product_sk
WHERE p.product_sk IS NULL
UNION ALL
SELECT 'negative_order_item_amount', count(*), 0,
       CASE WHEN count(*) = 0 THEN 'PASS' ELSE 'FAIL' END
FROM fact_order_item
WHERE item_pay_amount < 0 OR discount_amount < 0 OR quantity <= 0
UNION ALL
SELECT 'refund_exceeds_item_payment', count(*), 0,
       CASE WHEN count(*) = 0 THEN 'PASS' ELSE 'FAIL' END
FROM (
    SELECT order_item_id, sum(refund_amount) AS refund_amount
    FROM fact_refund
    WHERE refund_status = 'SUCCESS'
    GROUP BY order_item_id
) r
JOIN fact_order_item o ON r.order_item_id = o.order_item_id
WHERE r.refund_amount > o.item_pay_amount
UNION ALL
SELECT 'order_item_count_mismatch', abs(o.cnt - f.cnt), 0,
       CASE WHEN o.cnt = f.cnt THEN 'PASS' ELSE 'FAIL' END
FROM (SELECT count(*) AS cnt FROM ods_order_item) o
CROSS JOIN (SELECT count(*) AS cnt FROM fact_order_item) f
UNION ALL
SELECT 'payment_count_mismatch', abs(o.cnt - f.cnt), 0,
       CASE WHEN o.cnt = f.cnt THEN 'PASS' ELSE 'FAIL' END
FROM (SELECT count(*) AS cnt FROM ods_payment) o
CROSS JOIN (SELECT count(*) AS cnt FROM fact_payment) f
UNION ALL
SELECT 'refund_count_mismatch', abs(o.cnt - f.cnt), 0,
       CASE WHEN o.cnt = f.cnt THEN 'PASS' ELSE 'FAIL' END
FROM (SELECT count(*) AS cnt FROM ods_refund) o
CROSS JOIN (SELECT count(*) AS cnt FROM fact_refund) f
UNION ALL
SELECT 'event_count_mismatch', abs(o.cnt - f.cnt), 0,
       CASE WHEN o.cnt = f.cnt THEN 'PASS' ELSE 'FAIL' END
FROM (SELECT count(*) AS cnt FROM ods_user_event) o
CROSS JOIN (SELECT count(*) AS cnt FROM fact_user_event) f
UNION ALL
SELECT 'scd2_user_overlap', count(*), 0,
       CASE WHEN count(*) = 0 THEN 'PASS' ELSE 'FAIL' END
FROM dim_user a
JOIN dim_user b
  ON a.user_id = b.user_id
 AND a.user_sk < b.user_sk
 AND a.valid_from <= b.valid_to
 AND b.valid_from <= a.valid_to;
