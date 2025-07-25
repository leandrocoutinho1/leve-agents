import json
import os
from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance, PointStruct
from sentence_transformers import SentenceTransformer
from dotenv import load_dotenv
import uuid

def alimentar_banco_completo():
    """Alimenta o banco Qdrant com todos os dados dos arquivos JSON"""
    
    # Carrega variáveis de ambiente
    load_dotenv()
    
    # Conecta ao Qdrant
    qdrant = QdrantClient(
        url=os.getenv('QDRANT_URL'),
        api_key=os.getenv('QDRANT_API_KEY')
    )
    
    # Carrega o modelo de embeddings
    print("🤖 Carregando modelo de embeddings...")
    model = SentenceTransformer('all-MiniLM-L6-v2')
    
    # Define arquivos para processar
    arquivos = [
        'dados/blocos_finais_disc.json',
        'dados/blocos_finais_carreiras.json', 
        'dados/blocos_finais_areas_promissoras.json',
        'dados/blocos_finais_cliftonstrengths.json'
    ]
    
    # Lista para armazenar todos os pontos
    pontos = []
    contador = 0
    
    # Processa cada arquivo
    for arquivo in arquivos:
        print(f"\n📂 Processando {arquivo}...")
        
        try:
            with open(arquivo, 'r', encoding='utf-8') as f:
                dados = json.load(f)
            
            for item in dados:
                # Gera embedding do texto
                texto = item['text']
                vetor = model.encode(texto).tolist()
                
                # Cria payload com metadados
                payload = {
                    'text': texto,
                    'id_original': item['id'],
                    'categoria': item['metadata']['categoria'],
                    'tags': item['metadata']['tags'],
                    'nivel': item['metadata']['nível'],
                    'fonte': item['fonte'],
                    'arquivo_origem': arquivo
                }
                
                # Cria ponto para o Qdrant
                ponto = PointStruct(
                    id=str(uuid.uuid4()),
                    vector=vetor,
                    payload=payload
                )
                
                pontos.append(ponto)
                contador += 1
                
                if contador % 10 == 0:
                    print(f"   ✅ Processados {contador} itens...")
                    
        except Exception as e:
            print(f"❌ Erro ao processar {arquivo}: {e}")
            continue
    
    # Insere todos os pontos no Qdrant
    print(f"\n🗃️ Inserindo {len(pontos)} pontos no Qdrant...")
    
    try:
        # Verifica se a coleção existe, se não, cria
        try:
            qdrant.get_collection("carreira")
            print("📋 Coleção 'carreira' já existe")
        except:
            print("🆕 Criando coleção 'carreira'...")
            qdrant.create_collection(
                collection_name="carreira",
                vectors_config=VectorParams(
                    size=384,
                    distance=Distance.COSINE
                )
            )
        
        # Insere os pontos em lotes
        batch_size = 50
        for i in range(0, len(pontos), batch_size):
            lote = pontos[i:i + batch_size]
            qdrant.upsert(
                collection_name="carreira",
                points=lote
            )
            print(f"   ✅ Inserido lote {i//batch_size + 1}/{(len(pontos)//batch_size) + 1}")
        
        print(f"\n🎉 Sucesso! {len(pontos)} contextos adicionados ao banco!")
        
        # Mostra estatísticas
        print("\n📊 Estatísticas por categoria:")
        categorias = {}
        for ponto in pontos:
            categoria = ponto.payload['categoria']
            categorias[categoria] = categorias.get(categoria, 0) + 1
        
        for categoria, count in categorias.items():
            print(f"   📌 {categoria}: {count} itens")
            
    except Exception as e:
        print(f"❌ Erro ao inserir no Qdrant: {e}")


if __name__ == "__main__":
    print("🚀 Iniciando alimentação do banco de dados...")
    alimentar_banco_completo()