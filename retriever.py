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
    
    # Busca no Qdrant primeiro
    try:
        resultados = qdrant.search(
            collection_name="carreira",
            query_vector=vetor,
            limit=top_k,
            score_threshold=threshold
        )
        
        if resultados:
            contextos = [r.payload["text"] for r in resultados]
            return contextos, "database"
            
    except Exception as e:
        pass
    
    # Se não encontrou, busca na web
    contextos_web = buscar_na_web(pergunta)
    
    adicionar_contextos_automatico(pergunta, contextos_web)
    return contextos_web, "web"

def buscar_na_web(pergunta: str, max_results=2) -> list[str]:
    try:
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
        
        if data.get('Abstract') and len(data['Abstract']) > 50:
            contextos.append(data['Abstract'])
        
        for topic in data.get('RelatedTopics', [])[:max_results]:
            if isinstance(topic, dict) and 'Text' in topic:
                text = topic['Text']
                if len(text) > 50:
                    contextos.append(text)
        
        if not contextos:
            contextos = buscar_web_fallback(pergunta)
        
        return contextos[:max_results]
        
    except Exception:
        return buscar_web_fallback(pergunta)

def buscar_web_fallback(pergunta: str) -> list[str]:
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
    try:
        try:
            qdrant.get_collection("carreira")
        except:
            qdrant.create_collection(
                collection_name="carreira",
                vectors_config=VectorParams(size=384, distance=Distance.COSINE)
            )
        
        if contextos:
            print(f"🌐 Adicionados {len(contextos)} contextos da web ao banco")
            
        points = []
        for ctx in contextos:
            if isinstance(ctx, str) and len(ctx.strip()) > 10:
                vetor = model.encode(ctx).tolist()
                points.append(PointStruct(
                    id=str(uuid.uuid4()),
                    vector=vetor,
                    payload={"text": ctx, "pergunta": pergunta}
                ))
                print(f"  {len(points)}. {ctx[:100]}...")
        
        if points:
            qdrant.upsert(collection_name="carreira", points=points)
            
    except Exception as e:
        print(f"Erro ao adicionar contextos: {e}")

def adicionar_contexto_manual(texto: str, tags: list[str] = None):
    try:
        try:
            qdrant.get_collection("carreira")
        except:
            qdrant.create_collection(
                collection_name="carreira",
                vectors_config=VectorParams(size=384, distance=Distance.COSINE)
            )
        
        vetor = model.encode(texto).tolist()
        
        payload = {"text": texto}
        if tags:
            payload["tags"] = tags
        
        point = PointStruct(
            id=str(uuid.uuid4()),
            vector=vetor,
            payload=payload
        )
        
        qdrant.upsert(collection_name="carreira", points=[point])
        print(f"✅ Contexto adicionado: {texto[:100]}...")
        return True
        
    except Exception as e:
        print(f"❌ Erro ao adicionar contexto: {e}")
        return False
