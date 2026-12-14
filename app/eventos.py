import unicodedata
import pandas as pd
from app.dados import consultar_partida

def normalizar_texto(valor: str):

    texto = str(valor).strip().casefold()
    texto = unicodedata.normalize("NFKD", texto)

    return "".join(caractere for caractere in texto if not unicodedata.combining(caractere))

def normalizar_equipe(equipe: str):

    equipe_normalizada = normalizar_texto(equipe)
    equipes = {"brasil": "Brazil", "brazil": "Brazil", "coreia do sul": "South Korea", "coreia": "South Korea", "south korea": "South Korea"}

    return equipes.get(equipe_normalizada, equipe.strip())

def classificar_evento(evento):

    tipo = str(evento.get("type", ""))

    if tipo == "Shot" and str(evento.get("shot_outcome", "")) == "Goal":

        return "Gol"

    assistencia = evento.get("pass_goal_assist", False)

    if tipo == "Pass" and pd.notna(assistencia) and str(assistencia).strip().casefold() in ["true", "1", "yes"]:

        return "Assistência"

    cartao = evento.get("foul_committed_card")

    if pd.notna(cartao):

        return str(cartao)

    cartao = evento.get("bad_behaviour_card")

    if pd.notna(cartao):

        return str(cartao)

    return tipo

def filtrar_eventos(dados, tipo_evento: str = "", periodo: int = 0, equipe: str = "", jogador: str = ""):

    if periodo not in [0, 1, 2]:

        raise ValueError("Período inválido. Utilize 0, 1 ou 2.")

    resultado = dados.copy()

    if periodo != 0:

        resultado = resultado[resultado["period"] == periodo]

    tipo = normalizar_texto(tipo_evento)

    if tipo in ["gol", "gols"]:

        if "shot_outcome" not in resultado.columns:

            return resultado.iloc[0:0]

        resultado = resultado[(resultado["type"] == "Shot") & (resultado["shot_outcome"].fillna("").str.casefold() == "goal")]

    elif tipo in ["assistencia", "assistencias"]:

        assistencias = resultado.get("pass_goal_assist", pd.Series(False, index=resultado.index))
        resultado = resultado[(resultado["type"] == "Pass") & assistencias.fillna(False).astype(str).str.casefold().isin(["true", "1", "yes"])]

    elif tipo in ["cartao", "cartoes"]:

        cartoes = pd.Series(False, index=resultado.index)

        for coluna in ["foul_committed_card", "bad_behaviour_card"]:

            if coluna in resultado.columns:

                cartoes = cartoes | resultado[coluna].notna()

        resultado = resultado[cartoes]

    elif tipo in ["finalizacao", "finalizacoes"]:

        resultado = resultado[resultado["type"] == "Shot"]

    elif tipo in ["passe", "passes"]:

        resultado = resultado[resultado["type"] == "Pass"]

    elif tipo in ["desarme", "desarmes"]:

        if "duel_type" not in resultado.columns:

            return resultado.iloc[0:0]

        resultado = resultado[(resultado["type"] == "Duel") & (resultado["duel_type"] == "Tackle")]

    elif tipo:

        resultado = resultado[resultado["type"].fillna("").apply(lambda valor: tipo in normalizar_texto(valor))]

    if equipe:

        equipe_consulta = normalizar_equipe(equipe)
        resultado = resultado[resultado["team"].fillna("").apply(lambda valor: normalizar_texto(valor) == normalizar_texto(equipe_consulta))]

    if jogador:

        jogador_consulta = normalizar_texto(jogador)
        resultado = resultado[resultado["player"].fillna("").apply(lambda valor: jogador_consulta in normalizar_texto(valor))]

    return resultado.sort_values(["period", "minute", "second"], na_position="last")

def eventos_principais(id_partida: int):

    dados = consultar_partida(id_partida)
    dados = dados.sort_values(["period", "minute", "second"], na_position="last")
    eventos = []

    for _, evento in dados.iterrows():

        descricao = classificar_evento(evento)

        if descricao not in ["Gol", "Assistência", "Yellow Card", "Red Card", "Second Yellow"]:

            continue

        eventos.append({"minuto": int(evento["minute"]), "segundo": int(evento["second"]), "periodo": int(evento["period"]), "equipe": str(evento.get("team", "")), "jogador": str(evento.get("player", "")), "evento": descricao})

    return eventos

def eventos_para_tabela(dados):

    registros = []

    for _, evento in dados.iterrows():

        registros.append({"Minuto": int(evento["minute"]) if pd.notna(evento.get("minute")) else 0, "Segundo": int(evento["second"]) if pd.notna(evento.get("second")) else 0, "Tempo": int(evento["period"]) if pd.notna(evento.get("period")) else 0, "Equipe": evento.get("team", ""), "Jogador": evento.get("player", ""), "Evento": classificar_evento(evento), "Resultado": evento.get("shot_outcome", "")})

    return pd.DataFrame(registros)
