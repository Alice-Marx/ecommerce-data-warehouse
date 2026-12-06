USE ecommerce_dw;

MSCK REPAIR TABLE ods_user_snapshot;
MSCK REPAIR TABLE ods_product_snapshot;
MSCK REPAIR TABLE ods_order;
MSCK REPAIR TABLE ods_order_item;
MSCK REPAIR TABLE ods_payment;
MSCK REPAIR TABLE ods_refund;
MSCK REPAIR TABLE ods_user_event;

MSCK REPAIR TABLE dim_date;
MSCK REPAIR TABLE fact_order_item;
MSCK REPAIR TABLE fact_payment;
MSCK REPAIR TABLE fact_refund;
MSCK REPAIR TABLE fact_user_event;
