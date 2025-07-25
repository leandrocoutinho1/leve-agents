# Consultor de Carreiras AI

API inteligente para consultas sobre carreiras com **busca híbrida** (Qdrant + Web) e **aprendizado automático**.

## 🚀 Iniciar

### 1. **Configuração do ambiente:**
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

### 2. **Instalar dependências:**
```bash
pip install -r requirements.txt
```

### 3. **Alimentar banco de dados:**

**Opção A - Dados básicos:**
```bash
python alimentar_banco.py
```

**Opção B - Dados completos (recomendado):**
```bash
python alimentar_banco_completo.py
```

### 4. **Iniciar API:**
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

## 📡 Endpoints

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

## 💡 Exemplo de Aprendizado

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

## ⚙️ Configuração

### Variáveis de Ambiente
O arquivo `.env.test` contém um exemplo da estrutura necessária:
```env
QDRANT_API_KEY=...
QDRANT_URL=...
GROQ_API_KEY=...
MODEL=...
```

## 📁 Arquivos

- `api.py` - API FastAPI com 2 endpoints
- `tasks.py` - Pipeline LLM centralizado
- `retriever.py` - Busca híbrida + aprendizado automático
- `llm.py` - Configuração centralizada do LLM
- `alimentar_banco.py` - Script para alimentar banco inicial
- `alimentar_banco_completo.py` - Script para dados completos (JSON)
- `.env.test` - Exemplo de configuração 