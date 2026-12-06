#!/usr/bin/env bash
set -euo pipefail

CONF=/etc/nginx/sites-available/model-router
SNIPPET=/etc/nginx/snippets/ecommerce-dw-ai.conf
BACKUP="${CONF}.bak.ai-proxy.$(date +%Y%m%d%H%M%S)"

cp "${CONF}" "${BACKUP}"

cat > "${SNIPPET}" <<'EOF'
location = /api/ai/health {
    proxy_pass http://10.0.0.6:8000/health;
    proxy_http_version 1.1;
    proxy_set_header Host 10.0.0.6;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
}

location ^~ /api/ai/ {
    proxy_pass http://10.0.0.6:8000;
    proxy_http_version 1.1;
    proxy_set_header Host 10.0.0.6;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
    proxy_read_timeout 75s;
}
EOF

python3 - <<'PY'
from pathlib import Path

path = Path('/etc/nginx/sites-available/model-router')
text = path.read_text(encoding='utf-8')
include_line = 'include /etc/nginx/snippets/ecommerce-dw-ai.conf;'
marker = 'include /etc/nginx/snippets/dsh-mv-workshop.conf;'
if include_line not in text:
    if marker not in text:
        raise SystemExit('nginx include marker not found')
    text = text.replace(marker, include_line + '\n    ' + marker, 1)
    path.write_text(text, encoding='utf-8')
PY

nginx -t
systemctl reload nginx
echo "AI_NGINX_PROXY_CONFIGURED"
