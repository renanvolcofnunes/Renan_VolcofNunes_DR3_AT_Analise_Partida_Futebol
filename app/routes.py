import pandas as pd
from fastapi import APIRouter, HTTPException
from app.dados import consultar_partida
from app.eventos import filtrar_eventos
from app.jogadores import comparar_jogadores_detalhado, listar_jogadores, perfil_jogador, ranking_jogadores_detalhado
from app.models import MatchEventsRequest, MatchEventsResponse, MatchPlayersResponse, MatchRequest, MatchResponse, NarrativeRequest, NarrativeResponse, PlayerComparisonRequest, PlayerComparisonResponse, PlayerRankingRequest, PlayerRankingResponse, PlayerRequest, PlayerResponse
from app.sumarizacao import gerar_narrativa_partida, sumarizar_partida

router = APIRouter()

@router.get("/")
def inicio():

    return {"message": "API de análise de partidas de futebol", "documentacao": "/docs", "status": "/status"}

@router.get("/status")
def status():

    return {"status": "Servidor funcionando", "servico": "Análise de partidas de futebol"}

@router.post("/match_summary", response_model=MatchResponse)
def match_summary(request: MatchRequest):

    try:

        resumo = sumarizar_partida(request.id_partida)

        return MatchResponse(id_partida=request.id_partida, resumo=resumo)

    except ValueError as erro:

        raise HTTPException(status_code=404, detail=str(erro))

    except RuntimeError as erro:

        raise HTTPException(status_code=503, detail=str(erro))

    except Exception:

        raise HTTPException(status_code=502, detail="Não foi possível gerar a sumarização.")

@router.post("/player_profile", response_model=PlayerResponse)
def player_profile(request: PlayerRequest):

    try:

        resultado = perfil_jogador(request.id_partida, request.nome_jogador.strip())

        return resultado

    except ValueError as erro:

        raise HTTPException(status_code=404, detail=str(erro))

    except RuntimeError as erro:

        raise HTTPException(status_code=502, detail=str(erro))

    except Exception:

        raise HTTPException(status_code=502, detail="Não foi possível consultar o perfil do jogador.")

@router.post("/match_narrative", response_model=NarrativeResponse)
def match_narrative(request: NarrativeRequest):

    try:

        narrativa = gerar_narrativa_partida(request.id_partida, request.estilo)

        return NarrativeResponse(id_partida=request.id_partida, estilo=request.estilo, narrativa=narrativa)

    except ValueError as erro:

        raise HTTPException(status_code=422, detail=str(erro))

    except RuntimeError as erro:

        raise HTTPException(status_code=503, detail=str(erro))

    except Exception:

        raise HTTPException(status_code=502, detail="Não foi possível gerar a narração.")

@router.post("/match_events", response_model=MatchEventsResponse)
def match_events(request: MatchEventsRequest):

    try:

        dados = consultar_partida(request.id_partida)
        dados = filtrar_eventos(dados, request.tipo_evento, request.periodo, request.equipe, request.jogador)
        eventos = []

        for _, evento in dados.iterrows():

            resultado = evento.get("shot_outcome", "")

            if pd.isna(resultado):

                resultado = ""

            eventos.append({"minuto": int(evento["minute"]) if pd.notna(evento.get("minute")) else 0, "segundo": int(evento["second"]) if pd.notna(evento.get("second")) else 0, "periodo": int(evento["period"]) if pd.notna(evento.get("period")) else 0, "equipe": str(evento.get("team", "")), "jogador": str(evento.get("player", "")), "evento": str(evento.get("type", "")), "resultado": str(resultado)})

        return MatchEventsResponse(id_partida=request.id_partida, total=len(eventos), eventos=eventos)

    except ValueError as erro:

        raise HTTPException(status_code=422, detail=str(erro))

    except RuntimeError as erro:

        raise HTTPException(status_code=502, detail=str(erro))

    except Exception:

        raise HTTPException(status_code=502, detail="Não foi possível consultar os eventos.")

@router.post("/player_comparison", response_model=PlayerComparisonResponse)
def player_comparison(request: PlayerComparisonRequest):

    try:

        resultado = comparar_jogadores_detalhado(request.id_partida, request.nome_jogador_1, request.nome_jogador_2, request.periodo)

        return resultado

    except ValueError as erro:

        raise HTTPException(status_code=404, detail=str(erro))

    except RuntimeError as erro:

        raise HTTPException(status_code=502, detail=str(erro))

    except Exception:

        raise HTTPException(status_code=502, detail="Não foi possível comparar os jogadores.")

@router.get("/match_players", response_model=MatchPlayersResponse)
def match_players(id_partida: int):

    if id_partida <= 0:

        raise HTTPException(status_code=422, detail="Informe um ID de partida válido.")

    try:

        jogadores = listar_jogadores(id_partida)

        return MatchPlayersResponse(id_partida=id_partida, jogadores=jogadores)

    except ValueError as erro:

        raise HTTPException(status_code=404, detail=str(erro))

    except RuntimeError as erro:

        raise HTTPException(status_code=502, detail=str(erro))

    except Exception:

        raise HTTPException(status_code=502, detail="Não foi possível consultar os jogadores.")

@router.post("/player_ranking", response_model=PlayerRankingResponse)
def player_ranking(request: PlayerRankingRequest):

    try:

        resultado = ranking_jogadores_detalhado(request.id_partida, request.metrica, request.periodo, request.limite)

        return PlayerRankingResponse(id_partida=request.id_partida, metrica=resultado["metrica"], periodo=resultado["periodo"], ranking=resultado["ranking"])

    except ValueError as erro:

        raise HTTPException(status_code=422, detail=str(erro))

    except RuntimeError as erro:

        raise HTTPException(status_code=502, detail=str(erro))

    except Exception:

        raise HTTPException(status_code=502, detail="Não foi possível gerar o ranking de jogadores.")
