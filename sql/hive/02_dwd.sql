CREATE DATABASE IF NOT EXISTS ecommerce_dw;
USE ecommerce_dw;

CREATE TABLE IF NOT EXISTS dim_user (
    user_sk BIGINT,
    user_id STRING,
    user_name STRING,
    gender STRING,
    birth_date STRING,
    province STRING,
    city STRING,
    member_level STRING,
    register_channel STRING,
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN
)
COMMENT 'User dimension with SCD2 history'
STORED AS PARQUET
LOCATION '${warehouse_base}/dwd/dim_user';

CREATE TABLE IF NOT EXISTS dim_product (
    product_sk BIGINT,
    product_id STRING,
    product_name STRING,
    category_id STRING,
    category_name STRING,
    brand_id STRING,
    brand_name STRING,
    price DECIMAL(18,2),
    cost DECIMAL(18,2),
    valid_from DATE,
    valid_to DATE,
    is_current BOOLEAN
)
COMMENT 'Product dimension with SCD2 history'
STORED AS PARQUET
LOCATION '${warehouse_base}/dwd/dim_product';

CREATE TABLE IF NOT EXISTS dim_date (
    date_sk INT,
    date_value DATE,
    year INT,
    month INT,
    day INT,
    week_of_year INT,
    day_of_week INT,
    is_weekend BOOLEAN
)
COMMENT 'Standard date dimension'
PARTITIONED BY (dt STRING)
STORED AS PARQUET
LOCATION '${warehouse_base}/dwd/dim_date';

CREATE TABLE IF NOT EXISTS dim_channel (
    channel_sk INT,
    channel_code STRING,
    channel_name STRING,
    channel_type STRING
)
COMMENT 'Order channel dimension'
STORED AS PARQUET
LOCATION '${warehouse_base}/dwd/dim_channel';

CREATE TABLE IF NOT EXISTS fact_order_item (
    order_item_id STRING,
    order_id STRING,
    user_sk BIGINT,
    product_sk BIGINT,
    date_sk INT,
    channel_sk INT,
    order_status STRING,
    quantity INT,
    unit_price DECIMAL(18,2),
    discount_amount DECIMAL(18,2),
    item_pay_amount DECIMAL(18,2),
    item_cost_amount DECIMAL(18,2),
    order_time TIMESTAMP,
    created_at TIMESTAMP
)
COMMENT 'Order item fact at order-item grain'
PARTITIONED BY (dt STRING)
STORED AS PARQUET
LOCATION '${warehouse_base}/dwd/fact_order_item';

CREATE TABLE IF NOT EXISTS fact_payment (
    payment_id STRING,
    order_id STRING,
    user_sk BIGINT,
    date_sk INT,
    pay_amount DECIMAL(18,2),
    pay_channel STRING,
    pay_status STRING,
    pay_time TIMESTAMP
)
COMMENT 'Payment fact at payment grain'
PARTITIONED BY (dt STRING)
STORED AS PARQUET
LOCATION '${warehouse_base}/dwd/fact_payment';

CREATE TABLE IF NOT EXISTS fact_refund (
    refund_id STRING,
    order_item_id STRING,
    order_id STRING,
    user_sk BIGINT,
    date_sk INT,
    refund_amount DECIMAL(18,2),
    refund_status STRING,
    refund_time TIMESTAMP
)
COMMENT 'Refund fact at refund grain'
PARTITIONED BY (dt STRING)
STORED AS PARQUET
LOCATION '${warehouse_base}/dwd/fact_refund';

CREATE TABLE IF NOT EXISTS fact_user_event (
    event_id STRING,
    user_sk BIGINT,
    product_sk BIGINT,
    date_sk INT,
    event_type STRING,
    event_amount DECIMAL(18,2),
    session_id STRING,
    event_time TIMESTAMP
)
COMMENT 'User behavior fact at event grain'
PARTITIONED BY (dt STRING)
STORED AS PARQUET
LOCATION '${warehouse_base}/dwd/fact_user_event';
