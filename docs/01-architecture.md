# 企业级电商数仓与 AI 指标问答平台架构设计

## 1. 项目定位

本项目是一个面向企业交付场景的电商数仓与 AI 指标问答平台，覆盖数据接入、离线数仓建模、实时计算、数据质量、任务调度、AI 问答、可视化和多环境部署的完整链路。

技术分工：

- **Python**：模拟数据生成、本地数据质量校验、任务编排、Kafka 事件生产。
- **Java 8 + Flink**：实时行为与交易事件清洗、5 分钟窗口聚合、实时指标输出。
- **Scala 2.12 + Spark 3.5**：离线 ODS/DWD/DWS/ADS 建模、SCD2 维表、增量事实表。
- **Hive SQL / Spark SQL**：数仓表结构、指标计算、分层模型落地。
- **Airflow**：离线任务依赖调度与失败重试。
- **AI Service**：企业模型/演示占位双模式，基于演示指标回答数仓与经营问题。

> 项目默认使用模拟数据，不依赖真实企业数据。大数据组件可通过 Docker Compose 启动；本地也可以只运行 Python 数据生成与质量校验。

## 2. 业务范围

核心业务对象：

- 用户：注册信息、地域、会员等级、注册渠道。
- 商品：类目、品牌、售价、成本。
- 订单与订单明细：下单、支付、取消、完成。
- 支付与退款：支付渠道、支付金额、退款金额。
- 用户行为：浏览、加购、下单、支付。

核心分析主题：

- 销售与经营日报。
- 用户日活跃与转化漏斗。
- 商品销售排行与类目结构。
- 用户 RFM 分层与复购分析。
- 实时交易监控与异常告警。

## 3. 总体架构

```mermaid
flowchart LR
    A[Python Mock Data] --> B[ODS Raw Layer]
    A --> C[Kafka Event Topic]
    C --> D[Java Flink Realtime Job]
    D --> E[Realtime 5min Metrics]
    B --> F[Scala Spark DWD Job]
    F --> G[DWD Detail Layer]
    G --> H[DWS Summary Layer]
    H --> I[ADS Application Layer]
    I --> J[BI / Analytics Dashboard]
    I --> M[AI Metric QA Service]
    K[Airflow DAG] --> B
    K --> F
    K --> H
    K --> I
    L[Data Quality Rules] --> B
    L --> G
    L --> I
```

## 4. 数仓分层

### ODS：贴源层

保留源系统原始字段，承担 landing 与审计职责。按 `dt` 分区，记录批次号与入库时间，不做过度清洗。

### DWD：明细事实层

完成清洗、去重、标准化、维度关联与事实粒度确认。核心事实表：

- `fact_order_item`：订单明细粒度。
- `fact_payment`：支付流水粒度。
- `fact_refund`：退款流水粒度。
- `fact_user_event`：用户行为事件粒度。

核心维度表：

- `dim_user`：用户维度，SCD2。
- `dim_product`：商品维度，SCD2。
- `dim_date`：日期维度。
- `dim_channel`：渠道维度。

### DWS：主题汇总层

按主题和常用粒度聚合，控制 ADS 重复计算。核心表：

- `dws_trade_day`：交易日汇总。
- `dws_user_day`：用户日汇总。
- `dws_product_day`：商品日汇总。
- `dws_user_profile`：用户当前画像与 RFM 标签。

### ADS：应用层

面向具体应用输出可消费指标：

- `ads_sales_daily`：经营日报。
- `ads_category_sales`：类目销售分析。
- `ads_user_rfm`：用户价值分层。
- `ads_realtime_5min`：实时 5 分钟经营指标。

## 5. 关键建模原则

1. **先定粒度，再建事实表**：订单明细、支付、退款分别建表，避免一张宽表混用多种粒度。
2. **事实表存度量，维度表存描述**：金额、数量进入事实表，用户属性、商品属性进入维度表。
3. **使用代理键**：`*_sk` 作为数仓代理键，业务主键用于源系统追踪。
4. **SCD2 处理缓慢变化维**：用户等级、地域、商品价格变化保留历史版本。
5. **指标统一口径**：GMV、实付、退款、成交买家数等通过指标字典统一。
6. **幂等与可重跑**：离线任务按分区覆盖，实时任务使用事件 ID 去重与水位线处理乱序。
7. **数据质量前置**：主键、外键、金额守恒、状态一致性在进入 DWD 前校验。

## 6. 批次与增量设计

- 离线数据按天分区，字段统一为 `dt=yyyy-MM-dd`。
- ODS 采用追加或覆盖当日分区，具体由源数据交付方式决定。
- DWD 事实表按 `dt` 动态分区覆盖，保证任务重跑幂等。
- 维度表通过 `valid_from`、`valid_to`、`is_current` 保存 SCD2 历史。
- Parquet 分区写入后执行 `MSCK REPAIR TABLE`，确保 Hive 元数据可以发现分区。
- 实时任务采用事件时间、5 分钟滚动窗口、允许 2 分钟迟到，并按事件 ID 去重。

## 7. 数据流示例

1. Python 生成 31 天用户、商品、订单、支付、退款与行为数据。
2. ODS 表按天接收 CSV/Parquet 数据。
3. Scala Spark 作业清洗 ODS，生成 SCD2 维度与 DWD 事实表。
4. Spark SQL 聚合生成 DWS 主题宽表。
5. Spark SQL 基于 DWS 输出 ADS 应用指标。
6. Java Flink 作业消费 Kafka 事件，输出 5 分钟实时指标。
7. Airflow 按日调度离线任务，数据质量失败时阻断下游。
