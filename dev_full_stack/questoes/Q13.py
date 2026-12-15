def reconciliar_protocolos(servidor, aplicativo):
    # Retorna os protocolos exclusivos de cada lista em ordem crescente.
    
    ids_servidor = set(servidor)
    ids_aplicativo = set(aplicativo)

    somente_servidor = sorted(ids_servidor - ids_aplicativo)
    somente_aplicativo = sorted(ids_aplicativo - ids_servidor)

    return somente_servidor, somente_aplicativo


servidor = [8, 4, 4, 10, 2]
aplicativo = [4, 7, 7, 2]

somente_servidor, somente_aplicativo = reconciliar_protocolos(servidor, aplicativo)

print(f"Somente no servidor: {somente_servidor}")
print(f"Somente no aplicativo: {somente_aplicativo}")
