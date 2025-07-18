# Consultor de Carreiras AI

API inteligente para consultas sobre carreiras com **busca híbrida** (Qdrant + Web) e **aprendizado automático**.

## Iniciar

1. **Alimentar banco inicial:**
```bash
python alimentar_banco.py
```

2. **Iniciar API:**
```bash
python api.py
```

## Como funciona

### 🔄 **Fluxo Inteligente:**

1. **Busca no Qdrant** → Se encontrar contexto relevante, responde imediatamente
2. **Busca na Web** → Se não encontrar, busca na web (DuckDuckGo API)
3. **Adiciona ao Banco** → Salva automaticamente os novos contextos no Qdrant
4. **Responde** → Gera resposta com o contexto encontrado
5. **Aprende** → Próxima pergunta similar será mais rápida (busca no banco)

### 📊 **Fontes de Resposta:**
- `"database"` → Encontrou no Qdrant
- `"web"` → Buscou na web e adicionou ao banco
- `"generated"` → Contexto genérico (último recurso)

## Endpoints

### Consultar
**POST** `http://localhost:8000/consultar`
```json
{
  "pergunta": "Como fazer networking eficaz?"
}
```

**Resposta:**
```json
{
  "resposta": "Para fazer networking eficaz...",
  "fonte": "database"
}
```

### Adicionar Contexto Manual
**POST** `http://localhost:8000/adicionar-contexto`
```json
{
  "texto": "Novo conhecimento sobre carreira...",
  "tags": ["networking", "linkedin"]
}
```

## Exemplo de Aprendizado

### Primera vez:
```
Pergunta: "O que é design thinking em carreira?"
Fluxo: Qdrant ❌ → Web ✅ → Adiciona ao banco → Responde
Fonte: "web"
```

### Segunda vez:
```
Pergunta: "Como usar design thinking na carreira?"
Fluxo: Qdrant ✅ → Responde (rápido!)
Fonte: "database"
```

## Configuração

Arquivo `.env`:
```
GROQ_API_KEY=sua_chave
QDRANT_URL=sua_url
QDRANT_API_KEY=sua_chave
```

## Arquivos

- `api.py` - API FastAPI com 2 endpoints
- `tasks.py` - Pipeline LLM
- `retriever.py` - Busca híbrida + aprendizado automático
- `alimentar_banco.py` - Script para alimentar banco inicial
- `llm.py` - Configuração LLM

## Vantagens

✅ **Rápido**: Busca no banco primeiro
✅ **Inteligente**: Aprende automaticamente
✅ **Sempre responde**: Fallbacks múltiplos
✅ **Cresce sozinho**: Alimentação automática via web 