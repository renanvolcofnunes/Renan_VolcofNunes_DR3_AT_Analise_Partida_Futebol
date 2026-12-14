from functools import lru_cache
import pandas as pd
from statsbombpy import sb
from app.dados import consultar_partida
from app.eventos import normalizar_texto

def converter_segundos(tempo: str):

    if not tempo or not isinstance(tempo, str):

        return 0

    minuto, segundo = tempo.split(":")

    return int(minuto) * 60 + int(segundo)

def calcular_minutos(posicoes, dados):

    if not isinstance(posicoes, list):

        return 0.0

    total = 0

    for posicao in posicoes:

        inicio_texto = posicao.get("from")

        if not inicio_texto:

            continue

        inicio = converter_segundos(inicio_texto)
        fim_texto = posicao.get("to")

        if fim_texto:

            fim = converter_segundos(fim_texto)

        else:

            tempos = dados["minute"].fillna(0) * 60 + dados["second"].fillna(0)
            fim = int(tempos.max()) if not tempos.empty else inicio

        if fim > inicio:

            total += fim - inicio

    return round(total / 60, 2)

@lru_cache(maxsize=32)
def _consultar_escalacoes_cache(id_partida: int):

    escalacoes = sb.lineups(match_id=id_partida)

    if not escalacoes:

        raise ValueError("Não foram encontradas escalações para a partida.")

    return escalacoes

def _consultar_escalacoes(id_partida: int):

    try:

        escalacoes = _consultar_escalacoes_cache(id_partida)

        return {equipe: jogadores.copy() for equipe, jogadores in escalacoes.items()}

    except ValueError:

        raise

    except Exception as erro:

        raise RuntimeError(f"Não foi possível consultar as escalações: {erro}") from erro

def listar_jogadores(id_partida: int):

    escalacoes = _consultar_escalacoes(id_partida)
    jogadores_encontrados = []

    for equipe, jogadores in escalacoes.items():

        for _, jogador in jogadores.iterrows():

            nome = str(jogador.get("player_name", "")).strip()
            apelido = jogador.get("player_nickname")

            if pd.isna(apelido):

                apelido = ""

            else:

                apelido = str(apelido).strip()

            jogadores_encontrados.append({"nome": nome, "apelido": apelido, "equipe": str(equipe), "exibicao": apelido if apelido else nome})

    return sorted(jogadores_encontrados, key=lambda jogador: (normalizar_texto(jogador["equipe"]), normalizar_texto(jogador["nome"])))

def _localizar_jogador(id_partida: int, nome_jogador: str):

    if not nome_jogador or not nome_jogador.strip():

        raise ValueError("Informe o nome do jogador.")

    escalacoes = _consultar_escalacoes(id_partida)
    consulta = normalizar_texto(nome_jogador)
    encontrados = []

    for equipe, jogadores in escalacoes.items():

        for _, jogador in jogadores.iterrows():

            nome = str(jogador.get("player_name", "")).strip()
            apelido = jogador.get("player_nickname")
            apelido = "" if pd.isna(apelido) else str(apelido).strip()
            nomes = [normalizar_texto(nome), normalizar_texto(apelido)]

            if consulta in nomes:

                return equipe, jogador

            if any(consulta in valor for valor in nomes if valor):

                encontrados.append((equipe, jogador))

    if len(encontrados) == 1:

        return encontrados[0]

    if len(encontrados) > 1:

        nomes = [str(jogador.get("player_name", "")) for _, jogador in encontrados]
        raise ValueError("A busca encontrou mais de um jogador: " + ", ".join(nomes) + ". Informe o nome completo.")

    raise ValueError("Jogador não encontrado na partida.")

def calcular_estatisticas_periodo(dados, nome_jogador):

    jogador = dados[dados["player"].fillna("").apply(lambda valor: normalizar_texto(valor) == normalizar_texto(nome_jogador))]
    passes = jogador[jogador["type"] == "Pass"]
    finalizacoes = jogador[jogador["type"] == "Shot"]
    tentativas = jogador[(jogador["type"] == "Duel") & (jogador["duel_type"] == "Tackle")]
    desarmes = tentativas[tentativas["duel_outcome"].isin(["Won", "Success In Play", "Success Out"])]

    return {"passes": int(len(passes)), "finalizacoes": int(len(finalizacoes)), "tentativas_desarme": int(len(tentativas)), "desarmes": int(len(desarmes))}

