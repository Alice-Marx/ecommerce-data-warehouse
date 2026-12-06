<h1 align="center">企业级电商数仓与 AI 指标问答平台</h1>

<p align="center">
  <strong>覆盖数据接入、分层建模、离线/实时计算、数据质量、任务调度、AI 问答、可视化与多环境部署。</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Java-8-007396?logo=openjdk&logoColor=white" alt="Java 8">
  <img src="https://img.shields.io/badge/Scala-2.12-DC322F?logo=scala&logoColor=white" alt="Scala 2.12">
  <img src="https://img.shields.io/badge/Spark-3.5-E25A1C?logo=apachespark&logoColor=white" alt="Spark 3.5">
  <img src="https://img.shields.io/badge/Flink-1.18-E6526F?logo=apacheflink&logoColor=white" alt="Flink 1.18">
  <img src="https://img.shields.io/badge/Kafka-7C4DFF?logo=apachekafka&logoColor=white" alt="Kafka">
  <img src="https://img.shields.io/badge/Airflow-017CEE?logo=apacheairflow&logoColor=white" alt="Airflow">
  <img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="License MIT">
  <img src="https://github.com/Alice-Marx/ecommerce-data-warehouse/actions/workflows/ci.yml/badge.svg" alt="CI">
</p>

<p align="center">
  <a href="#-核心能力">核心能力</a> ·
  <a href="#-架构设计">架构设计</a> ·
  <a href="#-快速开始">快速开始</a> ·
  <a href="#-ai-数仓助手">AI 助手</a> ·
  <a href="#-部署模式">部署模式</a> ·
  <a href="#-文档导航">文档导航</a>
</p>

<p align="center">
  <a href="https://www.jianweilimarx.top/ecommerce-data-warehouse/"><strong>🚀 打开在线演示</strong></a>
</p>

> **项目定位**：面向企业交付场景的电商数仓与 AI 指标问答平台。代码与配置覆盖完整离线/实时链路、数据质量、调度、安全和多环境部署；公网演示仅使用生成数据，AI 默认运行 placeholder 模式。

---

## ✨ 核心能力

- **完整四层数仓**：ODS 贴源、DWD 明细、DWS 主题汇总、ADS 应用指标。
- **规范维度建模**：订单明细为核心事实，支付、退款、用户行为独立建模。
- **SCD2 历史维表**：用户与商品属性变化保留历史版本，支持按业务发生时间正确归因。
- **统一指标口径**：GMV、实付、退款、客单价、转化率、RFM 分层。
- **离线 ETL**：Scala + Spark 完成清洗、去重、维度关联、事实表构建与动态分区写入。
- **实时计算**：Java + Flink + Kafka 实现事件去重、水位线、5 分钟窗口聚合。
- **数据质量**：主键、外键、金额守恒、退款上限、SCD2 重叠、ODS/DWD 行数对账。
- **任务调度**：Airflow 编排离线任务，支持依赖、重试和串行执行。
- **AI 指标问答**：企业模型与演示占位双模式，支持环境变量密钥、请求限制和数据边界。
- **可视化展示**：经营 KPI、销售趋势、类目/商品排行、RFM 分层、行为漏斗和 AI 聊天面板。
- **多环境部署**：本地验证、高配置服务器完整部署、公网展示服务器裁剪部署。

## 🏗 架构设计

```mermaid
flowchart LR
    A[业务数据 / 生成数据] --> B[ODS 贴源层]
    A --> C[Kafka Event Topic]
    C --> D[Java Flink Realtime Job]
    D --> E[Realtime 5min Metrics]

    B --> F[Scala Spark DWD Job]
    F --> G[DWD 明细层]
    G --> H[DWS 主题汇总层]
    H --> I[ADS 应用层]
    I --> J[BI / Analytics Dashboard]
    I --> M[AI Metric QA Service]

    K[Airflow DAG] --> B
    K --> F
    K --> H
    K --> I

    L[Data Quality] --> B
    L --> G
    L --> I
    L --> M
```

### 技术分工

