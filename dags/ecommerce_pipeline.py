
from datetime import datetime, timedelta
import subprocess
import sys

from airflow.sdk import DAG, task


with DAG(
    dag_id="ecommerce_pipeline",
    start_date=datetime(2026, 12, 9),
    schedule=None,
    catchup=False,
    tags=["ecommerce"],

    default_args={
        "retries": 3,
        "retry_delay": timedelta(minutes=1),
        "retry_exponential_backoff": True
    }

) as dag:

    @task
    def extract_products():

        script_path = "/opt/airflow/include/scripts/extract_products.py"

        subprocess.run(
            [sys.executable, script_path],
            check=True
        )


    @task
    def load_products():

        script_path = "/opt/airflow/include/scripts/load_products.py"

        subprocess.run(
            [sys.executable, script_path],
            check=True
        )


    @task
    def bronze_to_silver():

        script_path = "/opt/airflow/include/scripts/bronze_to_silver.py"

        subprocess.run(
            [sys.executable, script_path],
            check=True
        )


    @task
    def silver_to_gold():

        script_path = "/opt/airflow/include/scripts/silver_to_gold.py"

        subprocess.run(
            [sys.executable, script_path],
            check=True
        )


    @task
    def data_quality_checks():

        script_path = "/opt/airflow/include/scripts/data_quality_checks.py"

        subprocess.run(
            [sys.executable, script_path],
            check=True
        )


    # Define task dependencies
    extract_task = extract_products()

    load_task = load_products()

    silver_task = bronze_to_silver()

    gold_task = silver_to_gold()

    quality_task = data_quality_checks()


    # Define execution order
    extract_task >> load_task >> silver_task >> gold_task >> quality_task
