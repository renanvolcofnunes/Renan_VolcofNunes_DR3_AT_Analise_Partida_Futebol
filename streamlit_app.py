import pandas as pd
import streamlit as st

from app.dados import consultar_partida
from app.eventos import eventos_principais
from app.jogadores import perfil_jogador
from app.sumarizacao import sumarizar_partida


st.set_page_config(
    page_title="Análise de Partidas de Futebol",
    page_icon="⚽",
    layout="wide"
)


# Carrega os dados da partida.
@st.cache_data(show_spinner=False)
def carregar_dados(id_partida: int):

    return consultar_partida(id_partida)


# Carrega os eventos principais da partida.
@st.cache_data(show_spinner=False)
def carregar_eventos(id_partida: int):

    return pd.DataFrame(eventos_principais(id_partida))


# Carrega o perfil do jogador.
@st.cache_data(show_spinner=False)
def carregar_perfil(id_partida: int, nome_jogador: str):

    return perfil_jogador(id_partida, nome_jogador)


# Gera a sumarização da partida.
@st.cache_data(show_spinner=False)
def carregar_resumo(id_partida: int):

    return sumarizar_partida(id_partida)


st.title("⚽ Análise de Partidas de Futebol")

st.write(
    "Explore os principais acontecimentos e as estatísticas "
    "dos jogadores de uma partida."
)


# Configura os parâmetros da consulta.
with st.sidebar:

    st.header("Consulta da partida")

    id_partida = st.number_input(
        "ID da partida",
        min_value=1,
        value=3869253,
        step=1
    )

    nome_jogador = st.text_input(
        "Nome do jogador",
        value="Neymar"
    )

    if st.button("Carregar análise", use_container_width=True):

        if nome_jogador.strip():

            st.session_state.id_partida = int(id_partida)
            st.session_state.nome_jogador = nome_jogador.strip()
            st.session_state.resumo = None

        else:

            st.warning("Informe o nome de um jogador.")


# Verifica se existe uma partida selecionada.
if "id_partida" in st.session_state:

    id_selecionada = st.session_state.id_partida
    nome_selecionado = st.session_state.nome_jogador

    try:

        with st.spinner("Carregando dados da partida..."):

            dados = carregar_dados(id_selecionada)
            eventos = carregar_eventos(id_selecionada)

        st.subheader(f"Partida selecionada: {id_selecionada}")

        gols = len(
            dados[
                (dados["type"] == "Shot") &
                (dados["shot_outcome"] == "Goal")
            ]
        )

        passes = len(dados[dados["type"] == "Pass"])

        finalizacoes = len(dados[dados["type"] == "Shot"])

        coluna1, coluna2, coluna3 = st.columns(3)

        coluna1.metric("Gols", gols)
        coluna2.metric("Passes", passes)
        coluna3.metric("Finalizações", finalizacoes)

        st.divider()

        # Apresenta os eventos principais.
        st.subheader("Principais eventos")

        if not eventos.empty:

            st.dataframe(
                eventos,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info("Nenhum evento principal encontrado.")

        st.divider()

        # Apresenta o perfil do jogador.
        st.subheader(f"Perfil do jogador: {nome_selecionado}")

        try:

            perfil = carregar_perfil(
                id_selecionada,
                nome_selecionado
            )

            st.write(f"**Nome:** {perfil['nome']}")
            st.write(f"**Equipe:** {perfil['equipe']}")

            coluna1, coluna2, coluna3, coluna4 = st.columns(4)

            coluna1.metric("Passes", perfil["passes"])
            coluna2.metric("Finalizações", perfil["finalizacoes"])
            coluna3.metric("Desarmes", perfil["desarmes"])
            coluna4.metric("Minutos jogados", perfil["minutos_jogados"])

            estatisticas = pd.DataFrame(
                {
                    "Quantidade": [
                        perfil["passes"],
                        perfil["finalizacoes"],
                        perfil["tentativas_desarme"],
                        perfil["desarmes"]
                    ]
                },
                index=[
                    "Passes",
                    "Finalizações",
                    "Tentativas de desarme",
                    "Desarmes"
                ]
            )

            st.subheader("Estatísticas do jogador")

            st.bar_chart(estatisticas)

        except Exception as erro:

            st.warning(f"Não foi possível carregar o perfil: {erro}")

        st.divider()

        # Apresenta a sumarização da partida.
        if st.button("Gerar resumo da partida"):

            with st.spinner("Gerando resumo da partida..."):

                try:

                    st.session_state.resumo = carregar_resumo(
                        id_selecionada
                    )

                except Exception as erro:

                    st.error(f"Não foi possível gerar o resumo: {erro}")

        if st.session_state.get("resumo"):

            st.subheader("Resumo da partida")

            st.write(st.session_state.resumo)

    except Exception as erro:

        st.error(f"Não foi possível carregar a partida: {erro}")

else:

    st.info(
        "Informe o ID da partida e o nome de um jogador "
        "na barra lateral e clique em Carregar análise."
    )
