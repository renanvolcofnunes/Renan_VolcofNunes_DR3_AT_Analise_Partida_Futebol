import uuid
import pandas as pd
import streamlit as st
from app.dados import consultar_partida, listar_competicoes, listar_partidas, localizar_partida
from app.eventos import eventos_para_tabela, eventos_principais, filtrar_eventos
from app.jogadores import comparar_jogadores_detalhado, listar_jogadores, perfil_jogador, ranking_jogadores_detalhado
from app.sumarizacao import gerar_narrativa_partida, sumarizar_partida

st.set_page_config(page_title="Football Analytics | Análise de Partidas", page_icon="⚽", layout="wide", initial_sidebar_state="expanded")
st.markdown("""
    <style>
    .stApp {
        background: linear-gradient(135deg, #08111f 0%, #0d1728 55%, #101b2d 100%);
    }
    [data-testid="stSidebar"] {
        background: #0a1321;
        border-right: 1px solid rgba(148, 163, 184, 0.18);
    }
    .hero {
        padding: 1.5rem 1.7rem;
        border: 1px solid rgba(148, 163, 184, 0.22);
        border-radius: 18px;
        background: linear-gradient(120deg, rgba(16, 42, 67, 0.95), rgba(14, 31, 51, 0.92));
        margin-bottom: 1.2rem;
    }
    .hero-kicker {
        color: #38bdf8;
        font-size: 0.78rem;
        font-weight: 700;
        letter-spacing: 0.14em;
        text-transform: uppercase;
    }
    .hero-title {
        color: #f8fafc;
        font-size: 2rem;
        font-weight: 800;
        margin: 0.35rem 0 0.3rem 0;
    }
    .hero-subtitle {
        color: #cbd5e1;
        font-size: 0.96rem;
        margin: 0;
    }
    .section-note {
        color: #94a3b8;
        font-size: 0.88rem;
    }
    div[data-testid="stMetric"] {
        background: rgba(15, 32, 52, 0.78);
        border: 1px solid rgba(148, 163, 184, 0.18);
        padding: 0.9rem 1rem;
        border-radius: 14px;
    }
    div[data-testid="stMetricLabel"] {
        color: #cbd5e1;
    }
    div[data-testid="stMetricValue"] {
        color: #f8fafc;
    }
    [data-testid="stSidebar"] [data-testid="stRadio"] > label {
        color: #cbd5e1;
        font-weight: 700;
    }
    [data-testid="stSidebar"] [role="radiogroup"] {
        gap: 0.35rem;
    }
    [data-testid="stSidebar"] [role="radiogroup"] label {
        background: rgba(15, 32, 52, 0.72);
        border: 1px solid rgba(148, 163, 184, 0.15);
        border-radius: 10px;
        padding: 0.55rem 0.7rem;
    }
    .stButton button {
        border-radius: 10px;
        font-weight: 650;
    }
    </style>
    """, unsafe_allow_html=True)

@st.cache_data(show_spinner=False, ttl=3600)
def carregar_dados(id_partida: int):

    return consultar_partida(id_partida)

@st.cache_data(show_spinner=False, ttl=3600)
def carregar_competicoes():

    return listar_competicoes()

@st.cache_data(show_spinner=False, ttl=3600)
def carregar_partidas(competition_id: int, season_id: int):

    return listar_partidas(competition_id, season_id)

@st.cache_data(show_spinner=False, ttl=3600)
def carregar_jogadores(id_partida: int):

    return listar_jogadores(id_partida)

@st.cache_data(show_spinner=False, ttl=3600)
def carregar_eventos_principais(id_partida: int):

    return pd.DataFrame(eventos_principais(id_partida))

@st.cache_data(show_spinner=False, ttl=3600)
def carregar_perfil(id_partida: int, nome_jogador: str):

    return perfil_jogador(id_partida, nome_jogador)

@st.cache_data(show_spinner=False, ttl=3600)
def carregar_ranking(id_partida: int, metrica: str, periodo: int):

    return ranking_jogadores_detalhado(id_partida, metrica, periodo, 10)

@st.cache_data(show_spinner=False, ttl=3600)
def carregar_comparacao(id_partida: int, jogador_1: str, jogador_2: str, periodo: int):

    return comparar_jogadores_detalhado(id_partida, jogador_1, jogador_2, periodo)

