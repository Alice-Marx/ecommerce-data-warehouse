#!/usr/bin/env python3
"""Load mock CSV files into ODS Parquet tables with PySpark."""

from __future__ import annotations

import argparse
from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql.functions import col, date_format
from pyspark.sql.types import (
    DecimalType,
    IntegerType,
    StringType,
    StructField,
    StructType,
)


def schema(fields: list[tuple[str, object]]) -> StructType:
    return StructType([StructField(name, data_type, True) for name, data_type in fields])


S = StringType
D = DecimalType(18, 2)
I = IntegerType

SCHEMAS = {
    "user_snapshot": schema([
        ("snapshot_date", S), ("user_id", S), ("user_name", S), ("gender", S),
        ("birth_date", S), ("province", S), ("city", S), ("member_level", S),
        ("register_channel", S), ("register_time", S),
    ]),
    "product_snapshot": schema([
        ("snapshot_date", S), ("product_id", S), ("product_name", S),
        ("category_id", S), ("category_name", S), ("brand_id", S),
        ("brand_name", S), ("price", D), ("cost", D),
    ]),
    "order": schema([
        ("order_id", S), ("user_id", S), ("order_status", S), ("order_channel", S),
        ("order_time", S), ("pay_time", S), ("total_amount", D),
        ("discount_amount", D), ("pay_amount", D), ("province", S), ("city", S),
    ]),
    "order_item": schema([
        ("order_item_id", S), ("order_id", S), ("user_id", S), ("product_id", S),
        ("quantity", I), ("unit_price", D), ("discount_amount", D),
        ("item_pay_amount", D), ("created_at", S),
    ]),
    "payment": schema([
        ("payment_id", S), ("order_id", S), ("user_id", S), ("pay_amount", D),
        ("pay_time", S), ("pay_channel", S), ("pay_status", S),
    ]),
    "refund": schema([
        ("refund_id", S), ("order_item_id", S), ("order_id", S), ("user_id", S),
        ("refund_amount", D), ("refund_time", S), ("refund_status", S),
    ]),
    "user_event": schema([
        ("event_id", S), ("event_time", S), ("user_id", S), ("product_id", S),
        ("event_type", S), ("amount", D), ("session_id", S),
    ]),
}

FILES = {
    "user_snapshot": "user_snapshots.csv",
    "product_snapshot": "product_snapshots.csv",
    "order": "orders.csv",
    "order_item": "order_items.csv",
    "payment": "payments.csv",
    "refund": "refunds.csv",
    "user_event": "behavior_events.csv",
}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", default="data/mock")
    parser.add_argument("--output-dir", default="data/warehouse/ods")
    parser.add_argument("--master", default="local[*]")
    args = parser.parse_args()

    input_dir = Path(args.input_dir)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    spark = SparkSession.builder.appName("EcommerceOdsLoader").master(args.master).getOrCreate()
    spark.sparkContext.setLogLevel("WARN")
    try:
        for table, filename in FILES.items():
            source = input_dir / filename
            if not source.exists():
                raise FileNotFoundError(source)
            frame = spark.read.schema(SCHEMAS[table]).option("header", "true").csv(str(source))
            if "dt" not in frame.columns:
                if table in {"user_snapshot", "product_snapshot"}:
                    frame = frame.withColumn("dt", date_format(col("snapshot_date"), "yyyy-MM-dd"))
                else:
                    raise ValueError(f"cannot derive dt for {table}")
            frame.write.mode("overwrite").partitionBy("dt").parquet(str(output_dir / table))
            print(f"loaded {filename} -> {output_dir / table}")
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
