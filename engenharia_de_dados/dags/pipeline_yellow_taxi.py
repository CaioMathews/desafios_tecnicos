import subprocess
import sys
from datetime import timedelta
from pathlib import Path

from airflow.sdk import dag, task
from pyspark.sql import SparkSession

from bronze.baixar import baixar_yellow_taxi
from silver.tratar import (
    CAMINHO_SILVER,
    gravar_silver,
    tratar_corridas,
)


MESES = ("2025-01", "2025-02")


@dag(
    schedule=None,
    catchup=False,
    max_active_runs=1,
    is_paused_upon_creation=False,
)
def pipeline_yellow_taxi():
    """Processa as corridas de Yellow Taxi da Bronze até a Gold."""

    @task(retries=2, retry_delay=timedelta(minutes=1))
    def baixar_bronze() -> list[str]:
        caminhos = []

        for mes in MESES:
            caminhos.append(str(baixar_yellow_taxi(mes)))

        return caminhos

    @task
    def tratar_silver(caminhos_bronze: list[str]) -> list[str]:
        spark = (
            SparkSession.builder
            .master("local[2]")
            .appName("tratar-corridas-silver")
            .config("spark.sql.shuffle.partitions", "16")
            .config("spark.ui.showConsoleProgress", "false")
            .getOrCreate()
        )

        caminhos_silver = []

        try:
            for caminho_bronze in caminhos_bronze:
                destino = CAMINHO_SILVER.parent / Path(caminho_bronze).name
                dados_bronze = spark.read.parquet(caminho_bronze)
                dados_silver = tratar_corridas(dados_bronze)
                gravar_silver(dados_silver, destino)

                caminhos_silver.append(str(destino))
        finally:
            spark.stop()

        return caminhos_silver

    @task
    def carregar_silver(caminhos_silver: list[str]) -> None:
        comando = [sys.executable, "-m", "silver.carregar"]
        comando.extend(caminhos_silver)
        subprocess.run(comando, check=True)

    @task
    def criar_gold() -> None:
        subprocess.run(["dbt", "run"], check=True)

    caminhos_bronze = baixar_bronze()
    caminhos_silver = tratar_silver(caminhos_bronze)
    carga = carregar_silver(caminhos_silver)
    carga >> criar_gold()


pipeline_yellow_taxi()
