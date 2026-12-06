#!/usr/bin/env python3
"""Produce generated JSONL events into Kafka for the Flink realtime job."""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from kafka import KafkaProducer


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bootstrap-servers", default="localhost:9092")
    parser.add_argument("--topic", default="ecommerce_events")
    parser.add_argument("--input", default="data/mock/behavior_events.jsonl")
    parser.add_argument("--delay-ms", type=int, default=20)
    parser.add_argument("--limit", type=int, default=0)
    args = parser.parse_args()

    producer = KafkaProducer(
        bootstrap_servers=args.bootstrap_servers,
        value_serializer=lambda value: json.dumps(value, ensure_ascii=False).encode("utf-8"),
        key_serializer=lambda value: value.encode("utf-8"),
        acks="all",
    )
    sent = 0
    try:
        with Path(args.input).open("r", encoding="utf-8") as handle:
            for line in handle:
                if args.limit and sent >= args.limit:
                    break
                event = json.loads(line)
                producer.send(args.topic, key=event["eventId"], value=event)
                sent += 1
                if args.delay_ms:
                    time.sleep(args.delay_ms / 1000)
    finally:
        producer.flush()
        producer.close()
    print(f"sent {sent} events to {args.topic}")


if __name__ == "__main__":
    main()
