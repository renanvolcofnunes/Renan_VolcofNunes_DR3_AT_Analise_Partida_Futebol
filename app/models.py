from pydantic import BaseModel, Field


# Modelo de entrada para a sumarização.
class MatchRequest(BaseModel):

    id_partida: int = Field(gt=0, examples=[3869253])


# Modelo de resposta da sumarização.
class MatchResponse(BaseModel):

    id_partida: int
    resumo: str


# Modelo de entrada para consultar um jogador.
class PlayerRequest(BaseModel):

    id_partida: int = Field(gt=0, examples=[3869253])
    nome_jogador: str = Field(min_length=1, examples=["Neymar"])


# Modelo de resposta com as estatísticas do jogador.
class PlayerResponse(BaseModel):

    nome: str
    equipe: str
    passes: int = Field(ge=0)
    finalizacoes: int = Field(ge=0)
    tentativas_desarme: int = Field(ge=0)
    desarmes: int = Field(ge=0)
    minutos_jogados: float = Field(ge=0)
