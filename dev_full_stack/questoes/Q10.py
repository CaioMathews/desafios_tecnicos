from dataclasses import dataclass


@dataclass(frozen=True)
class CasoDeReabertura:
    status: str
    dias_desde_encerramento: int
    resultado_esperado: bool
    defeito_detectado: str


CASOS_DE_REABERTURA = (

    CasoDeReabertura(
        status="fechado",
        dias_desde_encerramento=7,
        resultado_esperado=True,
        defeito_detectado="Aceitar apenas prazos menores que sete dias",
    ),

    CasoDeReabertura(
        status="aberto",
        dias_desde_encerramento=3,
        resultado_esperado=False,
        defeito_detectado="Ignorar o status",
    ),

    CasoDeReabertura(
        status="fechado",
        dias_desde_encerramento=8,
        resultado_esperado=False,
        defeito_detectado="Ignorar o prazo",
    ),

)


def pode_reabrir(status, dias_desde_encerramento):
    # Verifica se o chamado fechado ainda está no prazo de reabertura.
    
    if status != "fechado":
        return False

    return dias_desde_encerramento <= 7


for caso in CASOS_DE_REABERTURA:

    resultado = pode_reabrir(caso.status, caso.dias_desde_encerramento)

    print(
        f"{caso.status}, {caso.dias_desde_encerramento} dias: {resultado} "
        f"(esperado: {caso.resultado_esperado}). Detecta: {caso.defeito_detectado}."
    )

    assert resultado == caso.resultado_esperado, caso.defeito_detectado