| 技术 | 平台职责 |
|---|---|
| **Python** | 数据生成、质量校验、ODS 装载、Kafka 生产、流水线编排、AI 服务 |
| **Java 8 + Flink** | 实时事件去重、事件时间水位线、5 分钟窗口聚合、Kafka Sink |
| **Scala 2.12 + Spark** | SCD2 维度、事实表构建、Parquet 动态分区 |
| **Hive SQL / Spark SQL** | 数仓 DDL、DWS/ADS 指标计算 |
| **Airflow** | 离线任务依赖、重试与串行执行 |
| **AI Service** | 企业模型/演示占位双模式、指标上下文、安全限制 |
| **Maven / Docker** | Java/Scala 构建、容器化部署与环境编排 |

## 🎯 能力矩阵：完整项目与公网演示

项目代码按完整功能交付，公网演示只做运行裁剪，不降低仓库功能标准。

| 能力 | GitHub 完整项目 | 公网演示 |
|---|---|---|
| ODS/DWD/DWS/ADS 离线数仓 | 包含 | 展示模型与结果 |
| Scala + Spark ETL | 包含 | 不运行重任务 |
| Java + Flink + Kafka 实时链路 | 包含 | 不运行 |
| Airflow 调度 | 包含 | 展示 DAG |
| AI 指标问答 | 支持真实模型 | placeholder 占位 |
| 数据 | 支持生成数据与企业数据接入扩展 | 仅生成数据 |
| 部署配置 | `deploy/prod/` | `deploy/aliyun/` |

## 🗂 目录结构

```text
ecommerce-data-warehouse/
├── .github/workflows/          # GitHub Actions CI
├── airflow/dags/               # Airflow 每日调度 DAG
├── ai_service/                 # AI 指标问答服务（企业模型 / 演示占位）
├── dashboard/                  # 可视化展示页 + AI 聊天面板
├── deploy/
│   ├── aliyun/                 # 公网展示服务器部署
│   └── prod/                   # 高配置服务器完整部署
├── docs/                       # 架构、建模、指标、质量、交付与部署文档
├── offline-spark-scala/        # Scala Spark 模块
├── realtime-flink-java/        # Java Flink 模块
├── scripts/                    # 构建、本地运行、Flink 提交脚本
├── sql/
│   ├── hive/                   # ODS/DWD/DWS/ADS/DQ SQL
│   └── flink/                  # Flink SQL 实时指标版本
├── src/python/                 # 数据生成、DQ、ODS 装载、Kafka 生产、流水线
├── tests/                      # Python 单元测试
├── data/mock/                  # 运行时生成的模拟数据
├── data/demo/                  # 小规模展示数据
├── outputs/                    # 数据质量报告与验证报告
├── docker-compose.yml
├── pom.xml
├── Makefile
└── README.md
```

## 🚀 快速开始

### 1. 本地验证

不需要 Spark / Flink，适合验证数据生成、数据质量、Python 与 AI 服务测试。

```bash
git clone https://github.com/Alice-Marx/ecommerce-data-warehouse.git
cd ecommerce-data-warehouse

python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -r requirements.txt

make generate
make dq
make test
make ai-test
```

### 2. 完整离线链路

前置条件：Java 8、Maven 3.8+、Python 3.10+、Spark 3.5、`pyspark==3.5.1`。

```bash
mvn clean package
python src/python/run_pipeline.py --master 'local[*]'
```

流水线顺序：

1. 生成模拟数据。
2. 执行本地数据质量校验。
3. PySpark 将 CSV 装载为 ODS Parquet。
4. 创建 ODS / DWD Hive 表。
5. 提交 Scala `DwdModelJob`。
6. 修复 ODS / DWD 分区元数据。
7. 执行 DWS / ADS SQL。
8. 执行数仓内数据质量 SQL。

### 3. 完整组件栈

```bash
docker compose up -d --build
```

| 服务 | 地址 |
|---|---|
| Spark Master UI | http://localhost:8080 |
| Flink Dashboard | http://localhost:8081 |
| Kafka Bootstrap Server | localhost:9092 |
| AI 健康检查 | http://localhost:8000/health |

## 🔥 实时链路

构建 Java 作业：

