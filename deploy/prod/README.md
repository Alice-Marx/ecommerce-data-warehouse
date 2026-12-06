# 高配置服务器完整部署

本配置面向具备充足 CPU、内存和磁盘的服务器，保留完整 Kafka、Flink、Spark 和 AI 服务，不设置演示用内存限制。

## 资源建议

- CPU：8 核及以上。
- 内存：16GB 及以上。
- 磁盘：100GB 以上 SSD。
- 网络：内网万兆或同等带宽。

## 启动

```bash
cp deploy/prod/.env.example .env
# 按需填写 AI_API_KEY 和允许的域名
docker compose -f docker-compose.yml -f deploy/prod/docker-compose.yml up -d --build
```

## 访问

- Spark Master UI：`http://<server>:8080`
- Flink Dashboard：`http://<server>:8081`
- AI 健康检查：`http://<server>:8000/health`
- AI 接口：`POST http://<server>:8000/api/ai/chat`

## 数据与安全

- Kafka 数据使用 named volume 持久化。
- Flink checkpoint 使用 named volume 持久化。
- AI 密钥通过 `.env` 注入，`.env` 已加入 `.gitignore`。
- 生产环境建议仅开放 Web UI，Kafka、Spark RPC 限制内网或 VPN。
- 演示服务器只运行静态仪表盘和 AI placeholder，与完整部署配置相互独立。
