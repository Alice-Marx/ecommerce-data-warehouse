from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator


PROJECT_ROOT = "/workspace"

default_args = {
    "owner": "data-engineer",
    "depends_on_past": False,
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    dag_id="ecommerce_dw_daily",
    description="Daily e-commerce offline data warehouse pipeline",
    schedule_interval="0 2 * * *",
    start_date=datetime(2026, 1, 1),
    catchup=False,
    default_args=default_args,
    max_active_runs=1,
    tags=["ecommerce", "datawarehouse", "spark"],
) as dag:
    generate_mock_data = BashOperator(
        task_id="generate_mock_data",
        bash_command=f"cd {PROJECT_ROOT} && python src/python/generate_mock_data.py --output-dir data/mock",
    )

    validate_raw_data = BashOperator(
        task_id="validate_raw_data",
        bash_command=(
            f"cd {PROJECT_ROOT} && python src/python/local_dq.py "
            "--data-dir data/mock --output outputs/data_quality_report.json --fail-on-error"
        ),
    )

    load_ods = BashOperator(
        task_id="load_ods",
        bash_command=(
            f"cd {PROJECT_ROOT} && python src/python/load_ods.py "
            "--input-dir data/mock --output-dir data/warehouse/ods --master 'spark://spark-master:7077'"
        ),
    )

    create_ods_dwd_tables = BashOperator(
        task_id="create_ods_dwd_tables",
        bash_command=(
            f"cd {PROJECT_ROOT} && spark-sql --master 'spark://spark-master:7077' "
            "--conf spark.sql.catalogImplementation=hive "
            "--hivevar warehouse_base=/workspace/data/warehouse "
            "-f sql/hive/01_ods.sql && "
            f"cd {PROJECT_ROOT} && spark-sql --master 'spark://spark-master:7077' "
            "--conf spark.sql.catalogImplementation=hive "
            "--hivevar warehouse_base=/workspace/data/warehouse "
            "-f sql/hive/02_dwd.sql"
        ),
    )

    run_dwd_job = BashOperator(
        task_id="run_dwd_job",
        bash_command=(
            f"cd {PROJECT_ROOT} && spark-submit --master 'spark://spark-master:7077' "
            "--class com.example.dw.DwdModelJob offline-spark-scala/target/ecommerce-dwd-job.jar "
            "--input-dir data/mock --output-dir data/warehouse/dwd"
        ),
    )

    repair_partitions = BashOperator(
        task_id="repair_partitions",
        bash_command=(
            f"cd {PROJECT_ROOT} && spark-sql --master 'spark://spark-master:7077' "
            "--conf spark.sql.catalogImplementation=hive "
            "--hivevar warehouse_base=/workspace/data/warehouse "
            "-f sql/hive/06_repair_partitions.sql"
        ),
    )

    run_dws_ads = BashOperator(
        task_id="run_dws_ads",
        bash_command=(
            f"cd {PROJECT_ROOT} && spark-sql --master 'spark://spark-master:7077' "
            "--conf spark.sql.catalogImplementation=hive "
            "--conf spark.sql.sources.partitionOverwriteMode=dynamic "
            "--hivevar warehouse_base=/workspace/data/warehouse "
            "-f sql/hive/03_dws.sql && "
            f"cd {PROJECT_ROOT} && spark-sql --master 'spark://spark-master:7077' "
            "--conf spark.sql.catalogImplementation=hive "
            "--conf spark.sql.sources.partitionOverwriteMode=dynamic "
            "--hivevar warehouse_base=/workspace/data/warehouse "
            "-f sql/hive/04_ads.sql"
        ),
    )

    validate_dw = BashOperator(
        task_id="validate_dw",
        bash_command=(
            f"cd {PROJECT_ROOT} && spark-sql --master 'spark://spark-master:7077' "
            "--conf spark.sql.catalogImplementation=hive "
            "--hivevar warehouse_base=/workspace/data/warehouse "
            f"--hivevar batch_date={{{{ ds }}}} "
            "-f sql/hive/05_dq.sql"
        ),
    )

    generate_mock_data >> validate_raw_data >> load_ods >> create_ods_dwd_tables >> run_dwd_job >> repair_partitions >> run_dws_ads >> validate_dw
