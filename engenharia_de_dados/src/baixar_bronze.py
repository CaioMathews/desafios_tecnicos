import logging
from pathlib import Path
from shutil import copyfileobj
from tempfile import TemporaryDirectory
from urllib.request import urlopen


NOME_ARQUIVO = "yellow_tripdata_2025-01.parquet"
URL_ARQUIVO = (f"https://d37ci6vzurychx.cloudfront.net/trip-data/{NOME_ARQUIVO}")
PASTA_BRONZE = Path(__file__).resolve().parents[1] / "data" / "bronze"

logger = logging.getLogger(__name__)


def tem_assinatura_parquet(caminho: Path) -> bool:

    if not caminho.is_file() or caminho.stat().st_size < 12:
        return False

    with caminho.open("rb") as arquivo:
        inicio = arquivo.read(4)
        arquivo.seek(-4, 2)
        fim = arquivo.read(4)

    return inicio == fim == b"PAR1"


def baixar_yellow_taxi() -> Path:

    destino = PASTA_BRONZE / NOME_ARQUIVO

    if tem_assinatura_parquet(destino):
        logger.info("Arquivo já disponível na camada Bronze: %s", destino)
        return destino

    PASTA_BRONZE.mkdir(parents=True, exist_ok=True)

    with TemporaryDirectory(dir=PASTA_BRONZE) as pasta_temporaria:

        temporario = Path(pasta_temporaria) / NOME_ARQUIVO

        with urlopen(URL_ARQUIVO, timeout=60) as resposta:

            if resposta.status != 200:
                raise OSError(f"Resposta inesperada da TLC: HTTP {resposta.status}")

            tamanho_esperado = resposta.headers.get("Content-Length")

            with temporario.open("wb") as arquivo:
                copyfileobj(resposta, arquivo, length=1024 * 1024)

        tamanho = temporario.stat().st_size

        if tamanho_esperado is not None and tamanho != int(tamanho_esperado):
            raise OSError(f"Download incompleto: {tamanho} de {tamanho_esperado} bytes")

        if not tem_assinatura_parquet(temporario):
            raise OSError("O arquivo recebido não tem a assinatura esperada de um Parquet")

        temporario.replace(destino)

    logger.info("Arquivo salvo na camada Bronze: %s (%d bytes)", destino, tamanho)

    return destino
