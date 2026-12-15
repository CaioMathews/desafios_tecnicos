def duracao_media(duracoes):
    # Calcula a média das durações dos chamados concluídos.

    total_minutos = 0
    quantidade_concluida = 0

    for duracao in duracoes:
        
        if duracao is None:
            continue

        total_minutos += duracao
        quantidade_concluida += 1

    if quantidade_concluida == 0:
        return None

    return total_minutos / quantidade_concluida


duracoes_do_enunciado = [10, None, 5]

media = duracao_media(duracoes_do_enunciado)
print(media)
