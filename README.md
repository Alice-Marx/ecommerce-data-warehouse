<h1 align="center">电商零售全链路数仓与实时分析平台</h1>

<p align="center">
  <strong>从模拟业务数据到 ODS / DWD / DWS / ADS，覆盖离线建模、实时计算、数据质量与任务调度。</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Java-8-007396?logo=openjdk&logoColor=white" alt="Java 8">
  <img src="https://img.shields.io/badge/Scala-2.12-DC322F?logo=scala&logoColor=white" alt="Scala 2.12">
  <img src="https://img.shields.io/badge/Spark-3.5-E25A1C?logo=apachespark&logoColor=white" alt="Spark 3.5">
  <img src="https://img.shields.io/badge/Flink-1.18-E6526F?logo=apacheflink&logoColor=white" alt="Flink 1.18">
  <img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="License MIT">
  <img src="https://github.com/Alice-Marx/ecommerce-data-warehouse/actions/workflows/ci.yml/badge.svg" alt="CI">
</p>

<p align="center">
  <a href="#-核心亮点">核心亮点</a> ·
  <a href="#-架构设计">架构设计</a> ·
  <a href="#-快速开始">快速开始</a> ·
  <a href="#-核心模型">核心模型</a> ·
  <a href="#-文档导航">文档导航</a>
</p>

<p align="center">
  <a href="https://www.jianweilimarx.top/ecommerce-data-warehouse/"><strong>🚀 打开在线演示</strong></a>
</p>

> **项目定位**：展示自己学习成果的个人项目。全部数据为模拟数据，重点体现数据建模、数据开发、实时计算和工程化能力，不代表企业生产经验。

---

## ✨ 核心亮点

- **完整四层数仓**：ODS 贴源、DWD 明细、DWS 主题汇总、ADS 应用指标。
- **规范维度建模**：订单明细为核心事实，支付、退款、用户行为独立建模。
- **SCD2 历史维表**：用户与商品属性变化保留历史版本，支持按业务发生时间正确归因。
- **统一指标口径**：GMV、实付、退款、客单价、支付转化率、RFM 分层。
- **离线 + 实时双链路**：Scala + Spark 构建离线数仓，Java + Flink 实现 5 分钟实时聚合。
- **数据质量体系**：主键、外键、金额守恒、退款上限、SCD2 重叠、ODS/DWD 行数对账。
- **可重跑与幂等**：动态分区覆盖、分区元数据修复、事件 ID 去重。
- **工程化交付**：Maven、Docker Compose、Airflow、GitHub Actions、Python unittest。

## 🏗 架构设计

```mermaid
flowchart LR
    A[Python Mock Data] --> B[ODS 贴源层]
    A --> C[Kafka Event Topic]
    C --> D[Java Flink Realtime Job]
    D --> E[Realtime 5min Metrics]

    B --> F[Scala Spark DWD Job]
    F --> G[DWD 明细层]
    G --> H[DWS 主题汇总层]
    H --> I[ADS 应用层]
    I --> J[BI / Resume Dashboard]

    K[Airflow DAG] --> B
    K --> F
    K --> H
    K --> I

    L[Data Quality] --> B
    L --> G
    L --> I
```

### 技术分工

| 技术 | 项目职责 |
|---|---|
| **Python** | 模拟数据生成、本地 DQ、ODS 装载、Kafka 生产、流水线编排 |
| **Java 8 + Flink** | 实时事件去重、事件时间水位线、5 分钟窗口聚合、Kafka Sink |
| **Scala 2.12 + Spark** | SCD2 维度、事实表构建、Parquet 动态分区 |
| **Hive SQL / Spark SQL** | 数仓 DDL、DWS/ADS 指标计算 |
| **Airflow** | 每日离线任务依赖、重试与串行执行 |
| **Maven / Docker** | Java/Scala 构建与本地大数据组件环境 |

## 🧱 数仓分层

