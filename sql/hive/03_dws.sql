CREATE DATABASE IF NOT EXISTS ecommerce_dw;
USE ecommerce_dw;

CREATE TABLE IF NOT EXISTS dws_trade_day (
    gmv DECIMAL(20,2),
    order_count BIGINT,
    paid_order_count BIGINT,
    pay_amount DECIMAL(20,2),
    refund_amount DECIMAL(20,2),
    buyer_count BIGINT,
    item_count BIGINT
)
COMMENT 'Daily trade summary'
PARTITIONED BY (dt STRING)
STORED AS PARQUET
LOCATION '${warehouse_base}/dws/trade_day';

CREATE TABLE IF NOT EXISTS dws_user_day (
    order_count BIGINT,
    pay_amount DECIMAL(20,2),
    refund_amount DECIMAL(20,2),
    event_count BIGINT,
    view_count BIGINT,
    cart_count BIGINT
)
COMMENT 'User daily summary'
PARTITIONED BY (dt STRING)
STORED AS PARQUET
LOCATION '${warehouse_base}/dws/user_day';

CREATE TABLE IF NOT EXISTS dws_product_day (
    sale_quantity BIGINT,
    gmv DECIMAL(20,2),
    pay_amount DECIMAL(20,2),
    refund_amount DECIMAL(20,2),
    buyer_count BIGINT
)
COMMENT 'Product daily summary'
PARTITIONED BY (dt STRING)
STORED AS PARQUET
LOCATION '${warehouse_base}/dws/product_day';

CREATE TABLE IF NOT EXISTS dws_user_profile (
    user_sk BIGINT,
    last_order_time TIMESTAMP,
    recency_days INT,
    order_count_90d BIGINT,
    pay_amount_90d DECIMAL(20,2),
    r_score INT,
    f_score INT,
    m_score INT,
    rfm_score STRING,
    user_segment STRING
)
COMMENT 'User RFM profile'
PARTITIONED BY (dt STRING)
STORED AS PARQUET
LOCATION '${warehouse_base}/dws/user_profile';

INSERT OVERWRITE TABLE dws_trade_day PARTITION (dt)
SELECT
    coalesce(o.gmv, 0) AS gmv,
    coalesce(o.order_count, 0) AS order_count,
    coalesce(o.paid_order_count, 0) AS paid_order_count,
    coalesce(o.pay_amount, 0) AS pay_amount,
    coalesce(r.refund_amount, 0) AS refund_amount,
    coalesce(o.buyer_count, 0) AS buyer_count,
    coalesce(o.item_count, 0) AS item_count,
    coalesce(o.dt, r.dt) AS dt
FROM (
    SELECT
        dt,
        sum(unit_price * quantity) AS gmv,
        count(DISTINCT order_id) AS order_count,
        count(DISTINCT CASE WHEN item_pay_amount > 0 THEN order_id END) AS paid_order_count,
        sum(item_pay_amount) AS pay_amount,
        count(DISTINCT user_sk) AS buyer_count,
        sum(quantity) AS item_count
    FROM fact_order_item
    WHERE order_status IN ('COMPLETED', 'SHIPPED', 'PAID')
    GROUP BY dt
) o
FULL OUTER JOIN (
    SELECT dt, sum(refund_amount) AS refund_amount
    FROM fact_refund
    WHERE refund_status = 'SUCCESS'
    GROUP BY dt
) r ON o.dt = r.dt;

INSERT OVERWRITE TABLE dws_user_day PARTITION (dt)
SELECT
    coalesce(o.user_sk, e.user_sk) AS user_sk,
    coalesce(o.order_count, 0) AS order_count,
    coalesce(o.pay_amount, 0) AS pay_amount,
    coalesce(r.refund_amount, 0) AS refund_amount,
    coalesce(e.event_count, 0) AS event_count,
    coalesce(e.view_count, 0) AS view_count,
    coalesce(e.cart_count, 0) AS cart_count,
    coalesce(o.dt, e.dt) AS dt
