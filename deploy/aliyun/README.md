# 阿里云 ECS 部署

## 目录

- 发布目录：`/opt/ecommerce-data-warehouse/releases/<release>`
- 当前版本：`/opt/ecommerce-data-warehouse/current`
- 仪表盘：Nginx Alpine 容器，宿主机 80 端口
- AI 服务：systemd 服务，默认 `127.0.0.1:8000` 或 `0.0.0.0:8000`

## 部署仪表盘

```bash
bash deploy/aliyun/start_dashboard.sh
```

## 部署 AI 服务

```bash
bash deploy/aliyun/install_ai_service.sh
```

演示模式不配置 `AI_API_KEY`，接口返回占位提示，不调用外部模型。

企业模式在 `/etc/ecommerce-dw/ai.env` 中配置：

```bash
AI_BASE_URL=https://api.stepfun.com/step_plan/v1/chat/completions
AI_MODEL=step-5-preview
AI_API_KEY=<root-only-secret>
```

然后重启：

```bash
systemctl restart ecommerce-dw-ai
```

## 配置域名反向代理

在域名入口服务器（10.0.0.1）执行：

```bash
bash deploy/aliyun/install_nginx_ai_proxy.sh
```

接口地址：

- `https://www.jianweilimarx.top/api/ai/health`
- `https://www.jianweilimarx.top/api/ai/chat`

## 安全说明

- AI 服务只读取 `dashboard/data.json` 生成的演示指标。
- 不连接企业生产数据库，不执行 SQL。
- 密钥仅保存在服务器 root-only 文件，不进入 Git 仓库。
- 公网演示默认使用 placeholder 模式。
