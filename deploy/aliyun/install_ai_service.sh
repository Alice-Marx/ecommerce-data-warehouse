#!/usr/bin/env bash
set -euo pipefail

ROOT="${1:-/opt/ecommerce-data-warehouse/current}"
ENV_DIR=/etc/ecommerce-dw
ENV_FILE="${ENV_DIR}/ai.env"
UNIT=/etc/systemd/system/ecommerce-dw-ai.service

install -d -m 700 "${ENV_DIR}"

if [[ ! -f "${ENV_FILE}" ]]; then
  cat > "${ENV_FILE}" <<EOF
AI_HOST=0.0.0.0
AI_PORT=8000
AI_DATA_FILE=${ROOT}/dashboard/data.json
AI_ALLOWED_ORIGINS=https://www.jianweilimarx.top
AI_API_KEY=
EOF
  chmod 600 "${ENV_FILE}"
fi

install -m 644 "${ROOT}/ai_service/systemd/ecommerce-dw-ai.service" "${UNIT}"
systemctl daemon-reload
systemctl enable --now ecommerce-dw-ai
systemctl restart ecommerce-dw-ai

curl -fsS http://127.0.0.1:8000/health
echo
echo "AI_SERVICE_INSTALLED"
