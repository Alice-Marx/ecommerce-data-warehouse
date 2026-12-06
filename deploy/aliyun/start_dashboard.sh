#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/../.."

python3 src/python/generate_mock_data.py \
  --output-dir data/demo \
  --days 7 \
  --users 50 \
  --products 30 \
  --orders 300 \
  --events 1200 \
  --seed 2026

python3 src/python/local_dq.py \
  --data-dir data/demo \
  --output outputs/demo_data_quality_report.json \
  --fail-on-error

python3 src/python/build_dashboard_data.py \
  --input-dir data/demo \
  --output dashboard/data.json

docker compose -f deploy/aliyun/docker-compose.dashboard.yml up -d

echo "Dashboard started."
