import re
from decimal import Decimal

def importar_lote(linhas):
    # Separa os protocolos válidos dos números das linhas rejeitadas.

    protocolos_validos = []
    linhas_rejeitadas = []

    for numero_linha, linha in enumerate(linhas, start=1):

        campos = linha.split(";")

        if len(campos) != 2:
            linhas_rejeitadas.append(numero_linha)
            continue

        texto_protocolo, titulo = campos
        protocolo_so_tem_digitos = re.fullmatch(r"[0-9]+", texto_protocolo)
        titulo_tem_tamanho_minimo = len(titulo.strip()) >= 3

        if not protocolo_so_tem_digitos or not titulo_tem_tamanho_minimo:
            linhas_rejeitadas.append(numero_linha)
            continue

        protocolo = int(Decimal(texto_protocolo))
        
        if protocolo == 0:
            linhas_rejeitadas.append(numero_linha)
            continue

        protocolos_validos.append(protocolo)

    return protocolos_validos, linhas_rejeitadas


linhas_do_enunciado = ["12; Rede ", "x;Email", "15; ab ", "18;VPN", "19"]

protocolos, rejeitadas = importar_lote(linhas_do_enunciado)

print(f"Protocolos válidos: {protocolos}")
print(f"Linhas rejeitadas: {rejeitadas}")