```bash
mvn -pl realtime-flink-java -am clean package
```

启动 Kafka 与 Flink：

```bash
docker compose up -d kafka flink-jobmanager flink-taskmanager
```

生产事件：

```bash
python src/python/produce_events.py \
  --bootstrap-servers localhost:9092 \
  --topic ecommerce_events \
  --input data/mock/behavior_events.jsonl \
  --delay-ms 20
```

提交 Flink 作业：

```bash
docker compose exec flink-jobmanager flink run \
  -c com.example.dw.RealtimeMetricsJob \
  /workspace/realtime-flink-java/target/ecommerce-realtime-job.jar \
  --bootstrap-servers kafka:9092 \
  --input-topic ecommerce_events \
  --output-topic ecommerce_realtime_metrics \
  --group-id ecommerce-realtime-metrics
```

关键设计：

- 使用事件时间 `eventTime` 作为水位线时间。
- 允许 2 分钟乱序与 2 分钟迟到。
- 使用 `eventId` 进行状态去重。
- 5 分钟滚动窗口输出浏览、加购、下单、支付事件数与支付金额。

## 🤖 AI 数仓助手

平台提供企业交付标准的 AI 指标问答入口，支持两种模式：

- **企业模型模式**：通过环境变量接入 OpenAI 兼容模型或 workshop 模型池。
- **演示占位模式**：不配置 Key，不调用外部模型，页面保留完整聊天入口。

接口：

```text
GET  /api/ai/health
POST /api/ai/chat
```

安全边界：

- 只读取允许的指标上下文。
- 不连接企业生产数据库，不执行 SQL。
- 密钥不进入 Git 仓库。
- 支持请求体限制、问题长度限制、历史长度限制和速率限制。
- 不记录用户问题和模型响应内容。
- 公网演示默认使用 placeholder 模式。

本地启动：

```bash
python ai_service/server.py
python -m unittest discover -s ai_service -v
```

## 📊 可视化展示

仪表盘包含：

- GMV、实付、订单数、成交买家、客单价、退款率。
- 销售趋势、类目结构、商品排行。
- RFM 用户分层、行为转化漏斗。
- ODS/DWD/DWS/ADS 数仓分层架构。
- AI 聊天面板与快捷问题。

![仪表盘预览](docs/assets/dashboard-preview.png)

公网演示：**https://www.jianweilimarx.top/ecommerce-data-warehouse/**

## 🏭 部署模式

### 高配置服务器完整部署

推荐资源：8 核以上、16GB 以上内存、100GB 以上 SSD。

```bash
cp deploy/prod/.env.example .env
# 按需配置 AI_API_KEY、允许域名等
docker compose -f docker-compose.yml -f deploy/prod/docker-compose.yml up -d --build
```

完整栈包含 Kafka、Flink、Spark 和 AI Service，并提供数据卷与重启策略。

### 公网展示服务器部署

展示服务器只运行静态仪表盘和 AI placeholder：

```bash
bash deploy/aliyun/start_dashboard.sh
bash deploy/aliyun/install_ai_service.sh
bash deploy/aliyun/install_nginx_ai_proxy.sh
```

展示裁剪不改变 GitHub 仓库的完整功能标准。

## 🧩 核心模型

| 表名 | 粒度 | 说明 |
|---|---|---|
| `fact_order_item` | 订单明细 | 核心事实表，支持订单、用户、商品、类目分析 |
| `fact_payment` | 支付流水 | 保留支付渠道和支付状态 |
| `fact_refund` | 退款流水 | 支持部分退款与多次退款 |
| `fact_user_event` | 用户行为事件 | 浏览、加购、下单、支付事件 |
| `dim_user` | 用户版本 | SCD2 用户维度 |
| `dim_product` | 商品版本 | SCD2 商品维度 |
| `dws_trade_day` | 天 | 交易日汇总 |
| `dws_user_day` | 用户 + 天 | 用户日汇总 |
| `dws_product_day` | 商品 + 天 | 商品日汇总 |
| `dws_user_profile` | 用户 | RFM 用户画像 |
| `ads_sales_daily` | 天 | 经营日报 |
| `ads_category_sales` | 天 + 类目 | 类目销售分析 |
| `ads_user_rfm` | 用户 | 用户价值分层 |

