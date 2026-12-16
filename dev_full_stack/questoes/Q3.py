def encaminhar(bloqueado, critico, horas_em_aberto):
    # Define o destino do chamado conforme bloqueio, urgência e prazo.
    
    if bloqueado == "sim":
        return "triagem"

    if critico == "sim" or horas_em_aberto >= 48:
        return "plantão"

    return "fila"

casos_do_enunciado = [
    ("sim", "sim", 60),
    ("não", "não", 48),
    ("não", "não", 47),
]

for resposta_bloqueio, resposta_criticidade, horas_em_aberto in casos_do_enunciado:

    destino = encaminhar(resposta_bloqueio, resposta_criticidade, horas_em_aberto)

    print(f"({resposta_bloqueio}, {resposta_criticidade}, {horas_em_aberto}) -> {destino}")
