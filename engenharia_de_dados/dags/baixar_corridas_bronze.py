from datetime import timedelta

from airflow.sdk import dag, task

from bronze.baixar import baixar_yellow_taxi


@dag(
    schedule=None,
    catchup=False,
    max_active_runs=1,
    is_paused_upon_creation=False,
)
def baixar_corridas_bronze():
    """Baixa as corridas Yellow Taxi de janeiro de 2025 para a camada Bronze."""

    @task(retries=2, retry_delay=timedelta(minutes=1))
    def baixar_parquet() -> str:
        return str(baixar_yellow_taxi())

    baixar_parquet()


baixar_corridas_bronze()
