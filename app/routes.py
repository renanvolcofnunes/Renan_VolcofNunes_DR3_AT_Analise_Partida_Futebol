from fastapi import APIRouter, HTTPException
from app.models import MatchRequest, MatchResponse
from app.models import PlayerRequest, PlayerResponse
from app.sumarizacao import sumarizar_partida
from app.jogadores import perfil_jogador


router = APIRouter()


# Rota principal da API.
@router.get("/")
def inicio():

    return {"message": "API de análise de partidas de futebol"}


# Verifica o funcionamento do servidor.
@router.get("/status")
def status():

    return {"status": "Servidor funcionando"}


# Retorna a sumarização da partida.
@router.post("/match_summary", response_model=MatchResponse)
def match_summary(request: MatchRequest):

    try:

        resumo = sumarizar_partida(request.id_partida)

        return MatchResponse(
            id_partida=request.id_partida,
            resumo=resumo
        )

    except RuntimeError:

        raise HTTPException(
            status_code=503,
            detail="Modelo de linguagem indisponível."
        )

    except Exception:

        raise HTTPException(
            status_code=502,
            detail="Não foi possível gerar a sumarização."
        )


# Retorna o perfil e as estatísticas do jogador.
@router.post("/player_profile", response_model=PlayerResponse)
def player_profile(request: PlayerRequest):

    if not request.nome_jogador.strip():

        raise HTTPException(
            status_code=422,
            detail="Informe o nome do jogador."
        )

    try:

        resultado = perfil_jogador(
            request.id_partida,
            request.nome_jogador
        )

        return resultado

    except ValueError as erro:

        if str(erro) == "Jogador não encontrado na partida.":

            raise HTTPException(
                status_code=404,
                detail="Jogador não encontrado na partida."
            )

        raise HTTPException(
            status_code=502,
            detail="Não foi possível consultar o perfil."
        )

    except Exception:

        raise HTTPException(
            status_code=502,
            detail="Não foi possível consultar o perfil."
        )
