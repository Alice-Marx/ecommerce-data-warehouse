# 项目验证报告

- 验证日期：2026-12-06
- 项目目录：`ecommerce-data-warehouse/`
- 验证环境：Python 3.14.7、Java 1.8.0_503、Maven 3.9.9。

## 已通过

| 检查项 | 结果 |
|---|---|
| Python 语法 AST 检查 | PASS，7 个 Python 文件 |
| Python 单元测试 | PASS，4/4 |
| AI 服务单元测试 | PASS，4/4 |
| AI 服务语法检查 | PASS |
| 本地流水线（跳过 Spark） | PASS |
| 模拟数据质量校验 | PASS，0 错误 |
| Maven POM XML 解析 | PASS，3 个 POM |
| Maven 全模块构建 | PASS，parent + Scala + Java |
| Scala 编译 | PASS，`DwdModelJob` |
| Java 编译 | PASS，Flink 实时作业 |
| JAR 内容检查 | PASS，主类与模型类均被打包 |
| Java POJO 编译 | PASS，`OrderEvent`、`RealtimeMetric` |
| Docker Compose YAML 解析 | PASS |
| Markdown 相对链接检查 | PASS |
| Scala 分隔符静态检查 | PASS |
| SQL 分隔符静态检查 | PASS，7 个 SQL 文件 |
| 项目必需文件完整性 | PASS，25 个文件 |
| AI 公网健康检查 | PASS，`/api/ai/health` |
| AI 公网聊天接口 | PASS，placeholder 响应 |
| AI 聊天面板 | PASS，Playwright 无控制台错误 |

## 模拟数据规模

- 用户：200
- 用户快照：6,200
- 商品：100
- 商品快照：3,100
- 订单：2,000
- 订单明细：4,052
- 支付流水：1,727
- 退款流水：209
- 行为事件：10,000

## 未执行

当前环境未安装以下工具，因此未执行完整大数据运行时验证：

- Spark SQL 与 Spark 作业运行。
- Flink 作业运行。
- Docker Compose 启动。

对应代码、SQL、构建配置和运行命令均已提供，详见 [README.md](../README.md)。
