FROM python:3.12-slim

WORKDIR /app

COPY ai_service/server.py /app/server.py
COPY dashboard/data.json /app/dashboard/data.json

ENV AI_HOST=0.0.0.0 \
    AI_PORT=8000 \
    AI_DATA_FILE=/app/dashboard/data.json \
    AI_ALLOWED_ORIGINS=https://www.jianweilimarx.top

EXPOSE 8000

CMD ["python", "/app/server.py"]
