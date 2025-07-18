from fastapi import FastAPI
from pydantic import BaseModel
from tasks import pipeline_carreira_com_fonte
from retriever import adicionar_contexto_manual
import uvicorn

app = FastAPI(title="Consultor de Carreiras AI")

class Pergunta(BaseModel):
    pergunta: str

class NovoContexto(BaseModel):
    texto: str
    tags: list[str] = []

class Resposta(BaseModel):
    resposta: str
    fonte: str

@app.post("/consultar")
async def consultar(request: Pergunta):
    resposta_texto, fonte = pipeline_carreira_com_fonte(request.pergunta)
    return Resposta(resposta=resposta_texto, fonte=fonte)

@app.post("/adicionar-contexto")
async def adicionar_contexto(request: NovoContexto):
    """Adiciona novo contexto ao banco de conhecimento"""
    sucesso = adicionar_contexto_manual(request.texto, request.tags)
    
    if sucesso:
        return {"message": "Contexto adicionado com sucesso!", "texto": request.texto[:100] + "..."}
    else:
        return {"error": "Erro ao adicionar contexto", "texto": request.texto[:100] + "..."}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000) 