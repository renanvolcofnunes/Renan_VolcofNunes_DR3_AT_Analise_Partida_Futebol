# Arquitetura da aplicação

## Visão geral

```mermaid
flowchart TD
    A[StatsBomb Open Data] --> B[app/dados.py]
    B --> C[app/eventos.py]
    B --> D[app/jogadores.py]
    C --> E[Sumarização e narração]
    D --> F[Perfil e comparação]
    E --> G[Groq LLM]
    G --> E
    E --> H[FastAPI]
    F --> H
    C --> H
    C --> I[LangChain ReAct]
    F --> I
    G --> I
    H --> J[Swagger UI]
    C --> K[Streamlit]
    D --> K
    E --> K
    I --> K
```

## Componentes

- `dados.py`: consulta e mantém cache dos dados brutos da partida.
- `eventos.py`: normaliza filtros, localiza eventos e prepara os registros.
- `jogadores.py`: lista escalações, calcula estatísticas, gera perfis e compara jogadores.
- `sumarizacao.py`: gera sumarizações e narrações com instruções específicas.
- `llm.py`: configura o modelo Groq e centraliza a leitura da chave.
- `ferramentas.py`: disponibiliza as ferramentas de consulta, comparação e ranking ao agente.
- `agente.py`: cria o agente ReAct de forma preguiçosa e mantém memória por conversa.
- `routes.py`: disponibiliza os serviços por endpoints FastAPI.
- `streamlit_app.py`: apresenta a interface interativa e consome os módulos de serviço.

## Fluxos independentes

A API FastAPI e a interface Streamlit utilizam os mesmos serviços de domínio, mas podem ser executadas separadamente. O Streamlit não precisa que o servidor FastAPI esteja ativo para consultar os dados e utilizar as funcionalidades da aplicação.
