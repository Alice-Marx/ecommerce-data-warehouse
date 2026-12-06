CREATE DATABASE IF NOT EXISTS ecommerce_dw;
USE ecommerce_dw;

CREATE EXTERNAL TABLE IF NOT EXISTS ods_user_snapshot (
    snapshot_date STRING,
    user_id STRING,
    user_name STRING,
    gender STRING,
    birth_date STRING,
    province STRING,
    city STRING,
    member_level STRING,
    register_channel STRING,
    register_time STRING
)
COMMENT 'Raw daily user snapshot'
PARTITIONED BY (dt STRING)
STORED AS PARQUET
LOCATION '${warehouse_base}/ods/user_snapshot';

CREATE EXTERNAL TABLE IF NOT EXISTS ods_product_snapshot (
    snapshot_date STRING,
    product_id STRING,
    product_name STRING,
    category_id STRING,
    category_name STRING,
    brand_id STRING,
    brand_name STRING,
    price DECIMAL(18,2),
    cost DECIMAL(18,2)
)
COMMENT 'Raw daily product snapshot'
PARTITIONED BY (dt STRING)
STORED AS PARQUET
LOCATION '${warehouse_base}/ods/product_snapshot';

CREATE EXTERNAL TABLE IF NOT EXISTS ods_order (
    order_id STRING,
    user_id STRING,
    order_status STRING,
    order_channel STRING,
    order_time STRING,
    pay_time STRING,
    total_amount DECIMAL(18,2),
    discount_amount DECIMAL(18,2),
    pay_amount DECIMAL(18,2),
    province STRING,
    city STRING
)
COMMENT 'Raw order header'
PARTITIONED BY (dt STRING)
STORED AS PARQUET
LOCATION '${warehouse_base}/ods/order';

CREATE EXTERNAL TABLE IF NOT EXISTS ods_order_item (
    order_item_id STRING,
    order_id STRING,
    user_id STRING,
    product_id STRING,
    quantity INT,
    unit_price DECIMAL(18,2),
    discount_amount DECIMAL(18,2),
    item_pay_amount DECIMAL(18,2),
    created_at STRING
)
COMMENT 'Raw order item'
PARTITIONED BY (dt STRING)
STORED AS PARQUET
LOCATION '${warehouse_base}/ods/order_item';

CREATE EXTERNAL TABLE IF NOT EXISTS ods_payment (
    payment_id STRING,
    order_id STRING,
    user_id STRING,
    pay_amount DECIMAL(18,2),
    pay_time STRING,
    pay_channel STRING,
    pay_status STRING
)
COMMENT 'Raw payment transaction'
PARTITIONED BY (dt STRING)
STORED AS PARQUET
LOCATION '${warehouse_base}/ods/payment';

CREATE EXTERNAL TABLE IF NOT EXISTS ods_refund (
    refund_id STRING,
    order_item_id STRING,
    order_id STRING,
    user_id STRING,
    refund_amount DECIMAL(18,2),
    refund_time STRING,
    refund_status STRING
)
COMMENT 'Raw refund transaction'
PARTITIONED BY (dt STRING)
STORED AS PARQUET
LOCATION '${warehouse_base}/ods/refund';

CREATE EXTERNAL TABLE IF NOT EXISTS ods_user_event (
    event_id STRING,
    event_time STRING,
    user_id STRING,
    product_id STRING,
    event_type STRING,
    amount DECIMAL(18,2),
    session_id STRING
)
COMMENT 'Raw user behavior event'
PARTITIONED BY (dt STRING)
STORED AS PARQUET
LOCATION '${warehouse_base}/ods/user_event';