def atualizar_partida(id_partida):

    id_partida = int(id_partida)

    if st.session_state.get("id_partida") != id_partida:

        st.session_state.id_partida = id_partida
        st.session_state.historico_chat = []
        st.session_state.thread_id = str(uuid.uuid4())
        st.session_state.resumo_atual = None
        st.session_state.narrativa_atual = None

        for chave in ["jogador_perfil", "comparacao_jogador_1", "comparacao_jogador_2", "periodo_comparacao", "periodo_ranking"]:

            if chave in st.session_state:

                del st.session_state[chave]

def sincronizar_filtros_partida(id_partida):

    competition_id_atual = st.session_state.get("filtro_competicao", 0)
    season_id_atual = st.session_state.get(f"filtro_temporada_{competition_id_atual}", 0)
    partida = localizar_partida(int(id_partida), int(competition_id_atual or 0), int(season_id_atual or 0))
    competition_id = int(partida["competition_id"])
    season_id = int(partida["season_id"])
    match_id = int(partida["match_id"])
    st.session_state["filtro_competicao"] = competition_id
    st.session_state[f"filtro_temporada_{competition_id}"] = season_id
    st.session_state[f"filtro_partida_{competition_id}_{season_id}"] = match_id
    st.session_state["id_manual"] = match_id
    st.session_state["filtros_sincronizados_id"] = match_id
    atualizar_partida(match_id)

    return partida

def formatar_competicao(competition_id, competicoes):

    linha = competicoes[competicoes["competition_id"].astype(int) == int(competition_id)].iloc[0]
    nome = str(linha.get("competition_name", "Competição"))
    pais = linha.get("country_name", "")

    if pd.notna(pais) and str(pais).strip():

        return f"{pais} · {nome}"

    return nome

def formatar_temporada(season_id, competicoes, competition_id):

    linha = competicoes[(competicoes["competition_id"].astype(int) == int(competition_id)) & (competicoes["season_id"].astype(int) == int(season_id))].iloc[0]

    return str(linha.get("season_name", season_id))

def formatar_partida(match_id, partidas):

    linha = partidas[partidas["match_id"].astype(int) == int(match_id)].iloc[0]
    data = linha.get("match_date", "Data não informada")
    mandante = linha.get("home_team", "Mandante")
    visitante = linha.get("away_team", "Visitante")
    gols_mandante = linha.get("home_score")
    gols_visitante = linha.get("away_score")

    if pd.notna(gols_mandante) and pd.notna(gols_visitante):

        placar = f"{int(gols_mandante)} × {int(gols_visitante)}"

    else:

        placar = "vs"

    return f"{data} · {mandante} {placar} {visitante} · ID {int(match_id)}"

def obter_placar(dados):

    gols = dados[(dados["type"] == "Shot") & (dados["shot_outcome"].fillna("").str.casefold() == "goal")]
    equipes = dados["team"].dropna().unique().tolist()

    return gols.groupby("team").size().reindex(equipes, fill_value=0).sort_values(ascending=False)

def exibir_placar(placar):

    if placar.empty:

        st.info("Não há gols registrados nos dados consultados.")

        return

    colunas = st.columns(max(len(placar), 1))

    for indice, (equipe, quantidade) in enumerate(placar.items()):

        colunas[indice].metric(str(equipe), int(quantidade))

def exibir_perfil(perfil):

    st.markdown(f"### {perfil['nome']}")
    st.caption(f"{perfil['equipe']}")
    coluna1, coluna2, coluna3, coluna4 = st.columns(4)
    coluna1.metric("Passes", perfil["passes"])
    coluna2.metric("Finalizações", perfil["finalizacoes"])
    coluna3.metric("Desarmes", perfil["desarmes"])
    coluna4.metric("Minutos em campo", perfil["minutos_jogados"])
    estatisticas = pd.DataFrame({"Estatística": ["Passes", "Finalizações", "Tentativas de desarme", "Desarmes"], "Quantidade": [perfil["passes"], perfil["finalizacoes"], perfil["tentativas_desarme"], perfil["desarmes"]]}).set_index("Estatística")
    st.bar_chart(estatisticas, horizontal=True, use_container_width=True)

if "id_partida" not in st.session_state:

    st.session_state["id_partida"] = 3869253

