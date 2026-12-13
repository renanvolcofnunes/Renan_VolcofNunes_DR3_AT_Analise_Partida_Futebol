from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from app.eventos import eventos_principais
from app.llm import criar_llm


# Gera uma sumarização utilizando os eventos reais da partida.
def sumarizar_partida(id_partida: int):

    eventos = eventos_principais(id_partida)

    llm = criar_llm()

    prompt = ChatPromptTemplate.from_messages([
        ("system",
         "Você é um analista de futebol. "
         "Responda em português de forma clara e objetiva. "
         "Utilize apenas os dados fornecidos. "
         "Não invente jogadores, gols, assistências ou cartões. "
         "Apresente os principais acontecimentos da partida."),
        ("human", "Eventos da partida: {eventos}")
    ])

    chain = prompt | llm | StrOutputParser()

    resumo = chain.invoke({"eventos": eventos})

    return resumo
