import os
from dotenv import load_dotenv
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from sentence_transformers import SentenceTransformer
import requests
import uuid
import time

load_dotenv()

qdrant = QdrantClient(
    url=os.getenv("QDRANT_URL"),
    api_key=os.getenv("QDRANT_API_KEY")
)

model = SentenceTransformer("all-MiniLM-L6-v2")

def buscar_contexto(pergunta: str, top_k=3, threshold=0.3) -> tuple[list[str], str]:
    vetor = model.encode(pergunta).tolist()
    
    # 1. Busca no Qdrant primeiro
    try:
        resultados = qdrant.search(
            collection_name="carreira",
            query_vector=vetor,
            limit=top_k,
            score_threshold=threshold
        )
        
        print(f"🔍 Busca no banco: '{pergunta}' - {len(resultados)} resultados encontrados")
        if resultados:
            for i, r in enumerate(resultados):
                print(f"  {i+1}. Score: {r.score:.3f} - {r.payload['text'][:100]}...")
        
        if resultados:
            contextos = [r.payload["text"] for r in resultados]
            return contextos, "database"
            
    except Exception as e:
        print(f"❌ Erro na busca no banco: {e}")
    
    # 2. Se não encontrou, busca na web
    contextos_web = buscar_na_web(pergunta)
    
    if contextos_web:
        # 3. Adiciona automaticamente ao banco
        adicionar_contextos_automatico(pergunta, contextos_web)
        return contextos_web, "web"
    
    # 4. Último recurso: contexto genérico
    contexto_generico = gerar_contexto_generico(pergunta)
    return [contexto_generico], "generated"

def buscar_na_web(pergunta: str, max_results=2) -> list[str]:
    """Busca real na web usando DuckDuckGo Instant Answer API"""
    try:
        # DuckDuckGo Instant Answer API (gratuita)
        query = f"carreira profissional {pergunta}"
        url = "https://api.duckduckgo.com/"
        params = {
            'q': query,
            'format': 'json',
            'no_html': '1',
            'skip_disambig': '1'
        }
        
        response = requests.get(url, params=params, timeout=10)
        data = response.json()
        
        contextos = []
        
        # Extrai do Abstract
        if data.get('Abstract') and len(data['Abstract']) > 50:
            contextos.append(data['Abstract'])
        
        # Extrai dos Related Topics
        for topic in data.get('RelatedTopics', [])[:max_results]:
            if isinstance(topic, dict) and 'Text' in topic:
                text = topic['Text']
                if len(text) > 50:  # Só textos relevantes
                    contextos.append(text)
        
        # Se não encontrou nada útil, tenta busca mais genérica
        if not contextos:
            contextos = buscar_web_fallback(pergunta)
        
        return contextos[:max_results]
        
    except Exception:
        return buscar_web_fallback(pergunta)

def buscar_web_fallback(pergunta: str) -> list[str]:
    """Fallback com conhecimento básico sobre carreira"""
    pergunta_lower = pergunta.lower()
    
    conhecimento_base = {
        "networking": [
            "Networking eficaz envolve construir relacionamentos genuínos baseados em troca de valor mútuo. Participe de eventos da sua área e mantenha contato regular com sua rede profissional.",
            "LinkedIn é uma ferramenta fundamental para networking profissional. Otimize seu perfil, compartilhe conteúdo relevante e conecte-se estrategicamente com profissionais da sua área."
        ],
        "entrevista": [
            "Preparação é fundamental para entrevistas bem-sucedidas. Pesquise a empresa, pratique respostas usando a técnica STAR e prepare perguntas inteligentes para o entrevistador.",
            "Durante entrevistas, demonstre suas competências com exemplos concretos e métricas quantificáveis. Mostre interesse genuíno pela empresa e pelo cargo."
        ],
        "transição": [
            "Transições de carreira requerem identificação de habilidades transferíveis e investimento em aprendizado contínuo. Comece com cursos online e projetos práticos na nova área.",
            "Para transição para tech, combine networking estratégico com desenvolvimento de portfólio. Participe de comunidades online e contribua para projetos open source."
        ],
        "tendências": [
            "O mercado de trabalho atual valoriza adaptabilidade, habilidades digitais e inteligência emocional. Trabalho remoto e IA são tendências consolidadas.",
            "Profissões emergentes incluem especialistas em IA, analistas de dados, especialistas em sustentabilidade e profissionais de experiência do usuário (UX/UI)."
        ]
    }
    
    for chave, conteudos in conhecimento_base.items():
        if chave in pergunta_lower:
            return conteudos
    
    return [
        "O desenvolvimento profissional moderno requer aprendizado contínuo e adaptabilidade às mudanças do mercado de trabalho.",
        "Investir em soft skills e hard skills simultaneamente é essencial para o sucesso na carreira atual."
    ]