| 分层 | 表名示例 | 核心职责 |
|---|---|---|
| **ODS** | `ods_order`、`ods_payment`、`ods_user_event` | 保留源数据，按天分区，承接审计与回溯 |
| **DWD** | `fact_order_item`、`fact_payment`、`fact_refund` | 清洗去重、维度关联、统一事实粒度 |
| **DWS** | `dws_trade_day`、`dws_user_day`、`dws_product_day` | 沉淀通用主题指标，降低重复计算 |
| **ADS** | `ads_sales_daily`、`ads_category_sales`、`ads_user_rfm` | 面向经营分析、类目分析、用户分层输出 |

## 🗂 目录结构

```text
ecommerce-data-warehouse/
├── .github/workflows/          # GitHub Actions CI
├── airflow/dags/               # Airflow 每日调度 DAG
├── ai_service/                 # AI 指标问答服务（企业模型 / 演示占位）
├── dashboard/                  # 轻量可视化展示页 + AI 聊天面板
├── deploy/
│   ├── aliyun/                 # 展示服务器部署
│   └── prod/                   # 高配置服务器完整部署
├── docs/                       # 架构、建模、指标、质量、简历与面试文档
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

### 模式 A：本地轻量验证

不需要 Spark / Flink，适合快速验证数据生成、数据质量和单元测试。

```bash
git clone https://github.com/Alice-Marx/ecommerce-data-warehouse.git
cd ecommerce-data-warehouse

python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate

make generate
make dq
make test
```

预期结果：

- `data/mock/` 生成用户、商品、订单、支付、退款和行为数据。
- `outputs/data_quality_report.json` 状态为 `PASS`。
- Python 单元测试全部通过。

### 模式 B：完整离线链路

前置条件：

- Java 8
- Maven 3.8+
- Python 3.10+
- Spark 3.5（包含 `spark-submit` 与 `spark-sql`）
- `pyspark==3.5.1`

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

## 📊 轻量可视化展示

如果目的是快速展示项目，不需要启动 Spark/Flink/Kafka。项目提供一个纯静态仪表盘，数据规模为 7 天、50 用户、30 商品、300 订单、1,200 行为事件。

```bash
make demo
cd dashboard
python -m http.server 8088
```

打开 `http://localhost:8088`，即可查看：

- GMV、实付、订单数、成交买家、客单价、退款率。
- 销售趋势、类目结构、商品排行。
- RFM 用户分层、行为转化漏斗。
- ODS/DWD/DWS/ADS 数仓分层架构。

![仪表盘预览](docs/assets/dashboard-preview.png)

服务器部署：

```bash
bash deploy/aliyun/start_dashboard.sh
```

公网演示地址：**https://www.jianweilimarx.top/ecommerce-data-warehouse/**

## 🤖 AI 数仓助手

项目提供企业交付标准的 AI 指标问答入口，支持两种模式：

- **企业模型模式**：通过环境变量接入 OpenAI 兼容模型或 workshop 模型池。
- **演示占位模式**：不配置 Key，不调用外部模型，页面保留完整聊天入口。

接口：

```text
GET  /api/ai/health
POST /api/ai/chat
```

安全边界：

- 只读取 `dashboard/data.json` 中的演示指标。
- 不连接企业生产数据库，不执行 SQL。
- 密钥不进入 Git 仓库。
- 支持请求体限制、问题长度限制、历史长度限制和速率限制。
- 不记录用户问题和模型响应内容。

本地启动：

```bash
python ai_service/server.py
python -m unittest discover -s ai_service -v
```

## 🏭 完整部署与演示裁剪

项目代码按完整功能交付，公网演示只做运行裁剪：

| 能力 | GitHub 完整项目 | 公网演示 |
|---|---|---|
| ODS/DWD/DWS/ADS | 包含 | 展示结果 |
| Scala + Spark | 包含 | 不运行重任务 |
| Java + Flink + Kafka | 包含 | 不运行 |
| Airflow | 包含 | 展示 DAG |
| AI 指标问答 | 支持真实模型 | placeholder |
| 生产部署配置 | `deploy/prod/` | `deploy/aliyun/` |

高配置服务器完整部署：

```bash
cp deploy/prod/.env.example .env
docker compose -f docker-compose.yml -f deploy/prod/docker-compose.yml up -d --build
```

