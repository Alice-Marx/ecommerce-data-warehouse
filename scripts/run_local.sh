#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."
python src/python/generate_mock_data.py --output-dir data/mock
python src/python/local_dq.py \
  --data-dir data/mock \
  --output outputs/data_quality_report.json \
  --fail-on-error
python -m unittest discover -s tests -v
