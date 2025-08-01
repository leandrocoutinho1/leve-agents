import warnings
import os
warnings.filterwarnings("ignore")
os.environ["TOKENIZERS_PARALLELISM"] = "false"

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, validator
from simple_crew_integration import career_consultation_with_context
import uvicorn

app = FastAPI(title="Consultor de Carreiras AI - CrewAI")

class Pergunta(BaseModel):
    pergunta: str = Field(
        ..., 
        min_length=3, 
        max_length=500,
        description="Pergunta sobre carreiras profissionais"
    )
    
    @validator('pergunta')
    def validar_pergunta(cls, v):
        if not v.strip():
            raise ValueError('Pergunta não pode estar vazia')
        
        # Remove caracteres especiais excessivos
        if len([c for c in v if not c.isalnum() and c not in ' .,?!-']) > len(v) * 0.3:
            raise ValueError('Pergunta contém muitos caracteres especiais')
        
        return v.strip()

class Resposta(BaseModel):
    resposta: str = Field(..., min_length=1, description="Resposta do consultor")
    fonte: str = Field(..., description="Fonte do contexto utilizado")
    
    @validator('resposta')
    def validar_resposta(cls, v):
        if not v.strip():
            raise ValueError('Resposta não pode estar vazia')
        return v.strip()
    
    @validator('fonte')
    def validar_fonte(cls, v):
        fontes_validas = ['crewai-database', 'crewai-web', 'crewai']
        if v not in fontes_validas:
            raise ValueError(f'Fonte deve ser uma das seguintes: {fontes_validas}')
        return v

@app.post("/consultar", response_model=Resposta)
async def consultar(request: Pergunta) -> Resposta:
    try:
        print(f"💬 {request.pergunta}")
        
        resposta_texto, fonte_contexto = career_consultation_with_context(request.pergunta)
        fonte_parte = f"crewai-{fonte_contexto}"
        
        print(f"✅ [{fonte_parte}] {resposta_texto[:50]}...")
        
        return Resposta(resposta=resposta_texto, fonte=fonte_parte)
    
    except Exception as e:
        print(f"❌ Erro interno: {e}")
        raise HTTPException(
            status_code=500, 
            detail="Erro interno do servidor. Tente novamente."
        )

if __name__ == "__main__":
    print("🚀 Consultor de Carreiras API - CrewAI")
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info") 