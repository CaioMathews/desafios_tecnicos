from pathlib import Path

import psycopg
from psycopg import sql
from pyarrow.parquet import ParquetFile

from silver.tratar import CAMINHO_SILVER


TAMANHO_LOTE = 10_000
COLUNAS = (
    ("VendorID", "vendor_id"),
    ("tpep_pickup_datetime", "tpep_pickup_datetime"),
    ("tpep_dropoff_datetime", "tpep_dropoff_datetime"),
    ("passenger_count", "passenger_count"),
    ("trip_distance", "trip_distance"),
    ("RatecodeID", "rate_code_id"),
    ("store_and_fwd_flag", "store_and_fwd_flag"),
    ("PULocationID", "pu_location_id"),
    ("DOLocationID", "do_location_id"),
    ("payment_type", "payment_type"),
    ("fare_amount", "fare_amount"),
    ("extra", "extra"),
    ("mta_tax", "mta_tax"),
    ("tip_amount", "tip_amount"),
    ("tolls_amount", "tolls_amount"),
    ("improvement_surcharge", "improvement_surcharge"),
    ("total_amount", "total_amount"),
    ("congestion_surcharge", "congestion_surcharge"),
    ("Airport_fee", "airport_fee"),
    ("cbd_congestion_fee", "cbd_congestion_fee"),
    ("pickup_date", "pickup_date"),
    ("trip_duration_minutes", "trip_duration_minutes"),
    ("is_valid_trip", "is_valid_trip"),
    ("is_duration_anomaly", "is_duration_anomaly"),
)


def carregar_corridas(caminho: Path = CAMINHO_SILVER) -> int:
    colunas_parquet = []
    colunas_postgres = []

    for origem, destino in COLUNAS:
        colunas_parquet.append(origem)
        colunas_postgres.append(sql.Identifier(destino))

    comando = sql.SQL("COPY silver.yellow_taxi_trips ({}) FROM STDIN").format(
        sql.SQL(", ").join(colunas_postgres)
    )

    with caminho.open("rb") as arquivo, psycopg.connect() as conexao:
        parquet = ParquetFile(arquivo)
        total_esperado = parquet.metadata.num_rows

        if total_esperado == 0:
            raise ValueError("O Parquet da Silver está vazio.")

        faltantes = set(colunas_parquet).difference(parquet.schema_arrow.names)

        if faltantes:
            raise ValueError(f"Colunas ausentes no Parquet: {sorted(faltantes)}")

        with conexao.cursor() as cursor:
            # A substituição e a conferência fazem parte da mesma transação.
            cursor.execute("TRUNCATE silver.yellow_taxi_trips")

            with cursor.copy(comando) as copia:

                for lote in parquet.iter_batches(batch_size=TAMANHO_LOTE, columns=colunas_parquet):
                    dados_lote = lote.to_pydict()
                    valores_por_coluna = []

                    for nome in colunas_parquet:
                        valores_por_coluna.append(dados_lote[nome])

                    for linha in zip(*valores_por_coluna, strict=True):
                        copia.write_row(linha)

            cursor.execute("SELECT COUNT(*) FROM silver.yellow_taxi_trips")
            total_carregado, = cursor.fetchone()

            if total_carregado != total_esperado:
                raise RuntimeError(f"Carga incompleta: {total_carregado} de {total_esperado} corridas.")

    return total_carregado


total = carregar_corridas()
print(f"{total} corridas carregadas em silver.yellow_taxi_trips.")
