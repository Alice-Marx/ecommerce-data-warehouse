# 轻量仪表盘

纯 HTML/CSS/JavaScript 单页仪表盘，无前端框架依赖。

## 本地预览

```bash
python src/python/generate_mock_data.py \
  --output-dir data/demo \
  --days 7 --users 50 --products 30 --orders 300 --events 1200 --seed 2026

python src/python/local_dq.py --data-dir data/demo --fail-on-error
python src/python/build_dashboard_data.py --input-dir data/demo --output dashboard/data.json

cd dashboard
python -m http.server 8088
```

打开 `http://localhost:8088`。

## 服务器部署

```bash
bash deploy/aliyun/start_dashboard.sh
```

默认使用 Nginx Alpine 容器绑定宿主机 80 端口。

## 在线地址

- 自定义域名：https://www.jianweilimarx.top/ecommerce-data-warehouse/
- 链路：域名 → 10.0.0.1 Nginx → WireGuard → 10.0.0.6 Nginx 容器

## AI 数仓助手

页面右下角提供 AI 聊天入口，支持快捷问题和自由输入。

- 演示地址：`https://www.jianweilimarx.top/ecommerce-data-warehouse/`
- 健康检查：`https://www.jianweilimarx.top/api/ai/health`
- 聊天接口：`POST https://www.jianweilimarx.top/api/ai/chat`
- 演示模式：placeholder，不调用真实模型。
- 企业模式：通过服务器环境变量配置模型通道。
