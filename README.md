# Consultor de Carreiras AI - CrewAI

API inteligente para consultas sobre carreiras usando **CrewAI** com busca híbrida (Qdrant + Web) e aprendizado automático.

## 🚀 Iniciar

### 1. Configuração do ambiente
Copie o arquivo de exemplo e configure suas credenciais:
```bash
cp .env.test .env
```

Edite o `.env` com suas chaves:
```env
QDRANT_API_KEY=sua_chave_qdrant
QDRANT_URL=https://sua-instancia.qdrant.tech:6333
GROQ_API_KEY=sua_chave_groq
MODEL=llama3-8b-8192
```

### 2. Instalar dependências
```bash
pip install -r requirements.txt
```

### 3. Alimentar banco de dados (opcional)
```bash
python alimentar_banco_completo.py
```

### 4. Iniciar API
```bash
python api.py
```

## 🤖 Como funciona

### Arquitetura CrewAI
O sistema usa **CrewAI** para orquestrar um agente especialista em carreiras:

1. **Agente**: Consultor de carreiras que responde em português
2. **Task**: Processa pergunta + contexto e gera resposta prática
3. **Crew**: Orquestra a execução do agente + task

### 🔄 Fluxo Inteligente

1. **Busca Contexto** → Qdrant (banco) → Web (se necessário)
2. **Cria Agente** → Especialista em carreiras configurado
3. **Monta Task** → Pergunta + contexto encontrado
4. **CrewAI Executa** → Agente processa e responde
5. **Aprendizado** → Novos contextos da web são salvos no banco

### 📊 Fontes de Resposta
- `"crewai-database"` → Contexto encontrado no Qdrant
- `"crewai-web"` → Contexto buscado na web
- `"crewai"` → Conhecimento interno do LLM

## 📡 API

### Endpoint Principal
**POST** `http://localhost:8000/consultar`

**Request:**
```json
{
  "pergunta": "Como fazer networking eficaz?"
}
```

**Response:**
```json
{
  "resposta": "Para fazer networking eficaz, comece por definir claramente seus objetivos...",
  "fonte": "crewai-database"
}
```

## 💡 Exemplo de Aprendizado

### Primeira consulta:
```
Pergunta: "Como se tornar Product Manager?"
Fluxo: Qdrant ❌ → Web ✅ → Adiciona ao banco → CrewAI responde
Fonte: "crewai-web"
```

### Segunda consulta:
```
Pergunta: "Habilidades para Product Manager"
Fluxo: Qdrant ✅ → CrewAI responde (rápido!)
Fonte: "crewai-database"
```

## ⚙️ Estrutura do Projeto

```
leve-agents/
├── api.py                      # FastAPI + endpoint principal
├── simple_crew_integration.py  # Lógica CrewAI principal
├── agentes/
│   └── consultor_carreiras.py  # Definição do agente
├── tasks/
│   └── consulta_carreira.py    # Definição das tasks
├── retriever.py                # Busca híbrida Qdrant + Web
├── llm.py                      # Configuração LLM (Groq)
├── dados/                      # JSONs para popular banco
└── alimentar_banco_completo.py # Script inicial de dados
```

## 🎯 Características

- ✅ **CrewAI nativo** - Agente especializado em carreiras
- ✅ **Português** - Respostas sempre em português
- ✅ **Busca inteligente** - Banco → Web → Aprende automaticamente
- ✅ **Threshold ajustável** - Similaridade 0.3 para flexibilidade
- ✅ **Tratamento de erro** - Sistema robusto que sempre responde
- ✅ **Logs limpos** - Informações essenciais sem poluição 