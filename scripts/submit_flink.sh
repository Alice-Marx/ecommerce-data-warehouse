#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."
JAR="realtime-flink-java/target/ecommerce-realtime-job.jar"

if [[ ! -f "$JAR" ]]; then
  echo "Missing $JAR. Run mvn clean package first." >&2
  exit 1
fi

flink run \
  -c com.example.dw.RealtimeMetricsJob \
  "$JAR" \
  --bootstrap-servers "${KAFKA_BOOTSTRAP_SERVERS:-localhost:9092}" \
  --input-topic "${INPUT_TOPIC:-ecommerce_events}" \
  --output-topic "${OUTPUT_TOPIC:-ecommerce_realtime_metrics}" \
  --group-id "${GROUP_ID:-ecommerce-realtime-metrics}"
