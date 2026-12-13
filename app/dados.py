from statsbombpy import sb


# Consulta os dados brutos de uma partida pelo ID.
def consultar_partida(id_partida: int):

    dados = sb.events(match_id=id_partida)

    return dados
