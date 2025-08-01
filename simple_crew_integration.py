#!/usr/bin/env python3

from pydantic import BaseModel, Field, validator
from typing import Tuple, List
from crewai import Crew, Process
from agentes.consultor_carreiras import criar_consultor_carreiras
from tasks.consulta_carreira import criar_task_consulta_carreira, criar_task_simples
from retriever import buscar_contexto

class ConsultaRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=1000)
    top_k: int = Field(2, ge=1, le=10, description="Número máximo de contextos")
    
    @validator('question')
    def validar_question(cls, v):
        if not v.strip():
            raise ValueError('Pergunta não pode estar vazia')
        return v.strip()

class ConsultaResponse(BaseModel):
    resposta: str = Field(..., min_length=1)
    fonte: str = Field(..., pattern='^(database|web)$')
    
    @validator('resposta')
    def validar_resposta(cls, v):
        if not v.strip():
            raise ValueError('Resposta não pode estar vazia')
        return v.strip()

def career_consultation_with_context(question: str) -> Tuple[str, str]:
    """Retorna: (resposta, fonte_contexto)"""
    
    # Valida entrada
    request = ConsultaRequest(question=question)
    
    contextos, fonte = buscar_contexto(request.question, top_k=request.top_k)
    print(f"📊 Contexto obtido de: {fonte} ({len(contextos)} itens)")
    
    agent = criar_consultor_carreiras()
    contexto_texto = "\n".join([f"- {ctx}" for ctx in contextos]) if contextos else "Use seu conhecimento geral sobre carreiras"
    
    task = criar_task_consulta_carreira(request.question, contexto_texto)
    task.agent = agent
    
    crew = Crew(
        agents=[agent],
        tasks=[task],
        process=Process.sequential,
        verbose=False
    )
    
    for tentativa in range(2):
        try:
            resultado = crew.kickoff()
            
            if hasattr(resultado, 'raw'):
                resposta_final = resultado.raw.strip()
            else:
                resposta_final = str(resultado).strip()
            
            # Limpeza de prefixos CrewAI
            prefixes_to_remove = [
                "Thought:", "Final Answer:", "Resposta:", "IMPORTANTE:", 
                "CONTEXTO:", "PERGUNTA:", "INSTRUÇÕES:", "Resposta em português:",
                "Pensamento:", "Action:", "Observation:", "I need to", "I should",
                "Let me", "I'll", "I can", "I will", "Based on"
            ]
            
            meta_responses = [
                "Estou preparado", "Estou pronto", "Vou responder", "Posso responder",
                "Irei fornecer", "Estou aqui para", "Com base no contexto", "Com experiência",
                "💾 *Fonte:", "*Fonte:"
            ]
            
            for prefix in prefixes_to_remove:
                if resposta_final.startswith(prefix):
                    resposta_final = resposta_final[len(prefix):].strip()
                pattern = f" {prefix}"
                if pattern in resposta_final:
                    parts = resposta_final.split(pattern, 1)
                    if len(parts) > 1:
                        resposta_final = parts[1].strip()
            
            for meta in meta_responses:
                if meta in resposta_final:
                    parts = resposta_final.split(meta, 1)
                    if len(parts) > 1:
                        after_meta = parts[1].strip()
                        if after_meta and len(after_meta) > 20:
                            resposta_final = after_meta
                        else:
                            resposta_final = parts[0].strip()
            
            # Remove linhas de reasoning
            linhas = resposta_final.split('\n')
            linhas_limpas = []
            for linha in linhas:
                linha = linha.strip()
                skip_line = False
                for prefix in prefixes_to_remove + meta_responses:
                    if linha.startswith(prefix):
                        skip_line = True
                        break
                
                if not skip_line and linha and not linha.lower().startswith(('i need', 'i should', 'let me', 'based on')):
                    linhas_limpas.append(linha)
            
            resposta_final = ' '.join(linhas_limpas).strip()
            
            # Remove sufixos de fonte
            fonte_suffixes = ["💾 *Fonte: database*", "💾 *Fonte: web*", "💾 *Fonte: generated*"]
            for suffix in fonte_suffixes:
                resposta_final = resposta_final.replace(suffix, "").strip()
            
            english_indicators = ["I now know", "I can give", "great answer", "based on"]
            is_english = any(indicator.lower() in resposta_final.lower() for indicator in english_indicators)
            is_too_short = len(resposta_final.strip()) < 30
            
            if not is_english and not is_too_short:
                # Valida saída antes de retornar
                response = ConsultaResponse(resposta=resposta_final, fonte=fonte)
                return response.resposta, response.fonte
            
            if tentativa == 0:
                task = criar_task_simples(request.question)
                task.agent = agent
                
        except Exception as e:
            print(f"⚠️ Erro no CrewAI (tentativa {tentativa + 1}): {e}")
            if tentativa == 0:
                task = criar_task_simples(request.question)
                task.agent = agent
            continue
    
    resposta_generica = f"Para {request.question.lower()}, recomendo pesquisar sobre o assunto e buscar orientação de profissionais experientes. Mantenha-se atualizado com as tendências da área e pratique consistentemente."
    
    # Valida saída genérica
    response = ConsultaResponse(resposta=resposta_generica, fonte=fonte)
    return response.resposta, response.fonte 