with st.sidebar:

    st.markdown("## ⚽ Football Analytics")
    st.caption("Plataforma de análise de partidas")
    st.divider()
    st.markdown("### 🎛️ Selecionar partida")
    competicoes = pd.DataFrame()

    try:

        with st.spinner("Carregando competições..."):

            competicoes = carregar_competicoes()

    except Exception as erro:

        st.warning("Não foi possível carregar a lista de competições. Você ainda pode abrir uma partida pelo ID manual.")

    if not competicoes.empty and "competition_id" in competicoes.columns and "season_id" in competicoes.columns:

        competicoes = competicoes.copy()
        competicoes["competition_id"] = competicoes["competition_id"].astype(int)
        competicoes["season_id"] = competicoes["season_id"].astype(int)
        id_pendente = st.session_state.get("id_partida_pendente")

        if id_pendente is None:

            id_atual = st.session_state.get("id_partida")

            if id_atual is not None and st.session_state.get("filtros_sincronizados_id") != int(id_atual):

                id_pendente = int(id_atual)

        if id_pendente is not None:

            try:

                with st.spinner("Sincronizando campeonato, temporada e partida..."):

                    sincronizar_filtros_partida(id_pendente)

                st.session_state["mensagem_partida"] = f"Filtros atualizados para a partida {int(id_pendente)}."

            except Exception as erro:

                st.session_state["erro_partida"] = str(erro)

                if st.session_state.get("id_partida") is not None:

                    st.session_state["id_manual"] = int(st.session_state["id_partida"])

            finally:

                st.session_state.pop("id_partida_pendente", None)

        mensagem_partida = st.session_state.pop("mensagem_partida", None)
        erro_partida = st.session_state.pop("erro_partida", None)

        if mensagem_partida:

            st.success(mensagem_partida)

        if erro_partida:

            st.warning(erro_partida)

        competicoes_unicas = competicoes.drop_duplicates(subset=["competition_id"]).sort_values("competition_name", na_position="last")
        opcoes_competicao = competicoes_unicas["competition_id"].tolist()

        if "filtro_competicao" not in st.session_state or st.session_state["filtro_competicao"] not in opcoes_competicao:

            st.session_state["filtro_competicao"] = opcoes_competicao[0]

        competition_id = st.selectbox("Campeonato", opcoes_competicao, format_func=lambda valor: formatar_competicao(valor, competicoes), key="filtro_competicao")
        temporadas = competicoes[competicoes["competition_id"] == int(competition_id)].drop_duplicates(subset=["season_id"])
        opcoes_temporada = temporadas["season_id"].tolist()
        chave_temporada = f"filtro_temporada_{competition_id}"

        if chave_temporada not in st.session_state or st.session_state[chave_temporada] not in opcoes_temporada:

            st.session_state[chave_temporada] = opcoes_temporada[0]

        season_id = st.selectbox("Temporada", opcoes_temporada, format_func=lambda valor: formatar_temporada(valor, competicoes, competition_id), key=f"filtro_temporada_{competition_id}")
        partidas = pd.DataFrame()

        try:

            with st.spinner("Carregando partidas da temporada..."):

                partidas = carregar_partidas(int(competition_id), int(season_id))

        except Exception as erro:

            st.info(str(erro))

        if not partidas.empty and "match_id" in partidas.columns:

            partidas = partidas.copy()
            partidas["match_id"] = partidas["match_id"].astype(int)

            if "match_date" in partidas.columns:

                partidas = partidas.sort_values("match_date", ascending=False, na_position="last")

            opcoes_partida = partidas["match_id"].drop_duplicates().tolist()
            chave_partida = f"filtro_partida_{competition_id}_{season_id}"

            if chave_partida not in st.session_state or st.session_state[chave_partida] not in opcoes_partida:

                st.session_state[chave_partida] = opcoes_partida[0]

            partida_id = st.selectbox("Partida", opcoes_partida, format_func=lambda valor: formatar_partida(valor, partidas), key=f"filtro_partida_{competition_id}_{season_id}")

            if "id_partida" not in st.session_state:

                id_manual_padrao = int(partida_id)

            else:

                id_manual_padrao = int(st.session_state["id_partida"])

            if st.button("📥 Carregar partida selecionada", use_container_width=True):

                st.session_state["id_partida_pendente"] = int(partida_id)
                st.rerun()

        else:

            st.info("Não há partidas disponíveis para essa seleção.")

    else:

        st.info("A seleção por campeonato não está disponível no momento.")

    if "id_manual" not in st.session_state:

        st.session_state["id_manual"] = int(locals().get("id_manual_padrao", st.session_state.get("id_partida", 3869253)))

    with st.expander("🔎 Abrir por ID manual"):

        id_manual = st.number_input("ID da partida", min_value=1, step=1, key="id_manual")

        if st.button("Carregar por ID", use_container_width=True):

            st.session_state["id_partida_pendente"] = int(id_manual)
            st.rerun()

    st.divider()
    st.markdown("### 🧭 Navegação")
    pagina = st.radio("Seções do painel", ["🏠 Visão geral", "📅 Eventos", "👤 Jogadores", "⚖️ Comparação", "🎙️ Narração", "🤖 Assistente IA"], key="pagina", label_visibility="collapsed")
    st.divider()
    st.markdown("### 📡 Fonte de dados")
    st.caption("StatsBomb Open Data")
    st.caption("Os recursos de IA utilizam Groq e exigem GROQ_API_KEY.")