FROM (
    SELECT user_sk, dt, count(DISTINCT order_id) AS order_count, sum(item_pay_amount) AS pay_amount
    FROM fact_order_item
    WHERE order_status IN ('COMPLETED', 'SHIPPED', 'PAID')
    GROUP BY user_sk, dt
) o
FULL OUTER JOIN (
    SELECT
        user_sk,
        dt,
        count(*) AS event_count,
        sum(CASE WHEN event_type = 'view' THEN 1 ELSE 0 END) AS view_count,
        sum(CASE WHEN event_type = 'cart' THEN 1 ELSE 0 END) AS cart_count
    FROM fact_user_event
    GROUP BY user_sk, dt
) e ON o.user_sk = e.user_sk AND o.dt = e.dt
LEFT JOIN (
    SELECT user_sk, dt, sum(refund_amount) AS refund_amount
    FROM fact_refund
    WHERE refund_status = 'SUCCESS'
    GROUP BY user_sk, dt
) r ON coalesce(o.user_sk, e.user_sk) = r.user_sk AND coalesce(o.dt, e.dt) = r.dt;

INSERT OVERWRITE TABLE dws_product_day PARTITION (dt)
SELECT
    o.product_sk,
    sum(o.quantity) AS sale_quantity,
    sum(o.unit_price * o.quantity) AS gmv,
    sum(o.item_pay_amount) AS pay_amount,
    count(DISTINCT o.user_sk) AS buyer_count,
    coalesce(r.refund_amount, 0) AS refund_amount,
    o.dt
FROM fact_order_item o
LEFT JOIN (
    SELECT oi.product_sk, rf.dt, sum(rf.refund_amount) AS refund_amount
    FROM fact_refund rf
    JOIN fact_order_item oi ON rf.order_item_id = oi.order_item_id
    WHERE rf.refund_status = 'SUCCESS'
    GROUP BY oi.product_sk, rf.dt
) r ON o.product_sk = r.product_sk AND o.dt = r.dt
WHERE o.order_status IN ('COMPLETED', 'SHIPPED', 'PAID')
GROUP BY o.product_sk, o.dt, r.refund_amount;

INSERT OVERWRITE TABLE dws_user_profile PARTITION (dt)
WITH reference_date AS (
    SELECT max(to_date(dt)) AS ref_date FROM dws_trade_day
), user_stats AS (
    SELECT
        f.user_sk,
        max(f.order_time) AS last_order_time,
        count(DISTINCT f.order_id) AS order_count_90d,
        sum(f.item_pay_amount) AS pay_amount_90d
    FROM fact_order_item f
    CROSS JOIN reference_date r
    WHERE f.order_status IN ('COMPLETED', 'SHIPPED', 'PAID')
      AND f.dt >= date_sub(r.ref_date, 90)
    GROUP BY f.user_sk
), scored AS (
    SELECT
        us.*,
        datediff(r.ref_date, to_date(us.last_order_time)) AS recency_days,
        ntile(5) OVER (ORDER BY us.last_order_time ASC) AS r_score,
        ntile(5) OVER (ORDER BY us.order_count_90d ASC) AS f_score,
        ntile(5) OVER (ORDER BY us.pay_amount_90d ASC) AS m_score
    FROM user_stats us
    CROSS JOIN reference_date r
)
SELECT
    s.user_sk,
    s.last_order_time,
    s.recency_days,
    s.order_count_90d,
    s.pay_amount_90d,
    s.r_score,
    s.f_score,
    s.m_score,
    concat(s.r_score, s.f_score, s.m_score) AS rfm_score,
    CASE
        WHEN s.r_score >= 4 AND s.f_score >= 4 AND s.m_score >= 4 THEN '重要价值用户'
        WHEN s.r_score >= 4 AND s.f_score <= 2 THEN '重要发展用户'
        WHEN s.r_score <= 2 AND s.f_score >= 4 THEN '重要保持用户'
        WHEN s.r_score <= 2 AND s.f_score <= 2 THEN '重要挽留用户'
        ELSE '一般用户'
    END AS user_segment,
    date_format(r.ref_date, 'yyyy-MM-dd') AS dt
FROM scored s
CROSS JOIN reference_date r;
