def tempo_em_atendimento(eventos, minuto_atual):
    # Soma os períodos ativos do chamado até o minuto atual.

    total_minutos = 0
    minuto_inicio = None

    for tipo_evento, minuto_evento in eventos:
        
        if tipo_evento == "início":
            minuto_inicio = minuto_evento
        else:
            total_minutos += minuto_evento - minuto_inicio
            minuto_inicio = None

    if minuto_inicio is not None:
        total_minutos += minuto_atual - minuto_inicio

    return total_minutos


eventos_do_enunciado = [("início", 5), ("pausa", 12), ("início", 20)]
minuto_atual = 29.7

total_minutos = tempo_em_atendimento(eventos_do_enunciado, minuto_atual)
total_sem_eventos = tempo_em_atendimento([], minuto_atual)

print(f"Tempo em atendimento: {total_minutos:g} minutos")
print(f"Sem eventos: {total_sem_eventos}")
