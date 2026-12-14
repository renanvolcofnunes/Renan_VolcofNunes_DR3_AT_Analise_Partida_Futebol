from typing import Literal
from pydantic import BaseModel, Field

class MatchRequest(BaseModel):

    id_partida: int = Field(gt=0, examples=[3869253], description="Identificador da partida no StatsBomb.")

class MatchResponse(BaseModel):

    id_partida: int
    resumo: str

class PlayerRequest(BaseModel):

    id_partida: int = Field(gt=0, examples=[3869253])
    nome_jogador: str = Field(min_length=1, examples=["Neymar"], description="Nome completo ou apelido do jogador.")

class PlayerResponse(BaseModel):

    nome: str
    apelido: str
    equipe: str
    passes: int = Field(ge=0)
    finalizacoes: int = Field(ge=0)
    tentativas_desarme: int = Field(ge=0)
    desarmes: int = Field(ge=0)
    minutos_jogados: float = Field(ge=0)

class NarrativeRequest(BaseModel):

    id_partida: int = Field(gt=0, examples=[3869253])
    estilo: Literal["formal", "humorístico", "técnico"] = Field(examples=["formal"])

class NarrativeResponse(BaseModel):

    id_partida: int
    estilo: str
    narrativa: str

class MatchEventsRequest(BaseModel):

    id_partida: int = Field(gt=0, examples=[3869253])
    tipo_evento: str = Field(default="", examples=["gols"])
    periodo: int = Field(default=0, ge=0, le=2)
    equipe: str = Field(default="", examples=["Coreia do Sul"])
    jogador: str = Field(default="", examples=["Seung-Ho Paik"])

class EventItem(BaseModel):

    minuto: int
    segundo: int
    periodo: int
    equipe: str
    jogador: str
    evento: str
    resultado: str = ""

class MatchEventsResponse(BaseModel):

    id_partida: int
    total: int
    eventos: list[EventItem]

class PlayerComparisonRequest(BaseModel):

    id_partida: int = Field(gt=0, examples=[3869253])
    nome_jogador_1: str = Field(min_length=1, examples=["Neymar"])
    nome_jogador_2: str = Field(min_length=1, examples=["Danilo"])
    periodo: int = Field(default=0, ge=0, le=2)

class MetricComparison(BaseModel):

    metrica: str
    valor_1: float
    valor_2: float
    melhor: str

class PlayerComparisonResponse(BaseModel):

    jogador_1: str
    jogador_2: str
    equipe_1: str
    equipe_2: str
    periodo: int
    metricas: list[MetricComparison]
    resumo: str

class PlayerOption(BaseModel):

    nome: str
    apelido: str
    equipe: str
    exibicao: str

class MatchPlayersResponse(BaseModel):

    id_partida: int
    jogadores: list[PlayerOption]

class PlayerRankingRequest(BaseModel):

    id_partida: int = Field(gt=0, examples=[3869253])
    metrica: Literal["passes", "finalizacoes", "tentativas_desarme", "desarmes"] = "passes"
    periodo: int = Field(default=0, ge=0, le=2)
    limite: int = Field(default=5, ge=1, le=20)

class PlayerRankingItem(BaseModel):

    nome: str
    equipe: str
    valor: int

class PlayerRankingResponse(BaseModel):

    id_partida: int
    metrica: str
    periodo: int
    ranking: list[PlayerRankingItem]
