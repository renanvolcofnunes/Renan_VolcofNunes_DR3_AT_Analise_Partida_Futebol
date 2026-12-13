import os
from langchain_openai import ChatOpenAI


# Configura o modelo de linguagem utilizando o Groq.
def criar_llm():

    chave = os.getenv("GROQ_API_KEY")

    if not chave:
        raise RuntimeError("GROQ_API_KEY não configurada.")

    llm = ChatOpenAI(
        model="openai/gpt-oss-20b",
        temperature=0,
        api_key=chave,
        base_url="https://api.groq.com/openai/v1",
        use_responses_api=False
    )

    return llm