def perfil_jogador(id_partida: int, nome_jogador: str):

    dados = consultar_partida(id_partida)
    equipe, jogador = _localizar_jogador(id_partida, nome_jogador)
    nome = str(jogador["player_name"])
    estatisticas = calcular_estatisticas_periodo(dados, nome)
    posicoes = jogador.get("positions", [])
    minutos = calcular_minutos(posicoes, dados)
    apelido = jogador.get("player_nickname")

    if pd.isna(apelido):

        apelido = ""

    return {"nome": nome, "apelido": str(apelido), "equipe": str(equipe), "passes": estatisticas["passes"], "finalizacoes": estatisticas["finalizacoes"], "tentativas_desarme": estatisticas["tentativas_desarme"], "desarmes": estatisticas["desarmes"], "minutos_jogados": minutos}

def comparar_jogadores_detalhado(id_partida: int, nome_jogador_1: str, nome_jogador_2: str, periodo: int = 0):

    if periodo not in [0, 1, 2]:

        raise ValueError("Período inválido. Utilize 0, 1 ou 2.")

    if normalizar_texto(nome_jogador_1) == normalizar_texto(nome_jogador_2):

        raise ValueError("Informe dois jogadores diferentes.")

    jogador_1 = perfil_jogador(id_partida, nome_jogador_1)
    jogador_2 = perfil_jogador(id_partida, nome_jogador_2)

    if periodo == 0:

        estatisticas_1 = jogador_1
        estatisticas_2 = jogador_2

    else:

        dados = consultar_partida(id_partida)
        dados = dados[dados["period"] == periodo]
        estatisticas_1 = calcular_estatisticas_periodo(dados, jogador_1["nome"])
        estatisticas_2 = calcular_estatisticas_periodo(dados, jogador_2["nome"])

    metricas = [("passes", "Passes"), ("finalizacoes", "Finalizações"), ("tentativas_desarme", "Tentativas de desarme"), ("desarmes", "Desarmes")]

    if periodo == 0:

        metricas.append(("minutos_jogados", "Minutos jogados"))

    comparacao = []

    for chave, descricao in metricas:

        valor_1 = estatisticas_1[chave]
        valor_2 = estatisticas_2[chave]

        if valor_1 > valor_2:

            melhor = jogador_1["nome"]

        elif valor_2 > valor_1:

            melhor = jogador_2["nome"]

        else:

            melhor = "Empate"

        comparacao.append({"metrica": descricao, "valor_1": valor_1, "valor_2": valor_2, "melhor": melhor})

    destaques = [item["melhor"] for item in comparacao if item["melhor"] != "Empate"]

    if not destaques:

        resumo = "Os jogadores apresentaram resultados iguais nas métricas consultadas."

    elif len(set(destaques)) == 1:

        resumo = f"{destaques[0]} apresentou os maiores resultados nas métricas em que houve diferença."

    else:

        resumo = "O desempenho foi dividido entre os jogadores. Consulte cada métrica para identificar os destaques."

    return {"jogador_1": jogador_1["nome"], "jogador_2": jogador_2["nome"], "equipe_1": jogador_1["equipe"], "equipe_2": jogador_2["equipe"], "periodo": periodo, "metricas": comparacao, "resumo": resumo}

def ranking_jogadores_detalhado(id_partida: int, metrica: str = "passes", periodo: int = 0, limite: int = 5):

    if periodo not in [0, 1, 2]:

        raise ValueError("Período inválido. Utilize 0, 1 ou 2.")

    if limite < 1 or limite > 20:

        raise ValueError("O limite deve estar entre 1 e 20.")

    metricas = {"passes": "passes", "finalizacoes": "finalizacoes", "finalizacao": "finalizacoes", "desarmes": "desarmes", "desarme": "desarmes", "tentativas_de_desarme": "tentativas_desarme", "tentativas_desarme": "tentativas_desarme"}
    chave = normalizar_texto(metrica).replace(" ", "_")

    if chave not in metricas:

        raise ValueError("Métrica inválida. Utilize passes, finalizacoes, tentativas_desarme ou desarmes.")

    chave = metricas[chave]
    dados = consultar_partida(id_partida)

    if periodo != 0:

        dados = dados[dados["period"] == periodo]

    ranking = []

    for jogador in listar_jogadores(id_partida):

        estatisticas = calcular_estatisticas_periodo(dados, jogador["nome"])
        ranking.append({"nome": jogador["nome"], "equipe": jogador["equipe"], "valor": estatisticas[chave]})

    ranking.sort(key=lambda item: (-item["valor"], normalizar_texto(item["nome"])))

    return {"metrica": chave, "periodo": periodo, "ranking": ranking[:limite]}
