CREATE TABLE ecommerce_events (
    event_id STRING,
    event_ts BIGINT,
    user_id STRING,
    product_id STRING,
    event_type STRING,
    amount DOUBLE,
    session_id STRING,
    event_time AS TO_TIMESTAMP_LTZ(event_ts, 3),
    WATERMARK FOR event_time AS event_time - INTERVAL '2' SECOND
) WITH (
    'connector' = 'kafka',
    'topic' = 'ecommerce_events',
    'properties.bootstrap.servers' = 'kafka:9092',
    'properties.group.id' = 'flink-sql-realtime-metrics',
    'scan.startup.mode' = 'earliest-offset',
    'format' = 'json'
);

CREATE TABLE realtime_metrics_5min (
    window_start TIMESTAMP(3),
    window_end TIMESTAMP(3),
    view_count BIGINT,
    cart_count BIGINT,
    order_count BIGINT,
    pay_count BIGINT,
    pay_amount DOUBLE,
    dt STRING
) WITH (
    'connector' = 'kafka',
    'topic' = 'ecommerce_realtime_metrics',
    'properties.bootstrap.servers' = 'kafka:9092',
    'value.format' = 'json'
);

INSERT INTO realtime_metrics_5min
SELECT
    window_start,
    window_end,
    SUM(CASE WHEN event_type = 'view' THEN 1 ELSE 0 END) AS view_count,
    SUM(CASE WHEN event_type = 'cart' THEN 1 ELSE 0 END) AS cart_count,
    SUM(CASE WHEN event_type = 'order' THEN 1 ELSE 0 END) AS order_count,
    SUM(CASE WHEN event_type = 'pay' THEN 1 ELSE 0 END) AS pay_count,
    SUM(CASE WHEN event_type = 'pay' THEN amount ELSE 0 END) AS pay_amount,
    DATE_FORMAT(window_start, 'yyyy-MM-dd') AS dt
FROM TABLE(
    TUMBLE(TABLE ecommerce_events, DESCRIPTOR(event_time), INTERVAL '5' MINUTE)
)
GROUP BY window_start, window_end;
