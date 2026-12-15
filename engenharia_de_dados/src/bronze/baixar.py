import logging
from pathlib import Path
from shutil import copyfileobj
from tempfile import TemporaryDirectory
from urllib.request import urlopen


MES_PADRAO = "2025-01"
MODELO_NOME_ARQUIVO = "yellow_tripdata_{mes}.parquet"
NOME_ARQUIVO = MODELO_NOME_ARQUIVO.format(mes=MES_PADRAO)
URL_DADOS = "https://d37ci6vzurychx.cloudfront.net/trip-data"
PASTA_BRONZE = Path(__file__).resolve().parents[2] / "data" / "bronze"

logger = logging.getLogger(__name__)


def tem_assinatura_parquet(caminho: Path) -> bool:

    if not caminho.is_file() or caminho.stat().st_size < 12:
        return False

    with caminho.open("rb") as arquivo:
        inicio = arquivo.read(4)
        arquivo.seek(-4, 2)
        fim = arquivo.read(4)

    return inicio == fim == b"PAR1"


def baixar_yellow_taxi(mes: str = MES_PADRAO) -> Path:

    nome_arquivo = MODELO_NOME_ARQUIVO.format(mes=mes)
    destino = PASTA_BRONZE / nome_arquivo

    if tem_assinatura_parquet(destino):
        logger.info("Arquivo já disponível na camada Bronze: %s", destino)
        return destino

    PASTA_BRONZE.mkdir(parents=True, exist_ok=True)

    with TemporaryDirectory(dir=PASTA_BRONZE) as pasta_temporaria:

        temporario = Path(pasta_temporaria) / nome_arquivo
        url_arquivo = f"{URL_DADOS}/{nome_arquivo}"

        with urlopen(url_arquivo, timeout=60) as resposta:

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
