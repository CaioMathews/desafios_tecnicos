from pathlib import Path
from tempfile import TemporaryDirectory

from pyspark.sql import DataFrame
from pyspark.sql import functions as F

from bronze.baixar import NOME_ARQUIVO, PASTA_BRONZE


CAMINHO_BRONZE = PASTA_BRONZE / NOME_ARQUIVO
CAMINHO_SILVER = PASTA_BRONZE.parent / "silver" / NOME_ARQUIVO
MICROSSEGUNDOS_POR_MINUTO = 60_000_000
LIMITE_DURACAO_MINUTOS = 6 * 60


def remover_duplicatas(dados: DataFrame) -> DataFrame:
    return dados.dropDuplicates()


def calcular_colunas_de_tempo(dados: DataFrame) -> DataFrame:
    embarque = F.col("tpep_pickup_datetime")
    desembarque = F.col("tpep_dropoff_datetime")

    duracao_minutos = (
        F.timestamp_diff("MICROSECOND", embarque, desembarque)
        / MICROSSEGUNDOS_POR_MINUTO
    )

    return dados.withColumns(
        {
            "pickup_date": F.to_date(embarque),
            "trip_duration_minutes": duracao_minutos,
        }
    )


def marcar_validade(dados: DataFrame) -> DataFrame:
    embarque = F.col("tpep_pickup_datetime")
    desembarque = F.col("tpep_dropoff_datetime")
    distancia = F.col("trip_distance")
    valor_total = F.col("total_amount")

    corrida_valida = (
        (desembarque > embarque)
        & (distancia > 0)
        & ~F.isnan(distancia)
        & (valor_total >= 0)
        & ~F.isnan(valor_total)
    )

    return dados.withColumn("is_valid_trip", F.coalesce(corrida_valida, F.lit(False)))


def sinalizar_anomalias(dados: DataFrame) -> DataFrame:
    duracao_acima_do_limite = F.col("trip_duration_minutes") > LIMITE_DURACAO_MINUTOS

    return dados.withColumn(
        "is_duration_anomaly", F.coalesce(duracao_acima_do_limite, F.lit(False))
    )


def tratar_corridas(dados_bronze: DataFrame) -> DataFrame:
    sem_duplicatas = remover_duplicatas(dados_bronze)
    com_duracao = calcular_colunas_de_tempo(sem_duplicatas)
    com_validade = marcar_validade(com_duracao)

    return sinalizar_anomalias(com_validade)


def gravar_silver(dados_silver: DataFrame, destino: Path) -> None:
    destino.parent.mkdir(parents=True, exist_ok=True)

    # Consolida a saída deste mês em um arquivo e publica após a escrita.
    with TemporaryDirectory(dir=destino.parent) as pasta_temporaria:

        pasta_saida = Path(pasta_temporaria) / "parquet"
        dados_silver.coalesce(1).write.parquet(str(pasta_saida))

        (arquivo_parquet,) = pasta_saida.glob("part-*.parquet")
        arquivo_parquet.replace(destino)
