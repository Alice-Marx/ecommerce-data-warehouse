# 数仓建模设计

## 1. 建模方法

项目采用 **维度建模**，以星型模型组织数仓：

- 事实表：描述业务事件及可加度量。
- 维度表：描述业务对象及分析角度。
- 汇总表：面向主题预聚合，降低查询成本。

业务过程与粒度：

| 业务过程 | 事实表 | 粒度 |
|---|---|---|
| 下单 | `fact_order_item` | 一行一个订单明细 |
| 支付 | `fact_payment` | 一行一条支付流水 |
| 退款 | `fact_refund` | 一行一条退款流水 |
| 用户行为 | `fact_user_event` | 一行一个行为事件 |

## 2. ODS 表

ODS 表名与源文件对应：

- `ods_user_snapshot`：用户日快照。
- `ods_product_snapshot`：商品日快照。
- `ods_order`：订单主表。
- `ods_order_item`：订单明细。
- `ods_payment`：支付流水。
- `ods_refund`：退款流水。
- `ods_user_event`：行为事件。

所有 ODS 表至少包含：

- `dt`：业务日期分区。
- `ingest_time`：入库时间。
- `source_system`：来源系统。
- `batch_id`：批次标识。

## 3. DWD 维度表

### 3.1 `dim_user`

- 代理键：`user_sk BIGINT`
- 业务键：`user_id STRING`
- 属性：`user_name`、`gender`、`birth_date`、`province`、`city`、`member_level`、`register_channel`
- SCD2：`valid_from DATE`、`valid_to DATE`、`is_current BOOLEAN`

### 3.2 `dim_product`

- 代理键：`product_sk BIGINT`
- 业务键：`product_id STRING`
- 属性：`product_name`、`category_id`、`category_name`、`brand_id`、`brand_name`、`price DECIMAL(18,2)`、`cost DECIMAL(18,2)`
- SCD2：`valid_from DATE`、`valid_to DATE`、`is_current BOOLEAN`

### 3.3 `dim_date`

- 代理键：`date_sk INT`，格式 `yyyyMMdd`
- 属性：`date_value`、`year`、`month`、`day`、`week_of_year`、`day_of_week`、`is_weekend`

### 3.4 `dim_channel`

- 代理键：`channel_sk INT`
- 业务键：`channel_code`
- 属性：`channel_name`、`channel_type`

## 4. DWD 事实表

### 4.1 `fact_order_item`

度量：

- `quantity INT`
- `unit_price DECIMAL(18,2)`
- `discount_amount DECIMAL(18,2)`
- `item_pay_amount DECIMAL(18,2)`
- `item_cost_amount DECIMAL(18,2)`

外键：

- `user_sk`、`product_sk`、`date_sk`、`channel_sk`

退化维度：

- `order_id`、`order_item_id`

约束：`order_item_id` 唯一；`quantity > 0`；金额非负。

### 4.2 `fact_payment`

度量：

- `pay_amount DECIMAL(18,2)`

外键：

- `user_sk`、`order_id`、`date_sk`

属性：`payment_id`、`pay_channel`、`pay_status`。

约束：`payment_id` 唯一；成功支付金额与订单实付一致。

### 4.3 `fact_refund`

度量：

- `refund_amount DECIMAL(18,2)`

外键：

- `user_sk`、`order_item_id`、`date_sk`

属性：`refund_id`、`refund_status`。

约束：单笔退款不超过订单明细实付；累计退款不超过订单实付。

### 4.4 `fact_user_event`

度量：

- `event_amount DECIMAL(18,2)`，仅支付事件有金额。

外键：

- `user_sk`、`product_sk`、`date_sk`

退化维度：`event_id`、`session_id`、`event_type`。

## 5. DWS 主题表

### 5.1 `dws_trade_day`

粒度：一天。

指标：`gmv`、`order_count`、`paid_order_count`、`pay_amount`、`refund_amount`、`buyer_count`、`item_count`。

### 5.2 `dws_user_day`

粒度：用户 + 天。

指标：`order_count`、`pay_amount`、`refund_amount`、`event_count`、`view_count`、`cart_count`。

### 5.3 `dws_product_day`

粒度：商品 + 天。

指标：`sale_quantity`、`gmv`、`pay_amount`、`refund_amount`、`buyer_count`。

### 5.4 `dws_user_profile`

粒度：用户。

指标：`last_order_time`、`order_count_90d`、`pay_amount_90d`、`rfm_score`、`user_segment`。

## 6. ADS 应用表

### 6.1 `ads_sales_daily`

面向经营日报，包含：

- 日期、GMV、实付、退款、订单数、成交买家数、客单价、支付转化率、退款率。

### 6.2 `ads_category_sales`

粒度：日期 + 一级类目。

指标：`gmv`、`pay_amount`、`sale_quantity`、`category_sales_ratio`。

### 6.3 `ads_user_rfm`

输出用户价值分层：

- 重要价值用户
- 重要发展用户
- 重要保持用户
- 重要挽留用户
- 一般用户

### 6.4 `ads_realtime_5min`

粒度：5 分钟窗口。

指标：`view_count`、`cart_count`、`order_count`、`pay_count`、`pay_amount`。

## 7. 关键设计取舍

### 为什么订单明细是核心事实表？

订单主表无法表达多商品订单，直接按订单计算商品类目销售会重复计量。订单明细粒度可以自然汇总到订单、用户、商品、类目和日期。

### 为什么支付与退款单独建事实表？

支付可能多次尝试，退款可能部分退款、多次退款。独立事实表能保留真实业务过程，避免把订单、支付、退款不同粒度混入一张宽表。

### 为什么需要 SCD2？

用户会员等级、所在城市、商品价格都会变化。如果维度只保留当前值，历史订单会按当前属性归因，导致分析失真。SCD2 通过有效期保留历史版本。

### 为什么设置 DWS？

ADS 直接扫描 DWD 会导致重复聚合和口径分裂。DWS 沉淀通用主题指标，ADS 只做轻量封装与展示。
