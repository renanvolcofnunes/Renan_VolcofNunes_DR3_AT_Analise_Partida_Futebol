import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()

def obter_chave_groq():

    chave = os.getenv("GROQ_API_KEY")

    if chave:

        return chave

    try:

        import streamlit as st
        chave = st.secrets.get("GROQ_API_KEY")

        if chave:

            return str(chave)

    except Exception:

        pass

    return None

def criar_llm():

    chave = obter_chave_groq()

    if not chave:

        raise RuntimeError("GROQ_API_KEY não configurada. Configure a variável de ambiente ou o arquivo .streamlit/secrets.toml.")

    modelo = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")

    return ChatOpenAI(model=modelo, temperature=0, api_key=chave, base_url="https://api.groq.com/openai/v1", use_responses_api=False, timeout=45, max_retries=2)
