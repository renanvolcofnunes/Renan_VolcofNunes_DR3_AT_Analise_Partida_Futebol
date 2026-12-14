from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver
from app.ferramentas import consultar_eventos_partida, comparar_jogadores, consultar_ranking_jogadores
from app.llm import criar_llm

memoria = InMemorySaver()
agente = None

def obter_agente():

    global agente

    if agente is None:

        agente = create_agent(model=criar_llm(), tools=[consultar_eventos_partida, comparar_jogadores, consultar_ranking_jogadores], checkpointer=memoria, system_prompt="Você é um assistente especializado em análise de partidas de futebol. Responda sempre em português brasileiro. Use as ferramentas disponíveis para consultar eventos e comparar jogadores e gerar rankings estatísticos. Utilize o ID da partida informado no contexto da pergunta. Não invente estatísticas, resultados ou acontecimentos. Utilize somente informações retornadas pelas ferramentas. Se não houver dados suficientes, informe a limitação. Explique os resultados de maneira clara e objetiva. Considere o histórico da conversa. Não mencione detalhes internos de implementação.")

    return agente

def consultar_agente(pergunta: str, thread_id: str = "conversa_teste", id_partida: int = 3869253):

    if not pergunta or not pergunta.strip():

        return "Digite uma pergunta."

    try:

        assistente = obter_agente()
        config = {"configurable": {"thread_id": thread_id}}
        mensagem = f"Partida selecionada: {id_partida}. Pergunta do usuário: {pergunta.strip()}"
        resultado = assistente.invoke({"messages": [{"role": "user", "content": mensagem}]}, config=config)
        resposta = resultado["messages"][-1].content

        if isinstance(resposta, list):

            resposta = "\n".join(bloco.get("text", "") for bloco in resposta if isinstance(bloco, dict))

        return str(resposta)

    except RuntimeError:

        raise

    except Exception as erro:

        raise RuntimeError(f"Não foi possível consultar o assistente: {erro}") from erro
