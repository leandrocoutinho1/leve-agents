from retriever import buscar_contexto, buscar_contexto_legado
import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

def pipeline_carreira_com_fonte(pergunta: str) -> tuple[str, str]:
    load_dotenv()
    llm = ChatGroq(
        api_key=os.getenv("GROQ_API_KEY"),
        model="llama3-8b-8192"
    )
    
    contextos, fonte = buscar_contexto(pergunta, top_k=2)
    
    prompt = f"""
Você é um consultor de carreiras especializado.
Baseado no contexto fornecido, forneça uma resposta CURTA, PRÁTICA e ACIONÁVEL.
MÁXIMO 3-4 frases. Seja direto ao ponto.
Ofereça dicas concretas sem explicações longas.

Contexto:
{chr(10).join(contextos)}

Pergunta: {pergunta}

Resposta (máximo 3-4 frases):"""

    resposta = llm.invoke(prompt)
    return resposta.content, fonte
