# %%
from fastapi import FastAPI, HTTPException
from apps.shared.models import DadoRH, DadoFinanceiro, FluxoDados
import pika
import json
import chromadb
from sentence_transformers import SentenceTransformer

# 1. Inicialização dos Motores (Aproveitando sua RAM de 70GB)
app = FastAPI(title="Indústria 4.0 - Gateway & RAG")


# %%
# Carrega o modelo de "frequência" para busca semântica
print("Sintonizando modelo de busca...")
busca_model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')

# Conecta à Memória Vetorial
chroma_client = chromadb.HttpClient(host='localhost', port=8000)

# 2. Configuração do Canal de Transmissão (RabbitMQ)
def get_rabbitmq_channel():
    try:
        connection = pika.BlockingConnection(
            pika.ConnectionParameters(
                host='localhost',
                credentials=pika.PlainCredentials('admin', 'industria40')
            )
        )
        channel = connection.channel()
        channel.queue_declare(queue='fila_rh', durable=True)
        channel.queue_declare(queue='fila_financeiro', durable=True)
        return connection, channel
    except Exception as e:
        print(f"Erro ao sintonizar RabbitMQ: {e}")
        return None, None

# --- ENDPOINT 1: INGESTÃO (A ONDA ENTRA) ---
@app.post("/ingestao")
async def ingerir_dados(dado: FluxoDados):
    conn, ch = get_rabbitmq_channel()
    if not conn:
        raise HTTPException(status_code=503, detail="RabbitMQ fora de sintonia")
    
    try:
        rota = f"fila_{dado.setor.lower()}"
        ch.basic_publish(
            exchange='',
            routing_key=rota,
            body=dado.json(),
            properties=pika.BasicProperties(delivery_mode=2)
        )
        conn.close()
        return {"status": "onda_transmitida", "destino": rota, "id": dado.id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# --- ENDPOINT 2: BUSCA SEMÂNTICA (O RAG CONSULTA) ---
@app.get("/buscar_talento")
async def buscar_talento(query: str, n_resultados: int = 3):
    try:
        # Transformação Algébrica: Texto -> Vetor
        vetor_pergunta = busca_model.encode(query).tolist()
        
        # Acessa a memória persistente
        colecao_rh = chroma_client.get_collection(name="rh_vetores")
        
        # Geometria da Informação: Busca por proximidade
        resultados = colecao_rh.query(
            query_embeddings=[vetor_pergunta],
            n_results=n_resultados
        )
        
        return {
            "pergunta": query,
            "talentos_encontrados": resultados['metadatas'],
            "contexto": resultados['documents'],
            "distancias": resultados['distances']
        }
    except Exception as e:
        raise HTTPException(status_code=404, detail="Memória vetorial vazia ou inacessível")

@app.get("/")
def home():
    return {"status": "Indústria 4.0 Ativa", "modelo": "MiniLM-L12-v2"}
# %%
