import pandas as pd
from app.dados import consultar_partida


# Identifica os principais eventos da partida.
def eventos_principais(id_partida: int):

    dados = consultar_partida(id_partida)
    dados = dados.sort_values(["period", "minute", "second"])

    eventos = []

    for _, evento in dados.iterrows():

        tipo = evento["type"]
        descricao = None

        if tipo == "Shot" and evento.get("shot_outcome") == "Goal":
            descricao = "Gol"

        elif tipo == "Pass" and evento.get("pass_goal_assist") == True:
            descricao = "Assistência"

        elif pd.notna(evento.get("foul_committed_card")):
            descricao = evento["foul_committed_card"]

        elif pd.notna(evento.get("bad_behaviour_card")):
            descricao = evento["bad_behaviour_card"]

        if descricao is not None:

            eventos.append({
                "minuto": int(evento["minute"]),
                "equipe": evento["team"],
                "jogador": evento["player"],
                "evento": descricao
            })

    return eventos
