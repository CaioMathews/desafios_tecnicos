def status_por_protocolo(eventos):
    # Retorna o status do evento mais recente de cada protocolo.

    ultimos_eventos = {}

    for protocolo, minuto, status in eventos:

        ultimo_evento = ultimos_eventos.get(protocolo)

        if ultimo_evento is not None:
            ultimo_minuto = ultimo_evento["minuto"]

            if minuto < ultimo_minuto:
                continue

        ultimos_eventos[protocolo] = {"minuto": minuto, "status": status}

    status_atual = {}

    for protocolo, ultimo_evento in ultimos_eventos.items():
        status_atual[protocolo] = ultimo_evento["status"]

    return status_atual


eventos_do_enunciado = [
    (3, 10, "aberto"),
    (5, 8, "aberto"),
    (3, 15, "fechado"),
    (3, 12, "pausado"),
    (5, 8, "fechado"),
]

status_atual = status_por_protocolo(eventos_do_enunciado)
print(status_atual)
