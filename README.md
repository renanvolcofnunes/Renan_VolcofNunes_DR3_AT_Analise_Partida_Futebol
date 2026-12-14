# AT — Análise de Partidas de Futebol

**Autor:** Renan Volcof Nunes  
**Curso:** Desenvolvimento de Data-Driven Apps com Python — Instituto Infnet

## 1. Objetivo

Aplicação data-driven para explorar uma partida de futebol utilizando dados abertos do StatsBomb. O projeto possui duas versões independentes:

- **FastAPI + LLM:** API para consultar perfis de jogadores, eventos, comparações, sumarizações e narrações personalizadas.
- **Streamlit + LangChain:** interface interativa com filtros, gráficos, comparação de jogadores e agente ReAct com ferramentas.

A partida utilizada como referência nos testes é Brasil x Coreia do Sul, Copa do Mundo de 2022, ID StatsBomb `3869253`.

## 2. Funcionalidades

### Dados e análise

- Seleção da partida por campeonato, temporada e jogo, ou por ID manual.
- Consulta dos eventos de uma partida pelo ID.
- Identificação de gols, assistências e cartões.
- Filtro de eventos por tipo, período, equipe e jogador.
- Perfil individual com passes, finalizações, tentativas de desarme, desarmes e minutos jogados.
- Comparação entre dois jogadores na partida completa ou em um dos tempos.
- Ranking dos jogadores por passes, finalizações e desarmes.

### Inteligência artificial

- Sumarização dos principais eventos com LLM.
- Narração personalizada nos estilos formal, humorístico e técnico.
- Agente ReAct com LangChain.
- Ferramentas para consultar eventos, comparar jogadores e gerar rankings.
- Memória de conversa por sessão.

### Interface

- Navegação por seções na barra lateral: Visão geral, Eventos, Jogadores, Comparação, Narração e Assistente IA.
- Abertura automática na partida Brasil x Coreia do Sul (ID `3869253`).
- Sincronização dos filtros de campeonato, temporada e partida com o ID carregado.
- Indicadores gerais da partida.
- Placar por equipe.
- Tabelas de eventos com filtros.
- Gráficos de estatísticas individuais.
- Comparação visual entre jogadores.
- Exportação dos eventos filtrados em CSV.
- Área de narração e assistente de análise.

## 3. Estrutura do projeto

```text
Renan_VolcofNunes_DR3_AT/
│
├── app/
│   ├── agente.py
│   ├── dados.py
│   ├── eventos.py
│   ├── ferramentas.py
│   ├── jogadores.py
│   ├── llm.py
│   ├── models.py
│   ├── routes.py
│   └── sumarizacao.py
│
├── docs/
│   └── ARQUITETURA.md
│
├── tests/
│   ├── test_eventos.py
│   └── test_ranking.py
│
├── .streamlit/
│   └── config.toml
│
├── .env.example
├── .gitignore
├── main.py
├── README.md
├── pytest.ini
├── requirements.txt
└── streamlit_app.py
```

## 4. Requisitos

- Python 3.14.0 (versão utilizada nos testes).
- Acesso à internet para consultar o StatsBomb Open Data.
- Chave da API Groq para as funcionalidades de LLM e agente.
- Git para versionamento.

## 5. Instalação no Windows PowerShell

Na pasta do projeto, execute:

```powershell
py -m venv venv
```

Ative o ambiente virtual:

```powershell
(Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned) ; (& .\venv\Scripts\Activate.ps1)
```

Instale as dependências:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Configure a chave Groq na sessão atual do PowerShell:

```powershell
$env:GROQ_API_KEY = "SUA_CHAVE_GROQ"
```

Opcionalmente, crie um arquivo `.env` na raiz utilizando `.env.example` como referência. Não publique esse arquivo no GitHub.

## 6. Executar o Streamlit

Com o ambiente virtual ativado:

```powershell
streamlit run streamlit_app.py --server.port 8501
```

Acesse:

```text
http://localhost:8501
```

A aplicação abre com a partida Brasil x Coreia do Sul (ID `3869253`) já carregada.

Para trocar de partida, utilize a barra lateral:

1. Selecione o **Campeonato**, a **Temporada** e a **Partida**.
2. Clique em **📥 Carregar partida selecionada**.

