#!/usr/bin/env python3
"""Run the complete offline e-commerce data warehouse pipeline."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def run(command: list[str], cwd: Path = PROJECT_ROOT) -> None:
    print("+", " ".join(command), flush=True)
    subprocess.run(command, cwd=str(cwd), check=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skip-generate", action="store_true")
    parser.add_argument("--skip-spark", action="store_true")
    parser.add_argument("--master", default="local[*]")
    parser.add_argument("--input-dir", default="data/mock")
    parser.add_argument("--warehouse-dir", default="data/warehouse")
    parser.add_argument("--batch-date", default=date.today().isoformat())
    args = parser.parse_args()

    input_dir = PROJECT_ROOT / args.input_dir
    warehouse_dir = PROJECT_ROOT / args.warehouse_dir
    outputs_dir = PROJECT_ROOT / "outputs"
    outputs_dir.mkdir(parents=True, exist_ok=True)

    if not args.skip_generate:
        run([
            sys.executable, "src/python/generate_mock_data.py",
            "--output-dir", str(input_dir),
        ])

    run([
        sys.executable, "src/python/local_dq.py",
        "--data-dir", str(input_dir),
        "--output", str(outputs_dir / "data_quality_report.json"),
        "--fail-on-error",
    ])

    if args.skip_spark:
        print("Spark steps skipped.")
        return

    spark_submit = shutil.which("spark-submit")
    spark_sql = shutil.which("spark-sql")
    if not spark_submit or not spark_sql:
        raise SystemExit("spark-submit/spark-sql not found. Use --skip-spark or configure Spark.")

    jar = PROJECT_ROOT / "offline-spark-scala/target/ecommerce-dwd-job.jar"
    if not jar.exists():
        raise SystemExit(f"missing {jar}. Run 'mvn clean package' first.")

    run([
        sys.executable, "src/python/load_ods.py",
        "--input-dir", str(input_dir),
        "--output-dir", str(warehouse_dir / "ods"),
        "--master", args.master,
    ])

    sql_options = [
        "--master", args.master,
        "--conf", "spark.sql.catalogImplementation=hive",
        "--conf", f"spark.sql.warehouse.dir={warehouse_dir}",
        "--conf", "spark.sql.sources.partitionOverwriteMode=dynamic",
        "--hivevar", f"warehouse_base={warehouse_dir}",
    ]
    for sql_file in ["sql/hive/01_ods.sql", "sql/hive/02_dwd.sql"]:
        run([spark_sql, *sql_options, "-f", sql_file])

    run([
        spark_submit,
        "--master", args.master,
        "--class", "com.example.dw.DwdModelJob",
        str(jar),
        "--input-dir", str(input_dir),
        "--output-dir", str(warehouse_dir / "dwd"),
    ])

    run([spark_sql, *sql_options, "-f", "sql/hive/06_repair_partitions.sql"])

    for sql_file in ["sql/hive/03_dws.sql", "sql/hive/04_ads.sql"]:
        run([spark_sql, *sql_options, "-f", sql_file])

    run([
        spark_sql, *sql_options,
        "--hivevar", f"batch_date={args.batch_date}",
        "-f", "sql/hive/05_dq.sql",
    ])

    print("Offline pipeline completed.")


if __name__ == "__main__":
    main()
