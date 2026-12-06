# 企业级与高配置部署说明

## 1. 项目能力边界

本项目包含完整功能和公网演示两种运行方式：

| 能力 | 完整项目 | 公网演示 |
|---|---|---|
| ODS/DWD/DWS/ADS 离线数仓 | 包含 | 展示模型与结果 |
| Scala + Spark ETL | 包含 | 不运行重任务 |
| Java + Flink 实时链路 | 包含 | 不运行重任务 |
| Kafka 事件链路 | 包含 | 不运行 |
| Airflow 调度 | 包含 | 展示 DAG |
| AI 指标问答 | 支持真实模型 | placeholder 占位 |
| 数据 | 支持生成的演示数据 | 仅生成的演示数据 |

## 2. 高配置服务器部署

推荐资源：8 核以上、16GB 以上内存、100GB 以上 SSD。

```bash
cp deploy/prod/.env.example .env
docker compose -f docker-compose.yml -f deploy/prod/docker-compose.yml up -d --build
```

完整栈包含：

- Kafka：事件接入与实时 Topic。
- Flink JobManager/TaskManager：实时作业运行。
- Spark Master/Worker：离线 ETL 与 SQL 计算。
- AI Service：企业模型模式或 placeholder 模式。

## 3. 企业 AI 模式

在 root-only 环境文件或 Docker secret 中配置：

```bash
AI_BASE_URL=https://api.stepfun.com/step_plan/v1/chat/completions
AI_MODEL=step-5-preview
AI_API_KEY=<secret>
```

安全要求：

- 密钥不进入 Git 仓库。
- 不在日志中打印用户问题和模型响应。
- AI 只接收允许的指标上下文。
- 通过网关限制速率、请求体和来源域名。
- 生产环境建议使用独立模型网关和服务账号。

## 4. 数据安全

- 当前仓库只包含生成数据和数据生成器。
- 不包含企业生产库连接串、表结构或业务数据。
- 接入真实企业数据时，应增加脱敏、权限、审计和网络隔离。
- AI 服务默认不执行 SQL，不连接业务数据库。

## 5. 可观测与运维

生产环境建议补充：

- Prometheus + Grafana 监控 Spark/Flink/AI 服务。
- 日志集中采集与脱敏。
- Airflow SLA 与失败告警。
- Kafka Topic 监控与积压告警。
- 数据质量结果入库与趋势分析。
- CI/CD、镜像扫描和发布审批。

## 6. 演示服务器

公网演示服务器只负责展示：

- Nginx 静态仪表盘。
- AI placeholder 服务。
- 通过 WireGuard 内网反向代理访问。

演示裁剪不改变 GitHub 仓库的完整功能标准。
