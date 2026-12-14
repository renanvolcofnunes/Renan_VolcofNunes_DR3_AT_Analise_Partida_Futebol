from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from app.eventos import eventos_principais
from app.llm import criar_llm

ESTILOS_NARRACAO = {"formal": "Use linguagem formal, profissional e objetiva. Apresente os acontecimentos em ordem cronológica.", "humorístico": "Use linguagem leve, descontraída e criativa, com humor respeitoso. Não invente jogadas, falas, reações ou acontecimentos.", "técnico": "Use linguagem técnica e analítica. Explique a sequência dos eventos e destaque os dados registrados, sem inferir táticas ou intenções que não estejam nos dados."}

def _gerar_texto(id_partida: int, instrucao: str):

    eventos = eventos_principais(id_partida)

    if not eventos:

        return "Não foram identificados gols, assistências ou cartões nos dados consultados."

    placar = {}

    for evento in eventos:

        if evento["evento"] == "Gol":

            equipe = evento["equipe"]
            placar[equipe] = placar.get(equipe, 0) + 1

    placar_texto = " | ".join(f"{equipe}: {gols} gol(s)" for equipe, gols in placar.items()) if placar else "Não há gols registrados nos eventos principais."
    llm = criar_llm()
    prompt = ChatPromptTemplate.from_messages([("system", "Você é um analista de futebol que trabalha exclusivamente com dados do StatsBomb. Responda em português brasileiro. Utilize somente os eventos recebidos. Não invente placar, jogadores, minutos, assistências, cartões ou circunstâncias. Se os dados não permitirem uma conclusão, informe essa limitação. Não confunda o jogador que deu a assistência com o autor do gol. {instrucao}"), ("human", "ID da partida: {id_partida}\nPlacar calculado a partir dos gols registrados: {placar}\nEventos registrados: {eventos}\nProduza um texto claro, coerente e fiel aos registros.")])
    chain = prompt | llm | StrOutputParser()

    try:

        return chain.invoke({"id_partida": id_partida, "eventos": eventos, "placar": placar_texto, "instrucao": instrucao})

    except Exception as erro:

        raise RuntimeError(f"Não foi possível gerar o texto com o modelo de linguagem: {erro}") from erro

def sumarizar_partida(id_partida: int):

    instrucao = "Gere uma sumarização objetiva da partida. Comece apresentando os principais acontecimentos e termine com uma síntese dos registros."

    return _gerar_texto(id_partida, instrucao)

def gerar_narrativa_partida(id_partida: int, estilo: str):

    estilo_normalizado = estilo.strip().lower()

    if estilo_normalizado not in ESTILOS_NARRACAO:

        raise ValueError("Estilo inválido. Utilize formal, humorístico ou técnico.")

    instrucao = f"Estilo escolhido: {estilo_normalizado}. {ESTILOS_NARRACAO[estilo_normalizado]} Crie uma narração dos principais acontecimentos da partida."

    return _gerar_texto(id_partida, instrucao)
