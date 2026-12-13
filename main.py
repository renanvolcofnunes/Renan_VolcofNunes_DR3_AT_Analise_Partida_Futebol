from fastapi import FastAPI
from app.routes import router


# Configuração principal da aplicação.
app = FastAPI(
    title="AT - Análise de Partidas de Futebol",
    description="API para sumarização de partidas e análise de jogadores.",
    version="1.0.0"
)

app.include_router(router)
