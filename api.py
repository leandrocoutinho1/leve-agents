import warnings
import os
warnings.filterwarnings("ignore")
os.environ["TOKENIZERS_PARALLELISM"] = "false"

from fastapi import FastAPI
from pydantic import BaseModel
from simple_crew_integration import career_consultation_with_context
import uvicorn

app = FastAPI(title="Consultor de Carreiras AI - CrewAI")

class Pergunta(BaseModel):
    pergunta: str

class Resposta(BaseModel):
    resposta: str
    fonte: str

@app.post("/consultar")
async def consultar(request: Pergunta) -> Resposta:
    print(f"💬 {request.pergunta}")
    
    resposta_texto, fonte_contexto = career_consultation_with_context(request.pergunta)
    fonte_parte = f"crewai-{fonte_contexto}"
    
    print(f"✅ [{fonte_parte}] {resposta_texto[:50]}...")
    
    return Resposta(resposta=resposta_texto, fonte=fonte_parte)

if __name__ == "__main__":
    print("🚀 Consultor de Carreiras API - CrewAI")
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info") 