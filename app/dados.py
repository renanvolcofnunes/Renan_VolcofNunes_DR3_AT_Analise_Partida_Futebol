from functools import lru_cache
import pandas as pd
from statsbombpy import sb

def _normalizar_dataframe(dados, coluna_id):

    if dados is None:

        return pd.DataFrame()

    if not isinstance(dados, pd.DataFrame):

        dados = pd.DataFrame(dados)

    dados = dados.copy()
    nomes_indices = [nome for nome in dados.index.names if nome]

    if any(nome not in dados.columns for nome in nomes_indices):

        dados = dados.reset_index()

    if coluna_id not in dados.columns and not isinstance(dados.index, pd.RangeIndex):

        dados = dados.reset_index()

        if "index" in dados.columns:

            dados = dados.rename(columns={"index": coluna_id})

    return dados

@lru_cache(maxsize=1)
def _listar_competicoes_cache():

    dados = sb.competitions()
    dados = _normalizar_dataframe(dados, "competition_id")

    if dados.empty:

        raise ValueError("Não foram encontradas competições no StatsBomb Open Data.")

    colunas_obrigatorias = ["competition_id", "season_id"]

    if not all(coluna in dados.columns for coluna in colunas_obrigatorias):

        raise RuntimeError("A consulta de competições não retornou os identificadores esperados.")

    return dados

def listar_competicoes():

    try:

        return _listar_competicoes_cache().copy()

    except ValueError:

        raise

    except Exception as erro:

        raise RuntimeError(f"Não foi possível consultar as competições do StatsBomb: {erro}") from erro

@lru_cache(maxsize=64)
def _listar_partidas_cache(competition_id: int, season_id: int):

    dados = sb.matches(competition_id=competition_id, season_id=season_id)
    dados = _normalizar_dataframe(dados, "match_id")

    if dados.empty:

        raise ValueError("Não foram encontradas partidas para a competição e temporada selecionadas.")

    if "match_id" not in dados.columns:

        raise RuntimeError("A consulta de partidas não retornou o identificador da partida.")

    return dados

def listar_partidas(competition_id: int, season_id: int):

    try:

        competition_id = int(competition_id)
        season_id = int(season_id)

        if competition_id <= 0 or season_id <= 0:

            raise ValueError("Selecione uma competição e uma temporada válidas.")

        return _listar_partidas_cache(competition_id, season_id).copy()

    except ValueError:

        raise

    except Exception as erro:

        raise RuntimeError(f"Não foi possível consultar as partidas do StatsBomb: {erro}") from erro

@lru_cache(maxsize=128)
def _localizar_partida_cache(id_partida: int, competencia_preferida: int, temporada_preferida: int):

    competicoes = listar_competicoes().copy()
    competicoes["competition_id"] = pd.to_numeric(competicoes["competition_id"], errors="coerce")
    competicoes["season_id"] = pd.to_numeric(competicoes["season_id"], errors="coerce")
    pares = competicoes[["competition_id", "season_id"]].dropna().drop_duplicates()
    pares = [(int(linha.competition_id), int(linha.season_id)) for linha in pares.itertuples()]
    preferida = (competencia_preferida, temporada_preferida)

    if preferida in pares:

        pares.remove(preferida)
        pares.insert(0, preferida)

    falhas = 0

    for competition_id, season_id in pares:

        try:

            partidas = listar_partidas(competition_id, season_id)

        except ValueError:

            continue

        except Exception:

            falhas += 1
            continue

        if partidas.empty or "match_id" not in partidas.columns:

            continue

        ids = pd.to_numeric(partidas["match_id"], errors="coerce")
        encontrada = partidas.loc[ids == id_partida]

        if not encontrada.empty:

            resultado = encontrada.iloc[0].to_dict()
            resultado["competition_id"] = competition_id
            resultado["season_id"] = season_id
            resultado["match_id"] = id_partida

            return resultado

    if falhas:

        raise RuntimeError(f"Não foi possível confirmar o ID {id_partida} em todo o catálogo. Falha ao consultar {falhas} combinações de campeonato e temporada.")

    raise ValueError(f"O ID {id_partida} não foi encontrado no catálogo de partidas do StatsBomb.")

def localizar_partida(id_partida: int, competition_id_preferido: int = 0, season_id_preferida: int = 0):

    try:

        id_partida = int(id_partida)
        competition_id_preferido = int(competition_id_preferido or 0)
        season_id_preferida = int(season_id_preferida or 0)

        if id_partida <= 0:

            raise ValueError("Informe um ID de partida válido.")

        resultado = _localizar_partida_cache(id_partida, competition_id_preferido, season_id_preferida)

        return dict(resultado)

    except ValueError:

        raise

    except Exception as erro:

        raise RuntimeError(f"Não foi possível localizar a partida no catálogo do StatsBomb: {erro}") from erro

@lru_cache(maxsize=32)
def _consultar_partida_cache(id_partida: int):

    dados = sb.events(match_id=id_partida)

    if dados is None or dados.empty:

        raise ValueError("Não foram encontrados dados para a partida informada.")

    return dados

def consultar_partida(id_partida: int):

    if not isinstance(id_partida, int) or id_partida <= 0:

        raise ValueError("Informe um ID de partida válido.")

    try:

        dados = _consultar_partida_cache(id_partida)

        return dados.copy()

    except ValueError:

        raise

    except Exception as erro:

        raise RuntimeError(f"Não foi possível consultar os dados do StatsBomb: {erro}") from erro

def limpar_cache_partidas():

    _listar_competicoes_cache.cache_clear()
    _listar_partidas_cache.cache_clear()
    _localizar_partida_cache.cache_clear()
    _consultar_partida_cache.cache_clear()
