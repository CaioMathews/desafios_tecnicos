from datetime import date, datetime, timedelta

from pyspark.sql import SparkSession

from silver.tratar import tratar_corridas


EMBARQUE = datetime(2025, 1, 2, 23, 59)
DESEMBARQUE = EMBARQUE + timedelta(minutes=2)
ESQUEMA = (
    "caso int, tpep_pickup_datetime timestamp_ntz, "
    "tpep_dropoff_datetime timestamp_ntz, trip_distance double, total_amount double"
)


def tratar_amostra(spark, corridas):
    dados = spark.createDataFrame(corridas, ESQUEMA)

    return tratar_corridas(dados).orderBy("caso").collect()


def testar_remocao_de_duplicatas(spark):
    corrida = (1, EMBARQUE, DESEMBARQUE, 2.0, 10.0)
    resultado = tratar_amostra(spark, [corrida, corrida])

    assert len(resultado) == 1, "A corrida repetida deve aparecer uma vez."


def testar_horarios_invalidos(spark):
    anterior = EMBARQUE - timedelta(minutes=1)
    corridas = [
        (1, EMBARQUE, EMBARQUE, 2.0, 10.0),
        (2, EMBARQUE, anterior, 2.0, 10.0),
        (3, EMBARQUE, None, 2.0, 10.0),
    ]

    resultado = tratar_amostra(spark, corridas)

    assert len(resultado) == len(corridas)

    for corrida in resultado:
        assert corrida.is_valid_trip is False, f"Horário inválido aceito no caso {corrida.caso}."


def testar_distancia_invalida(spark):
    corridas = [
        (1, EMBARQUE, DESEMBARQUE, 0.0, 10.0),
        (2, EMBARQUE, DESEMBARQUE, -1.0, 10.0),
        (3, EMBARQUE, DESEMBARQUE, None, 10.0),
        (4, EMBARQUE, DESEMBARQUE, float("nan"), 10.0),
    ]

    resultado = tratar_amostra(spark, corridas)

    assert len(resultado) == len(corridas)

    for corrida in resultado:
        assert corrida.is_valid_trip is False, f"Distância inválida aceita no caso {corrida.caso}."


def testar_valor_invalido(spark):
    corridas = [
        (1, EMBARQUE, DESEMBARQUE, 2.0, -1.0),
        (2, EMBARQUE, DESEMBARQUE, 2.0, None),
        (3, EMBARQUE, DESEMBARQUE, 2.0, float("nan")),
    ]

    resultado = tratar_amostra(spark, corridas)

    assert len(resultado) == len(corridas)

    for corrida in resultado:
        assert corrida.is_valid_trip is False, f"Valor inválido aceito no caso {corrida.caso}."


def testar_anomalia_de_duracao(spark):
    limite = EMBARQUE + timedelta(hours=6)
    acima_do_limite = limite + timedelta(microseconds=1)
    corridas = [
        (1, EMBARQUE, limite, 2.0, 10.0),
        (2, EMBARQUE, acima_do_limite, 2.0, 10.0),
        (3, EMBARQUE, acima_do_limite, 0.0, 10.0),
    ]
    no_limite, anomala_valida, anomala_invalida = tratar_amostra(spark, corridas)

    assert no_limite.is_duration_anomaly is False
    assert anomala_valida.is_duration_anomaly is True
    assert anomala_valida.is_valid_trip is True
    assert anomala_invalida.is_duration_anomaly is True
    assert anomala_invalida.is_valid_trip is False


def testar_data_do_embarque(spark):
    corrida = (1, EMBARQUE, DESEMBARQUE, 2.0, 10.0)
    (resultado,) = tratar_amostra(spark, [corrida])

    assert resultado.pickup_date == date(2025, 1, 2)


def testar_duracao_em_minutos(spark):
    desembarque = EMBARQUE + timedelta(seconds=90)
    corrida = (1, EMBARQUE, desembarque, 2.0, 10.0)
    (resultado,) = tratar_amostra(spark, [corrida])

    assert resultado.trip_duration_minutes == 1.5


def testar_corrida_valida(spark):
    corrida = (1, EMBARQUE, DESEMBARQUE, 2.0, 0.0)
    (resultado,) = tratar_amostra(spark, [corrida])

    assert resultado.is_valid_trip is True, "Uma corrida pode ter valor total zero."


testes = (
    testar_remocao_de_duplicatas,
    testar_horarios_invalidos,
    testar_distancia_invalida,
    testar_valor_invalido,
    testar_anomalia_de_duracao,
    testar_data_do_embarque,
    testar_duracao_em_minutos,
    testar_corrida_valida,
)

spark = (
    SparkSession.builder
    .master("local[2]")
    .appName("validar-silver")
    .config("spark.sql.shuffle.partitions", "2")
    .config("spark.ui.showConsoleProgress", "false")
    .getOrCreate()
)

try:

    for teste in testes:
        teste(spark)
        print(f"{teste.__name__}: OK")

finally:
    spark.stop()