def adicionar_contextos_automatico(pergunta: str, contextos: list[str]):
    """Adiciona contextos automaticamente após busca na web"""
    try:
        # Verifica/cria coleção
        try:
            qdrant.get_collection("carreira")
        except:
            qdrant.create_collection(
                collection_name="carreira",
                vectors_config=VectorParams(size=384, distance=Distance.COSINE)
            )
        
        points = []
        for contexto in contextos:
            if contexto.strip() and len(contexto) > 30:  # Só contextos úteis
                vetor = model.encode(contexto).tolist()
                point = PointStruct(
                    id=str(uuid.uuid4()),
                    vector=vetor,
                    payload={
                        "text": contexto,
                        "pergunta_origem": pergunta,
                        "fonte": "web_automatico",
                        "timestamp": int(time.time())
                    }
                )
                points.append(point)
        
        if points:
            qdrant.upsert(collection_name="carreira", points=points)
            print(f"🌐 Adicionados {len(points)} contextos da web ao banco")
            for i, point in enumerate(points):
                print(f"  {i+1}. {point.payload['text'][:100]}...")
            
    except Exception as e:
        print(f"Erro ao adicionar contextos: {e}")

def gerar_contexto_generico(pergunta: str) -> str:
    pergunta_lower = pergunta.lower()
    
    if "transição" in pergunta_lower or "mudança" in pergunta_lower:
        return "Transições de carreira exigem planejamento e autoavaliação de habilidades. Invista em novos conhecimentos e tenha paciência."
    
    elif "networking" in pergunta_lower or "rede" in pergunta_lower:
        return "Networking eficaz baseia-se em relacionamentos genuínos. Participe de eventos e seja ativo online."
    
    elif "entrevista" in pergunta_lower:
        return "Para entrevistas: pesquise a empresa, pratique respostas e prepare perguntas relevantes."
    
    elif "tendência" in pergunta_lower or "mercado" in pergunta_lower:
        return "O mercado valoriza adaptabilidade, habilidades digitais e inteligência emocional. Tecnologia e sustentabilidade têm grandes oportunidades."
    
    else:
        return "Desenvolvimento profissional envolve autoconhecimento, planejamento estratégico e adaptação às mudanças do mercado."

def testar_similaridade(pergunta1: str, pergunta2: str):
    """Função para testar similaridade entre duas perguntas"""
    v1 = model.encode(pergunta1)
    v2 = model.encode(pergunta2)
    
    # Cálculo manual de similaridade cosseno
    import numpy as np
    similarity = np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2))
    print(f"Similaridade entre '{pergunta1}' e '{pergunta2}': {similarity:.3f}")
    return similarity

def adicionar_contexto_manual(texto: str, tags: list[str] = None):
    """Função para adicionar contextos manualmente ao banco"""
    try:
        try:
            qdrant.get_collection("carreira")
        except:
            qdrant.create_collection(
                collection_name="carreira",
                vectors_config=VectorParams(size=384, distance=Distance.COSINE)
            )
        
        vetor = model.encode(texto).tolist()
        point = PointStruct(
            id=str(uuid.uuid4()),
            vector=vetor,
            payload={
                "text": texto,
                "tags": tags or [],
                "fonte": "manual",
                "timestamp": int(time.time())
            }
        )
        
        qdrant.upsert(collection_name="carreira", points=[point])
        return True
        
    except Exception as e:
        print(f"Erro ao adicionar contexto manual: {e}")
        return False

def listar_contextos_banco():
    """Lista todos os contextos no banco para debug"""
    try:
        resultados = qdrant.scroll(
            collection_name="carreira",
            limit=10,
            with_payload=True
        )
        
        points = resultados[0]
        print(f"📊 Total de contextos no banco: {len(points)}")
        for i, point in enumerate(points):
            print(f"  {i+1}. {point.payload.get('text', 'N/A')[:100]}...")
            print(f"      Fonte: {point.payload.get('fonte', 'N/A')}")
            
    except Exception as e:
        print(f"Erro ao listar contextos: {e}")

def buscar_contexto_legado(pergunta: str, top_k=3) -> list[str]:
    vetor = model.encode(pergunta).tolist()
    try:
        resultados = qdrant.search(
            collection_name="perfildisc",
            query_vector=vetor,
            limit=top_k
        )
        return [r.payload["text"] for r in resultados]
    except:
        return []
