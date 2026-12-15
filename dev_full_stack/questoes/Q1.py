def ordenar_protocolos(protocolos_com_prioridade):
    # Agrupa os protocolos por prioridade e mantém a primeira ocorrência.
    
    protocolos_registrados = set()
    protocolos_alta_prioridade = []
    outros_protocolos = []

    for protocolo, prioridade in protocolos_com_prioridade:
        
        if protocolo in protocolos_registrados:
            continue

        protocolos_registrados.add(protocolo)
        
        if prioridade == "alta":
            protocolos_alta_prioridade.append(protocolo)
        else:
            outros_protocolos.append(protocolo)

    return protocolos_alta_prioridade + outros_protocolos


protocolos_do_enunciado = [
    (7, "normal"),
    (2, "alta"),
    (7, "alta"),
    (5, "normal"),
    (9, "alta"),
]

protocolos_ordenados = ordenar_protocolos(protocolos_do_enunciado)

print(protocolos_ordenados)
