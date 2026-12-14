from langchain.tools import tool
from app.dados import consultar_partida
from app.eventos import filtrar_eventos
from app.jogadores import comparar_jogadores_detalhado, ranking_jogadores_detalhado

@tool
def consultar_eventos_partida(id_partida: int, tipo_evento: str = "", periodo: int = 0, equipe: str = "", jogador: str = "") -> str:
    """
    Consulta eventos de uma partida por tipo, período, equipe ou jogador.

    Tipos aceitos: gols, assistências, cartões, finalizações, passes e desarmes.
    O período 0 representa a partida completa, 1 o primeiro tempo e 2 o segundo.
    Os nomes de equipes podem ser informados em português ou inglês.
    """

    if periodo not in [0, 1, 2]:

        return "Período inválido. Utilize 0, 1 ou 2."

    try:

        dados = consultar_partida(id_partida)
        dados = filtrar_eventos(dados, tipo_evento, periodo, equipe, jogador)

        if dados.empty:

            return "Nenhum evento encontrado com os filtros informados."

        colunas = ["minute", "second", "period", "team", "player", "type", "duel_type", "duel_outcome", "shot_outcome", "pass_goal_assist", "foul_committed_card", "bad_behaviour_card"]
        colunas = [coluna for coluna in colunas if coluna in dados.columns and dados[coluna].notna().any()]
        resultado = dados[colunas].head(50)

        return f"Eventos encontrados: {len(dados)}\n{resultado.to_string(index=False)}\nExibindo até 50 registros."

    except Exception as erro:

        return f"Não foi possível consultar os eventos: {erro}"

@tool
def comparar_jogadores(id_partida: int, nome_jogador_1: str, nome_jogador_2: str, periodo: int = 0) -> str:
    """
    Compara dois jogadores da mesma partida.

    Analisa passes, finalizações, tentativas de desarme e desarmes.
    Na partida completa, também compara os minutos jogados.
    O período 0 representa a partida completa, 1 o primeiro tempo e 2 o segundo.
    """

    try:

        comparacao = comparar_jogadores_detalhado(id_partida, nome_jogador_1, nome_jogador_2, periodo)
        periodo_texto = {0: "Partida completa", 1: "Primeiro tempo", 2: "Segundo tempo"}[periodo]
        resultado = [f"Comparação entre {comparacao['jogador_1']} e {comparacao['jogador_2']}", f"Período: {periodo_texto}", ""]

        for metrica in comparacao["metricas"]:

            resultado.append(f"{metrica['metrica']}: {metrica['valor_1']} x {metrica['valor_2']}")
            resultado.append(f"Melhor resultado: {metrica['melhor']}")

        resultado.append("")
        resultado.append(comparacao["resumo"])

        return "\n".join(resultado)

    except Exception as erro:

        return f"Não foi possível comparar os jogadores: {erro}"

@tool
def consultar_ranking_jogadores(id_partida: int, metrica: str = "passes", periodo: int = 0, limite: int = 5) -> str:
    """
    Identifica os jogadores com maiores valores em uma métrica da partida.

    Métricas aceitas: passes, finalizacoes, tentativas_desarme e desarmes.
    O período 0 representa a partida completa, 1 o primeiro tempo e 2 o segundo.
    Utilize para perguntas sobre quem teve mais passes, finalizações ou desarmes.
    """

    try:

        resultado = ranking_jogadores_detalhado(id_partida, metrica, periodo, limite)
        periodo_texto = {0: "Partida completa", 1: "Primeiro tempo", 2: "Segundo tempo"}[periodo]
        linhas = [f"Ranking de {resultado['metrica']}", f"Período: {periodo_texto}", ""]

        for posicao, jogador in enumerate(resultado["ranking"], start=1):

            linhas.append(f"{posicao}. {jogador['nome']} ({jogador['equipe']}): {jogador['valor']}")

        if not resultado["ranking"]:

            linhas.append("Não foram encontrados jogadores para a consulta.")

        return "\n".join(linhas)

    except Exception as erro:

        return f"Não foi possível gerar o ranking: {erro}"
