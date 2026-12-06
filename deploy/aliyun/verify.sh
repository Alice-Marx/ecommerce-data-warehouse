#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/../.."

python3 -m compileall -q src/python airflow/dags tests
python3 src/python/generate_mock_data.py --output-dir data/mock
python3 src/python/local_dq.py \
  --data-dir data/mock \
  --output outputs/data_quality_report.json \
  --fail-on-error
python3 -m unittest discover -s tests -v

echo "Lightweight deployment verification completed."
