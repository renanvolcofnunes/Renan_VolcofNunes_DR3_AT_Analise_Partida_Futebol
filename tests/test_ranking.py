import pandas as pd
from app import jogadores

def test_ranking_de_passes(monkeypatch):

    dados = pd.DataFrame([{"player": "Jogador A", "type": "Pass", "duel_type": None, "duel_outcome": None}, {"player": "Jogador A", "type": "Pass", "duel_type": None, "duel_outcome": None}, {"player": "Jogador B", "type": "Pass", "duel_type": None, "duel_outcome": None}])
    jogadores_teste = [{"nome": "Jogador A", "equipe": "Equipe A"}, {"nome": "Jogador B", "equipe": "Equipe B"}]
    monkeypatch.setattr(jogadores, "consultar_partida", lambda id_partida: dados)
    monkeypatch.setattr(jogadores, "listar_jogadores", lambda id_partida: jogadores_teste)
    resultado = jogadores.ranking_jogadores_detalhado(3869253, "passes", 0, 5)
    assert resultado["ranking"][0]["nome"] == "Jogador A"
    assert resultado["ranking"][0]["valor"] == 2
    assert resultado["ranking"][1]["valor"] == 1

def test_ranking_rejeita_metrica_invalida():

    try:

        jogadores.ranking_jogadores_detalhado(3869253, "gols", 0, 5)

    except ValueError as erro:

        assert "Métrica inválida" in str(erro)

    else:

        raise AssertionError("Era esperado um erro para métrica inválida.")