Também é possível abrir **🔎 Abrir por ID manual**, informar o ID e clicar em **Carregar por ID**. Nesse caso, a aplicação localiza a partida no catálogo do StatsBomb e atualiza os filtros de campeonato, temporada e partida.

Utilize o menu **🧭 Navegação** da barra lateral para alternar entre as seções do painel.

## 7. Executar a API FastAPI

Abra outro terminal PowerShell, ative o mesmo ambiente virtual e configure a chave Groq nesse terminal também.

Execute:

```powershell
uvicorn main:app --reload --port 8000
```

Acesse a documentação interativa:

```text
http://127.0.0.1:8000/docs
```

A API e o Streamlit podem ser executados separadamente. A interface Streamlit utiliza os mesmos módulos de serviço do projeto, sem depender de uma chamada HTTP para a API.

## 8. Endpoints da API

| Método | Endpoint | Função |
|---|---|---|
| GET | `/` | Informações da API |
| GET | `/status` | Verificação do servidor |
| GET | `/match_players` | Lista os jogadores da partida |
| POST | `/match_summary` | Gera a sumarização |
| POST | `/player_profile` | Retorna o perfil de um jogador |
| POST | `/match_narrative` | Gera narração personalizada |
| POST | `/match_events` | Consulta eventos com filtros |
| POST | `/player_comparison` | Compara dois jogadores |
| POST | `/player_ranking` | Gera ranking por métrica |

### Exemplo — perfil de jogador

```json
{
  "id_partida": 3869253,
  "nome_jogador": "Neymar"
}
```

### Exemplo — narração personalizada

```json
{
  "id_partida": 3869253,
  "estilo": "formal"
}
```

### Exemplo de saída — perfil de jogador

```json
{
  "nome": "Neymar da Silva Santos Junior",
  "apelido": "Neymar",
  "equipe": "Brazil",
  "passes": 46,
  "finalizacoes": 3,
  "tentativas_desarme": 0,
  "desarmes": 0,
  "minutos_jogados": 80.28
}
```

Os valores acima são uma amostra observada na partida de referência. A API retorna os valores calculados a partir dos dados disponíveis para o ID consultado.

Valores aceitos para `estilo`:

- `formal`
- `humorístico`
- `técnico`

### Exemplo — consulta de eventos

```json
{
  "id_partida": 3869253,
  "tipo_evento": "gols",
  "periodo": 0,
  "equipe": "Coreia do Sul",
  "jogador": ""
}
```

O período pode ser `0` para a partida completa, `1` para o primeiro tempo e `2` para o segundo tempo.

### Exemplo — comparação

```json
{
  "id_partida": 3869253,
  "nome_jogador_1": "Neymar",
  "nome_jogador_2": "Danilo",
  "periodo": 0
}
```

### Exemplo — ranking de jogadores

```json
{
  "id_partida": 3869253,
  "metrica": "passes",
  "periodo": 0,
  "limite": 5
}
```

## 9. Testes

Execute os testes automatizados:

```powershell
python -m pytest -q
```

Confira a sintaxe dos módulos:

```powershell
python -m compileall app main.py streamlit_app.py
```


## 10. Fonte dos dados e limitações

Os eventos e escalações são consultados por meio do StatsBombPy, utilizando o conjunto de dados aberto do StatsBomb. O aviso `NoAuthWarning: credentials were not supplied. open data access only` é esperado quando a consulta utiliza somente dados abertos.

As funcionalidades de sumarização, narração e agente dependem da disponibilidade da API Groq e de uma chave válida. As consultas estatísticas e a interface de dados não dependem da chave Groq.

Os resultados estatísticos são contagens dos eventos disponíveis no conjunto de dados. A aplicação não deve ser interpretada como fonte de métricas que não estejam registradas pelo StatsBomb.

## 11. Segurança

- A chave Groq deve permanecer em variável de ambiente ou em arquivo local `.env`.
- O arquivo `.env` não deve ser publicado.
- Não inclua chaves ou credenciais nos commits.
- O arquivo `.gitignore` exclui os arquivos de ambiente e o ambiente virtual.

## 12. Autor

Renan Volcof Nunes  
Instituto Infnet