st.markdown("""
    <div class="hero">
        <div class="hero-kicker">Football intelligence platform</div>
        <div class="hero-title">Análise de partidas de futebol</div>
        <p class="hero-subtitle">
            Explore eventos, indicadores, desempenho individual e narrativas
            geradas a partir dos dados da partida.
        </p>
    </div>
    """, unsafe_allow_html=True)

if "id_partida" not in st.session_state:

    st.info("Selecione um campeonato, uma temporada e uma partida na barra lateral ou informe um ID manual para iniciar a análise.")

else:

    id_selecionada = st.session_state.id_partida

    try:

        with st.spinner("Consultando os dados da partida no StatsBomb..."):

            dados = carregar_dados(id_selecionada)
            jogadores = carregar_jogadores(id_selecionada)

        gols = dados[(dados["type"] == "Shot") & (dados["shot_outcome"].fillna("").str.casefold() == "goal")]
        passes = dados[dados["type"] == "Pass"]
        finalizacoes = dados[dados["type"] == "Shot"]
        assistencias_coluna = dados.get("pass_goal_assist", pd.Series(False, index=dados.index))
        assistencias = dados[(dados["type"] == "Pass") & assistencias_coluna.fillna(False).astype(str).str.casefold().isin(["true", "1", "yes"])]
        cartoes = pd.Series(False, index=dados.index)

        for coluna in ["foul_committed_card", "bad_behaviour_card"]:

            if coluna in dados.columns:

                cartoes = cartoes | dados[coluna].notna()

        st.markdown(f"#### Partida selecionada: `{id_selecionada}`")
        coluna1, coluna2, coluna3, coluna4, coluna5 = st.columns(5)
        coluna1.metric("⚽ Gols", len(gols))
        coluna2.metric("🎯 Passes", len(passes))
        coluna3.metric("🥅 Finalizações", len(finalizacoes))
        coluna4.metric("🅰️ Assistências", len(assistencias))
        coluna5.metric("🟨 Cartões", int(cartoes.sum()))

        if pagina == "🏠 Visão geral":

            st.markdown("### 🏟️ Placar por equipe")
            exibir_placar(obter_placar(dados))
            st.divider()
            coluna1, coluna2 = st.columns([1.1, 1])

            with coluna1:

                st.markdown("### ⭐ Principais acontecimentos")
                eventos = carregar_eventos_principais(id_selecionada)

                if not eventos.empty:

                    eventos = eventos.rename(columns={"minuto": "Minuto", "segundo": "Segundo", "periodo": "Tempo", "equipe": "Equipe", "jogador": "Jogador", "evento": "Evento"})
                    eventos = eventos[["Minuto", "Segundo", "Tempo", "Equipe", "Jogador", "Evento"]]

                if not eventos.empty:

                    st.dataframe(eventos, use_container_width=True, hide_index=True)

                else:

                    st.info("Nenhum gol ou assistência foi localizado.")

            with coluna2:

                st.markdown("### 📊 Gols por equipe")

                if not gols.empty:

                    gols_por_equipe = obter_placar(dados).rename("Gols")
                    st.bar_chart(gols_por_equipe, horizontal=True, use_container_width=True)

                else:

                    st.info("Não há gols registrados.")

            st.caption("Os indicadores e acontecimentos são calculados a partir dos eventos retornados pelo StatsBomb.")

        elif pagina == "📅 Eventos":

            st.markdown("### 📅 Explorador de eventos")
            coluna1, coluna2, coluna3 = st.columns(3)

            with coluna1:

                tipo_evento = st.selectbox("Tipo de evento", ["Todos", "Gols", "Assistências", "Cartões", "Finalizações", "Passes", "Desarmes"])

            with coluna2:

                periodo_texto = st.selectbox("Período", ["Partida completa", "Primeiro tempo", "Segundo tempo"])

            with coluna3:

                equipes = ["Todas"] + sorted(dados["team"].dropna().unique().tolist())
                equipe = st.selectbox("Equipe", equipes)

            jogador_filtro = st.text_input("Filtrar pelo nome do jogador", placeholder="Ex.: Neymar")
            tipos = {"Todos": "", "Gols": "gols", "Assistências": "assistências", "Cartões": "cartões", "Finalizações": "finalizações", "Passes": "passes", "Desarmes": "desarmes"}
            periodos = {"Partida completa": 0, "Primeiro tempo": 1, "Segundo tempo": 2}
            eventos_filtrados = filtrar_eventos(dados, tipos[tipo_evento], periodos[periodo_texto], "" if equipe == "Todas" else equipe, jogador_filtro)
            tabela_eventos = eventos_para_tabela(eventos_filtrados)
            st.caption(f"{len(tabela_eventos)} evento(s) encontrado(s).")
            st.dataframe(tabela_eventos, use_container_width=True, hide_index=True, height=480)

            if not tabela_eventos.empty:

                st.download_button("Baixar eventos filtrados em CSV", data=tabela_eventos.to_csv(index=False).encode("utf-8-sig"), file_name=f"eventos_partida_{id_selecionada}.csv", mime="text/csv")

        elif pagina == "👤 Jogadores":

            st.markdown("### 👤 Perfil individual")
            opcoes_jogadores = [jogador["nome"] for jogador in jogadores]
            jogador_selecionado = st.selectbox("Selecione um jogador", opcoes_jogadores, key="jogador_perfil")

            if jogador_selecionado:

                with st.spinner("Calculando estatísticas do jogador..."):

                    perfil = carregar_perfil(id_selecionada, jogador_selecionado)

                exibir_perfil(perfil)

            st.divider()
            st.markdown("### 🏆 Ranking da partida")
            coluna1, coluna2 = st.columns(2)

            with coluna1:

                metrica_ranking = st.selectbox("Indicador do ranking", ["passes", "finalizacoes", "tentativas_desarme", "desarmes"], format_func=lambda valor: {"passes": "Passes", "finalizacoes": "Finalizações", "tentativas_desarme": "Tentativas de desarme", "desarmes": "Desarmes"}[valor])

            with coluna2:

                periodo_ranking_texto = st.selectbox("Período do ranking", ["Partida completa", "Primeiro tempo", "Segundo tempo"], key="periodo_ranking")

            periodo_ranking = {"Partida completa": 0, "Primeiro tempo": 1, "Segundo tempo": 2}[periodo_ranking_texto]
            ranking = carregar_ranking(id_selecionada, metrica_ranking, periodo_ranking)
            tabela_ranking = pd.DataFrame([{"Posição": posicao, "Jogador": jogador["nome"], "Equipe": jogador["equipe"], "Resultado": jogador["valor"]} for posicao, jogador in enumerate(ranking["ranking"], start=1)])
            st.dataframe(tabela_ranking, use_container_width=True, hide_index=True)

        elif pagina == "⚖️ Comparação":

            st.markdown("### ⚖️ Comparação entre jogadores")
            nomes_jogadores = [jogador["nome"] for jogador in jogadores]

            if len(nomes_jogadores) < 2:

                st.warning("A partida não possui dois jogadores para comparar.")

            else:

                coluna1, coluna2, coluna3 = st.columns(3)

                with coluna1:

                    jogador_1 = st.selectbox("Primeiro jogador", nomes_jogadores, index=0, key="comparacao_jogador_1")

                with coluna2:

                    opcoes_segundo = [nome for nome in nomes_jogadores if nome != jogador_1]

                    if st.session_state.get("comparacao_jogador_2") not in opcoes_segundo:

                        st.session_state.comparacao_jogador_2 = opcoes_segundo[0]

                    jogador_2 = st.selectbox("Segundo jogador", opcoes_segundo, index=0, key="comparacao_jogador_2")

                with coluna3:

                    periodo_comparacao = st.selectbox("Período da comparação", ["Partida completa", "Primeiro tempo", "Segundo tempo"], key="periodo_comparacao")

                periodo_valor = {"Partida completa": 0, "Primeiro tempo": 1, "Segundo tempo": 2}[periodo_comparacao]
                comparacao = carregar_comparacao(id_selecionada, jogador_1, jogador_2, periodo_valor)
                tabela_comparacao = pd.DataFrame([{"Métrica": item["metrica"], jogador_1: item["valor_1"], jogador_2: item["valor_2"], "Maior resultado": item["melhor"]} for item in comparacao["metricas"]])
                st.dataframe(tabela_comparacao, use_container_width=True, hide_index=True)
                grafico_comparacao = tabela_comparacao.set_index("Métrica")[[jogador_1, jogador_2]]
                st.markdown("### Comparação visual")
                st.bar_chart(grafico_comparacao, horizontal=True, use_container_width=True)
                st.info(comparacao["resumo"])

        elif pagina == "🎙️ Narração":

            st.markdown("### 🎙️ Narração personalizada")
            st.write("Escolha o estilo de narração para transformar os eventos registrados em um texto descritivo.")
            estilo = st.radio("Estilo", ["formal", "humorístico", "técnico"], horizontal=True, format_func=lambda valor: valor.capitalize())
            coluna1, coluna2 = st.columns(2)

            with coluna1:

                if st.button("Gerar sumarização", use_container_width=True):

                    with st.spinner("Gerando sumarização com LLM..."):

                        try:

                            st.session_state.resumo_atual = sumarizar_partida(id_selecionada)

                        except Exception as erro:

                            st.error(str(erro))

            with coluna2:

                if st.button("Gerar narração", use_container_width=True):

                    with st.spinner("Gerando narração personalizada..."):

                        try:

                            st.session_state.narrativa_atual = gerar_narrativa_partida(id_selecionada, estilo)
                            st.session_state.estilo_narrativa = estilo

                        except Exception as erro:

                            st.error(str(erro))

            if st.session_state.get("resumo_atual"):

                st.markdown("#### Resumo da partida")
                st.write(st.session_state.resumo_atual)

            if st.session_state.get("narrativa_atual"):

                st.markdown("#### Narração " + st.session_state.get("estilo_narrativa", "").capitalize())
                st.write(st.session_state.narrativa_atual)

        elif pagina == "🤖 Assistente IA":

            st.markdown("### 🤖 Assistente de análise")
            st.caption("Faça perguntas sobre eventos, jogadores e estatísticas da partida selecionada.")

            if "thread_id" not in st.session_state:

                st.session_state.thread_id = str(uuid.uuid4())

            if "historico_chat" not in st.session_state:

                st.session_state.historico_chat = []

            for mensagem in st.session_state.historico_chat:

                with st.chat_message(mensagem["role"]):

                    st.markdown(mensagem["content"])

            pergunta = st.chat_input("Ex.: Quem marcou os gols da Coreia do Sul?")

            if pergunta:

                st.session_state.historico_chat.append({"role": "user", "content": pergunta})

                with st.chat_message("user"):

                    st.markdown(pergunta)

                with st.chat_message("assistant"):

                    with st.spinner("Consultando as ferramentas..."):

                        try:

                            from app.agente import consultar_agente
                            resposta = consultar_agente(pergunta, st.session_state.thread_id, id_selecionada)

                        except Exception as erro:

                            resposta = str(erro)

                        st.markdown(resposta)
                        st.session_state.historico_chat.append({"role": "assistant", "content": resposta})

            if st.button("Limpar conversa"):

                st.session_state.historico_chat = []
                st.session_state.thread_id = str(uuid.uuid4())
                st.rerun()

    except Exception as erro:

        st.error(f"Não foi possível carregar a partida: {erro}")
        st.info("Confira o ID da partida e a conexão com o StatsBomb Open Data.")