详细设计见 [数仓建模文档](docs/02-data-modeling.md)。

## 📊 指标口径

| 指标 | 口径 |
|---|---|
| **GMV** | `sum(unit_price * quantity)`，有效订单商品原价总额 |
| **实付金额** | `sum(item_pay_amount)`，优惠后订单明细实付 |
| **退款金额** | `sum(refund_amount)`，成功退款金额 |
| **订单数** | `count(distinct order_id)` |
| **成交买家数** | `count(distinct user_sk)` |
| **客单价** | 实付金额 / 支付订单数 |
| **退款率** | 退款金额 / 实付金额 |
| **支付转化率** | 支付订单数 / 订单数 |
| **RFM** | 最近消费、消费频次、消费金额，各分 5 档 |

完整口径见 [指标字典](docs/03-metric-dictionary.md)。

## ✅ 数据质量

平台建立四层质量体系：

1. **源数据质量**：文件存在、主键唯一、枚举值合法。
2. **一致性质量**：外键完整、订单金额守恒、支付金额一致。
3. **建模质量**：事实粒度唯一、维度关联完整、SCD2 区间不重叠。
4. **指标质量**：ODS/DWD 行数对账、ADS 指标符合统一口径。

数仓内校验由 `sql/hive/05_dq.sql` 提供，结果写入 `data_quality_result`。

## 🔐 安全与合规

- 仓库只包含生成数据和数据生成器，不包含企业真实数据。
- 密钥通过环境变量或 root-only 文件注入，不进入 Git 仓库。
- AI 服务默认不执行 SQL，不连接业务数据库。
- 接入真实企业数据时，应增加脱敏、权限、审计和网络隔离。
- 生产环境建议仅开放 Web UI，Kafka、Spark RPC 限制内网或 VPN。
- 支持日志脱敏、速率限制、请求体限制和来源域名限制。

## 🧪 验证结果

- Python 单元测试：**4/4 通过**。
- AI 服务单元测试：**4/4 通过**。
- Python 语法检查：**通过**。
- 本地流水线：**通过**。
- 模拟数据质量校验：**PASS，0 错误**。
- Maven 全模块构建：**通过**。
- GitHub Actions CI：**通过**。
- AI 公网健康检查与 placeholder 聊天接口：**通过**。

完整记录见 [验证报告](outputs/validation_report.md)。

> 当前已验证构建、测试和公网演示。完整 Spark/Flink 运行时验证应在目标高配置集群执行。

## 🛣 Roadmap

- [x] ODS / DWD / DWS / ADS 四层建模
- [x] 用户与商品 SCD2 维表
- [x] Spark 离线 ETL 与动态分区
- [x] Flink 实时 5 分钟指标聚合
- [x] 数据质量规则与本地校验
- [x] Airflow 每日调度
- [x] AI 指标问答服务
- [x] GitHub Actions CI
- [x] 高配置服务器完整部署配置
- [ ] 接入 Metabase / Superset 看板
- [ ] 增加数据漂移与任务 SLA 监控
- [ ] 增加大规模数据压测
- [ ] 补充更多实时告警规则

## 📚 文档导航

| 文档 | 内容 |
|---|---|
| [架构设计](docs/01-architecture.md) | 总体架构、分层职责、批次设计 |
| [数仓建模](docs/02-data-modeling.md) | 事实表、维度表、粒度与建模取舍 |
| [指标口径](docs/03-metric-dictionary.md) | GMV、实付、退款、转化率、RFM |
| [数据质量](docs/04-data-quality.md) | 质量规则、失败策略与对账方法 |
| [交付亮点](docs/05-delivery-highlights.md) | 企业交付能力与关键设计 |
| [技术问答](docs/06-technical-qa.md) | 架构、性能、安全与运维问题 |
| [能力矩阵](docs/07-capability-matrix.md) | 业务、技术、工程与安全能力映射 |
| [企业级部署](docs/08-production-deployment.md) | 完整功能、演示裁剪、数据安全与生产运维 |
