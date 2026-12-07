# 电商数仓 AI 指标问答服务

一个无第三方 Python 依赖的轻量 AI 服务，为企业交付场景提供统一的指标问答入口。

## 两种运行模式

### 1. 演示占位模式（默认）

不配置 `AI_API_KEY` 时，接口不会调用任何外部模型，只返回占位提示。适合公网演示，避免消耗额度和暴露凭据。

### 2. 企业模型模式

通过 root-only 环境文件配置模型通道后，服务会调用 OpenAI 兼容接口。默认配置使用 OpenAI 兼容格式，可替换为企业模型网关、Azure OpenAI、vLLM、Ollama 等：

```bash
AI_BASE_URL=https://api.openai.com/v1/chat/completions
AI_MODEL=gpt-4o-mini
AI_API_KEY=<root-only-secret>
```

## 安全边界

- 只读取 `dashboard/data.json` 中的生成演示数据。
- 不连接企业生产数据库，不执行 SQL。
- 不记录用户问题和模型响应内容。
- 仓库不包含任何密钥。
- 支持请求体大小、问题长度、历史长度和速率限制。
- 演示模式不发起外部模型请求。

## 接口

### `GET /health`

返回服务模式、模型是否配置、演示数据是否加载。

### `POST /api/ai/chat`

请求：

```json
{
  "question": "GMV 和实付有什么区别？",
  "history": []
}
```

演示模式响应：

```json
{
  "answer": "演示环境未配置 AI 模型。企业部署时可通过安全的环境变量接入模型通道。",
  "source": "placeholder",
  "model": null,
  "data_mode": "generated-demo"
}
```

## 本地运行

```bash
python ai_service/server.py
curl http://127.0.0.1:8000/health
curl -X POST http://127.0.0.1:8000/api/ai/chat \
  -H 'Content-Type: application/json' \
  -d '{"question":"GMV 是多少？","history":[]}'
```

## 测试

```bash
python -m unittest discover -s ai_service -v
```
