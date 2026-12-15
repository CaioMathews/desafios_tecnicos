def responsavel_com_maior_total(lancamentos):
    # Seleciona o responsável com mais minutos de atendimento.

    total_por_responsavel = {}

    for nome, minutos in lancamentos:

        if minutos <= 0:
            continue

        nome_normalizado = nome.strip().casefold()
        total_anterior = total_por_responsavel.get(nome_normalizado, 0)
        total_por_responsavel[nome_normalizado] = total_anterior + minutos

    responsavel_escolhido = None
    maior_total = 0

    for nome in sorted(total_por_responsavel):

        total = total_por_responsavel[nome]
        
        if total > maior_total:
            responsavel_escolhido = nome
            maior_total = total

    return responsavel_escolhido


lancamentos_do_enunciado = [(" Bia", 10), ("bia", 5), ("Ana", 15), ("Ana", -4)]

responsavel = responsavel_com_maior_total(lancamentos_do_enunciado)
print(responsavel)
