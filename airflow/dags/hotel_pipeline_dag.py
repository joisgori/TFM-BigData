"""
DAG: hotel_pipeline
Orquesta el pipeline completo de datos de Expedia Hotel Recommendations

Flujo:
    start
      ↓
    validate_raw_data
      ↓
    spark_ingest_bronze
      ↓
    spark_transform_silver
      ↓
    dbt_run_staging
      ↓
    dbt_test_staging
      ↓
    dbt_run_marts
      ↓
    dbt_test_marts
      ↓
    dbt_generate_docs
      ↓
    notify_success
"""

from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.python import PythonOperator
from airflow.operators.empty import EmptyOperator
from airflow.utils.dates import days_ago
import logging
import os

logger = logging.getLogger(__name__)

# ──────────────────────────────────────────
# CONFIGURACIÓN BASE
# ──────────────────────────────────────────
PROJECT_ROOT = "/opt/airflow"
DATA_PATH    = f"{PROJECT_ROOT}/data"
SPARK_PATH   = f"{PROJECT_ROOT}/spark/jobs"
DBT_PATH     = f"{PROJECT_ROOT}/dbt"
VENV_PYTHON  = f"{PROJECT_ROOT}/.venv/bin/python3"

default_args = {
    "owner":            "jois-dev",
    "depends_on_past":  False,
    "start_date":       days_ago(1),
    "email_on_failure": False,
    "email_on_retry":   False,
    "retries":          1,
    "retry_delay":      timedelta(minutes=5),
}

# ──────────────────────────────────────────
# DAG
# ──────────────────────────────────────────
with DAG(
    dag_id="hotel_pipeline",
    default_args=default_args,
    description="Pipeline end-to-end Expedia Hotel Analytics",
    schedule_interval="0 2 * * *",   # Cada día a las 2AM
    catchup=False,
    max_active_runs=1,
    tags=["tfm", "bigdata", "expedia", "spark", "dbt"],
) as dag:

    # ── 0. Start ──
    start = EmptyOperator(task_id="start")

    # ── 1. Validar que existan los archivos raw ──
    def validate_raw_data(**context):
        required_files = [
            f"{DATA_PATH}/raw/train.csv",
            f"{DATA_PATH}/raw/destinations.csv",
        ]
        for f in required_files:
            if not os.path.exists(f):
                raise FileNotFoundError(f"Archivo raw no encontrado: {f}")
            size_gb = os.path.getsize(f) / (1024**3)
            logger.info(f"✅ {f} — {size_gb:.2f} GB")
        logger.info("Validación de archivos raw completada")

    validate_raw = PythonOperator(
        task_id="validate_raw_data",
        python_callable=validate_raw_data,
        provide_context=True,
    )

    # ── 2. Spark: Raw → Bronze ──
    spark_bronze = BashOperator(
        task_id="spark_ingest_bronze",
        bash_command=f"""
            cd {PROJECT_ROOT} && \
            {VENV_PYTHON} {SPARK_PATH}/01_ingest_bronze.py
        """,
        execution_timeout=timedelta(minutes=30),
    )

    # ── 3. Spark: Bronze → Silver ──
    spark_silver = BashOperator(
        task_id="spark_transform_silver",
        bash_command=f"""
            cd {PROJECT_ROOT} && \
            {VENV_PYTHON} {SPARK_PATH}/02_transform_silver.py
        """,
        execution_timeout=timedelta(minutes=45),
    )

    # ── 4. dbt: Staging run ──
    dbt_staging_run = BashOperator(
        task_id="dbt_run_staging",
        bash_command=f"""
            cd {DBT_PATH} && \
            dbt run --select staging --profiles-dir {DBT_PATH}
        """,
        execution_timeout=timedelta(minutes=10),
    )

    # ── 5. dbt: Staging tests ──
    dbt_staging_test = BashOperator(
        task_id="dbt_test_staging",
        bash_command=f"""
            cd {DBT_PATH} && \
            dbt test --select staging --profiles-dir {DBT_PATH}
        """,
        execution_timeout=timedelta(minutes=10),
    )

    # ── 6. dbt: Marts run ──
    dbt_marts_run = BashOperator(
        task_id="dbt_run_marts",
        bash_command=f"""
            cd {DBT_PATH} && \
            dbt run --select marts --profiles-dir {DBT_PATH}
        """,
        execution_timeout=timedelta(minutes=15),
    )

    # ── 7. dbt: Marts tests ──
    dbt_marts_test = BashOperator(
        task_id="dbt_test_marts",
        bash_command=f"""
            cd {DBT_PATH} && \
            dbt test --select marts --profiles-dir {DBT_PATH}
        """,
        execution_timeout=timedelta(minutes=10),
    )

    # ── 8. dbt: Generar documentación ──
    dbt_docs = BashOperator(
        task_id="dbt_generate_docs",
        bash_command=f"""
            cd {DBT_PATH} && \
            dbt docs generate --profiles-dir {DBT_PATH}
        """,
        execution_timeout=timedelta(minutes=5),
    )

    # ── 9. Notificación final ──
    def notify_success(**context):
        dag_run = context["dag_run"]
        logger.info("=" * 50)
        logger.info("🏁 PIPELINE COMPLETADO EXITOSAMENTE")
        logger.info(f"DAG:        {dag_run.dag_id}")
        logger.info(f"Run ID:     {dag_run.run_id}")
        logger.info(f"Ejecución:  {dag_run.execution_date}")
        logger.info("Tablas generadas:")
        logger.info("  - data/bronze/train")
        logger.info("  - data/bronze/destinations")
        logger.info("  - data/silver/train")
        logger.info("  - mart_conversion_funnel")
        logger.info("  - mart_travel_segments")
        logger.info("  - mart_booking_patterns")
        logger.info("  - mart_hotel_performance")
        logger.info("=" * 50)

    notify = PythonOperator(
        task_id="notify_success",
        python_callable=notify_success,
        provide_context=True,
    )

    # ── Fin ──
    end = EmptyOperator(task_id="end")

    # ──────────────────────────────────────────
    # DEPENDENCIAS — Orden de ejecución
    # ──────────────────────────────────────────
    (
        start
        >> validate_raw
        >> spark_bronze
        >> spark_silver
        >> dbt_staging_run
        >> dbt_staging_test
        >> dbt_marts_run
        >> dbt_marts_test
        >> dbt_docs
        >> notify
        >> end
    )
