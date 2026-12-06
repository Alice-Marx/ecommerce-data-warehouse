CREATE DATABASE IF NOT EXISTS ecommerce_dw;
USE ecommerce_dw;

CREATE TABLE IF NOT EXISTS ads_sales_daily (
    gmv DECIMAL(20,2),
    pay_amount DECIMAL(20,2),
    refund_amount DECIMAL(20,2),
    order_count BIGINT,
    paid_order_count BIGINT,
    buyer_count BIGINT,
    aov DECIMAL(20,2),
    refund_rate DECIMAL(10,4),
    pay_conversion_rate DECIMAL(10,4)
)
COMMENT 'Application daily sales report'
PARTITIONED BY (dt STRING)
STORED AS PARQUET
LOCATION '${warehouse_base}/ads/sales_daily';

CREATE TABLE IF NOT EXISTS ads_category_sales (
    category_id STRING,
    category_name STRING,
    gmv DECIMAL(20,2),
    pay_amount DECIMAL(20,2),
    sale_quantity BIGINT,
    category_sales_ratio DECIMAL(10,4)
)
COMMENT 'Application category sales report'
PARTITIONED BY (dt STRING)
STORED AS PARQUET
LOCATION '${warehouse_base}/ads/category_sales';

CREATE TABLE IF NOT EXISTS ads_user_rfm (
    user_sk BIGINT,
    last_order_time TIMESTAMP,
    recency_days INT,
    order_count_90d BIGINT,
    pay_amount_90d DECIMAL(20,2),
    rfm_score STRING,
    user_segment STRING
)
COMMENT 'Application user RFM segmentation'
PARTITIONED BY (dt STRING)
STORED AS PARQUET
LOCATION '${warehouse_base}/ads/user_rfm';

CREATE TABLE IF NOT EXISTS ads_realtime_5min (
    window_start TIMESTAMP,
    window_end TIMESTAMP,
    view_count BIGINT,
    cart_count BIGINT,
    order_count BIGINT,
    pay_count BIGINT,
    pay_amount DECIMAL(20,2)
)
COMMENT 'Realtime five-minute metrics produced by Flink'
PARTITIONED BY (dt STRING)
STORED AS PARQUET
LOCATION '${warehouse_base}/ads/realtime_5min';

INSERT OVERWRITE TABLE ads_sales_daily PARTITION (dt)
SELECT
    gmv,
    pay_amount,
    refund_amount,
    order_count,
    paid_order_count,
    buyer_count,
    CASE WHEN paid_order_count > 0 THEN pay_amount / paid_order_count ELSE 0 END AS aov,
    CASE WHEN pay_amount > 0 THEN refund_amount / pay_amount ELSE 0 END AS refund_rate,
    CASE WHEN order_count > 0 THEN paid_order_count / order_count ELSE 0 END AS pay_conversion_rate,
    dt
FROM dws_trade_day;

INSERT OVERWRITE TABLE ads_category_sales PARTITION (dt)
SELECT
    p.category_id,
    p.category_name,
    sum(o.unit_price * o.quantity) AS gmv,
    sum(o.item_pay_amount) AS pay_amount,
    sum(o.quantity) AS sale_quantity,
    sum(o.item_pay_amount) / sum(sum(o.item_pay_amount)) OVER (PARTITION BY o.dt) AS category_sales_ratio,
    o.dt
FROM fact_order_item o
JOIN dim_product p ON o.product_sk = p.product_sk
WHERE o.order_status IN ('COMPLETED', 'SHIPPED', 'PAID')
GROUP BY o.dt, p.category_id, p.category_name;

INSERT OVERWRITE TABLE ads_user_rfm PARTITION (dt)
SELECT
    user_sk,
    last_order_time,
    recency_days,
    order_count_90d,
    pay_amount_90d,
    rfm_score,
    user_segment,
    dt
FROM dws_user_profile;
