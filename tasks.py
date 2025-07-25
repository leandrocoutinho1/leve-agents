from retriever import buscar_contexto
from llm import llm

def pipeline_carreira_com_fonte(pergunta: str) -> tuple[str, str]:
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