## 🐳 Docker 组件环境

`docker-compose.yml` 提供 Kafka、Flink JobManager/TaskManager、Spark Master/Worker，便于查看 Web UI 和运行实时任务。

```bash
docker compose up -d
```

| 服务 | 地址 |
|---|---|
| Spark Master UI | http://localhost:8080 |
| Flink Dashboard | http://localhost:8081 |
| Kafka Bootstrap Server | localhost:9092 |

> Docker Compose 是本地演示配置。生产环境应替换为外置 Hive Metastore、对象存储、权限体系、监控和 CI/CD。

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

也可以使用 Flink SQL 版本：

```bash
docker compose exec flink-jobmanager \
  /opt/flink/bin/sql-client.sh -f /workspace/sql/flink/realtime_metrics.sql
```

实时链路关键设计：

- 使用事件时间 `eventTime` 作为水位线时间。
- 允许 2 分钟乱序与 2 分钟迟到。
- 使用 `eventId` 进行状态去重。
- 5 分钟滚动窗口输出浏览、加购、下单、支付事件数与支付金额。

## 🧩 核心模型

| 表名 | 粒度 | 说明 |
|---|---|---|
| `fact_order_item` | 订单明细 | 核心事实表，支持订单、用户、商品、类目分析 |
| `fact_payment` | 支付流水 | 保留支付渠道与支付状态 |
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

项目建立四层质量体系：

1. **源数据质量**：文件存在、主键唯一、枚举值合法。
2. **一致性质量**：外键完整、订单金额守恒、支付金额一致。
3. **建模质量**：事实粒度唯一、维度关联完整、SCD2 区间不重叠。
4. **指标质量**：ODS/DWD 行数对账、ADS 指标符合统一口径。

本地校验：

```bash
python src/python/local_dq.py \
  --data-dir data/mock \
  --output outputs/data_quality_report.json \
  --fail-on-error
```

数仓内校验由 `sql/hive/05_dq.sql` 提供，结果写入 `data_quality_result`。

## ⏰ Airflow 调度

`airflow/dags/ecommerce_dw_dag.py` 定义每日离线流水线：

```text
generate_mock_data
  → validate_raw_data
  → load_ods
  → create_ods_dwd_tables
  → run_dwd_job
  → repair_partitions
  → run_dws_ads
  → validate_dw
```

支持失败重试、单 DAG 串行运行和每日调度。

## 🧪 验证结果

当前仓库已完成以下验证：

- Python 单元测试：**4/4 通过**。
- AI 服务单元测试：**4/4 通过**。
- Python 语法检查：**7 个文件通过**。
- 本地流水线：**通过**。
- 模拟数据质量校验：**PASS，0 错误**。
- Maven 全模块构建：**通过**，Scala 与 Java 主类均成功打包。
- AI 公网健康检查与 placeholder 聊天接口：**通过**。
- Maven POM、Java POJO、Docker YAML、Markdown 链接、Scala/SQL 静态检查通过。

完整记录见 [验证报告](outputs/validation_report.md)。

> Maven 构建已在本地通过；尚未执行 Spark/Flink 运行时验证与 Docker Compose 启动。GitHub Actions 会持续执行 Maven 构建与 Python 测试。

## 🛣 Roadmap

- [x] ODS / DWD / DWS / ADS 四层建模
- [x] 用户与商品 SCD2 维表
- [x] Spark 离线 ETL 与动态分区
- [x] Flink 实时 5 分钟指标聚合
- [x] 数据质量规则与本地校验
- [x] Airflow 每日调度
- [x] GitHub Actions CI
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
| [简历展示指南](docs/05-resume-guide.md) | 项目亮点、STAR 讲解、简历写法 |
| [面试问答](docs/06-interview-qa.md) | 常见面试问题与回答思路 |
| [岗位对齐](docs/07-jd-alignment.md) | 项目能力与数仓实习生 JD 映射 |
| [企业级部署](docs/08-production-deployment.md) | 完整功能、演示裁剪、数据安全与生产运维 |

## 📄 License

本项目基于 [MIT License](LICENSE) 开源。
