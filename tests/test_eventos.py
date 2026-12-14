import pandas as pd
from app.eventos import filtrar_eventos

def criar_dados_teste():

    return pd.DataFrame([{"minute": 12, "second": 18, "period": 1, "team": "Brazil", "player": "Neymar da Silva Santos Junior", "type": "Shot", "shot_outcome": "Goal", "pass_goal_assist": False, "duel_type": None, "foul_committed_card": None, "bad_behaviour_card": None}, {"minute": 75, "second": 47, "period": 2, "team": "South Korea", "player": "Seung-Ho Paik", "type": "Shot", "shot_outcome": "Goal", "pass_goal_assist": False, "duel_type": None, "foul_committed_card": None, "bad_behaviour_card": None}, {"minute": 43, "second": 31, "period": 1, "team": "South Korea", "player": "Woo-Young Jung", "type": "Foul Committed", "shot_outcome": None, "pass_goal_assist": False, "duel_type": None, "foul_committed_card": "Yellow Card", "bad_behaviour_card": None}])

def test_filtrar_gol_coreia_em_portugues():

    dados = criar_dados_teste()
    resultado = filtrar_eventos(dados, tipo_evento="gols", equipe="Coreia do Sul")
    assert len(resultado) == 1
    assert resultado.iloc[0]["player"] == "Seung-Ho Paik"

def test_filtrar_gol_por_jogador():

    dados = criar_dados_teste()
    resultado = filtrar_eventos(dados, tipo_evento="gol", jogador="Seung-Ho Paik")
    assert len(resultado) == 1
    assert int(resultado.iloc[0]["minute"]) == 75

def test_filtrar_cartoes():

    dados = criar_dados_teste()
    resultado = filtrar_eventos(dados, tipo_evento="cartões")
    assert len(resultado) == 1
    assert resultado.iloc[0]["foul_committed_card"] == "Yellow Card"

def test_filtrar_primeiro_tempo():

    dados = criar_dados_teste()
    resultado = filtrar_eventos(dados, periodo=1)
    assert len(resultado) == 2

def test_periodo_invalido():

    dados = criar_dados_teste()

    try:

        filtrar_eventos(dados, periodo=3)

    except ValueError as erro:

        assert "Período inválido" in str(erro)

    else:

        raise AssertionError("Era esperado um erro para período inválido.")

def test_filtro_equipe_aceita_nome_em_ingles():

    dados = criar_dados_teste()
    resultado = filtrar_eventos(dados, tipo_evento="gols", equipe="South Korea")
    assert len(resultado) == 1
    assert resultado.iloc[0]["player"] == "Seung-Ho Paik"
