from statsbombpy import sb
from app.dados import consultar_partida


# Converte o tempo da partida em segundos.
def converter_segundos(tempo: str):

    minuto, segundo = tempo.split(":")

    return int(minuto) * 60 + int(segundo)


# Calcula o tempo em campo utilizando os dados das escalações.
def calcular_minutos(posicoes, dados):

    total = 0

    for posicao in posicoes:

        inicio = converter_segundos(posicao["from"])

        if posicao.get("to"):
            fim = converter_segundos(posicao["to"])

        else:
            finais = dados[dados["type"] == "Half End"]
            fim = int((finais["minute"] * 60 + finais["second"]).max())

        total += fim - inicio

    return round(total / 60, 2)


# Cria o perfil de um jogador da partida.
def perfil_jogador(id_partida: int, nome_jogador: str):

    dados = consultar_partida(id_partida)
    escalacoes = sb.lineups(match_id=id_partida)

    for equipe, jogadores in escalacoes.items():

        for _, jogador in jogadores.iterrows():

            nome = jogador["player_name"]
            apelido = str(jogador["player_nickname"])

            if nome_jogador.strip().lower() in [nome.lower(), apelido.lower()]:

                eventos = dados[dados["player_id"] == jogador["player_id"]]

                passes = eventos[eventos["type"] == "Pass"]

                finalizacoes = eventos[eventos["type"] == "Shot"]

                tentativas = eventos[
                    (eventos["type"] == "Duel") &
                    (eventos["duel_type"] == "Tackle")
                ]

                desarmes = tentativas[
                    tentativas["duel_outcome"].isin([
                        "Won",
                        "Success In Play",
                        "Success Out"
                    ])
                ]

                minutos = calcular_minutos(jogador["positions"], dados)

                return {
                    "nome": nome,
                    "equipe": equipe,
                    "passes": len(passes),
                    "finalizacoes": len(finalizacoes),
                    "tentativas_desarme": len(tentativas),
                    "desarmes": len(desarmes),
                    "minutos_jogados": minutos
                }

    raise ValueError("Jogador não encontrado na partida.")
