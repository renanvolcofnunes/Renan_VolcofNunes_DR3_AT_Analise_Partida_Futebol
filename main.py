from fastapi import FastAPI
from app.routes import router

app = FastAPI(title="AT - Análise de Partidas de Futebol", description="API para consulta de eventos, perfis de jogadores, comparações, sumarização e narração personalizada de partidas utilizando dados do StatsBomb.", version="2.0.0", openapi_tags=[{"name": "Partidas", "description": "Consulta de eventos, resumo e narração."}, {"name": "Jogadores", "description": "Perfis e comparação de jogadores."}])
app.include_router(router)
