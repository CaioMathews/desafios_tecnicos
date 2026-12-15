import subprocess
import sys
from datetime import timedelta

from airflow.sdk import dag, task
from pyspark.sql import SparkSession

from bronze.baixar import baixar_yellow_taxi
from silver.tratar import (
    CAMINHO_BRONZE,
    CAMINHO_SILVER,
    gravar_silver,
    tratar_corridas,
)


@dag(
    schedule=None,
    catchup=False,
    max_active_runs=1,
    is_paused_upon_creation=False,
)
def pipeline_yellow_taxi():
    """Processa as corridas de Yellow Taxi da Bronze até a Gold."""

    @task(retries=2, retry_delay=timedelta(minutes=1))
    def baixar_bronze() -> None:
        baixar_yellow_taxi()

    @task
    def tratar_silver() -> None:
        spark = (
            SparkSession.builder
            .master("local[2]")
            .appName("tratar-corridas-silver")
            .config("spark.sql.shuffle.partitions", "16")
            .config("spark.ui.showConsoleProgress", "false")
            .getOrCreate()
        )

        try:
            dados_bronze = spark.read.parquet(str(CAMINHO_BRONZE))
            dados_silver = tratar_corridas(dados_bronze)
            gravar_silver(dados_silver, CAMINHO_SILVER)
        finally:
            spark.stop()

    @task
    def carregar_silver() -> None:
        subprocess.run([sys.executable, "-m", "silver.carregar"], check=True)

    @task
    def criar_gold() -> None:
        subprocess.run(["dbt", "run"], check=True)

    bronze = baixar_bronze()
    silver = tratar_silver()
    carga = carregar_silver()
    gold = criar_gold()

    bronze >> silver >> carga >> gold


pipeline_yellow_taxi()
