# %%
import pika
import json
import chromadb
from sentence_transformers import SentenceTransformer
from apps.shared.models import DadoRH

# 1. Carregando a "Inteligência" na RAM (Aproveitando seus 70GB)
print("Iniciando Modelo de Embedding... Aguarde.")
model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')

# 2. Conectando à Memória Vetorial (ChromaDB)
# No Docker, o Chroma está na porta 8000
chroma_client = chromadb.HttpClient(host='localhost', port=8000)
colecao_rh = chroma_client.get_or_create_collection(name="rh_vetores")

def processar_rh(ch, method, properties, body):
    # Converte o binário de volta para o objeto Pydantic
    dados_dict = json.loads(body)
    dado = DadoRH(**dados_dict)
    
    print(f" [v] Processando currículo de: {dado.nome}")
    
    # 3. A Álgebra: Transformando texto em um vetor de 384 dimensões
    vetor = model.encode(dado.curriculo).tolist()
    
    # 4. Armazenando no subespaço do ChromaDB
    colecao_rh.add(
        embeddings=[vetor],
        documents=[dado.curriculo],
        metadatas=[{"nome": dado.nome, "id": dado.id}],
        ids=[dado.id]
    )
    
    # Confirma para o RabbitMQ que a onda foi processada (ACK)
    ch.basic_ack(delivery_tag=method.delivery_tag)
    print(f" [ok] Currículo de {dado.nome} integrado à memória vetorial.")

# 5. Configuração da Escuta (Consumidor)
connection = pika.BlockingConnection(pika.ConnectionParameters(
    host='localhost', credentials=pika.PlainCredentials('admin', 'industria40')))
channel = connection.channel()

channel.queue_declare(queue='fila_rh', durable=True)
channel.basic_qos(prefetch_count=1) # Processa um por vez (estabilidade)
channel.basic_consume(queue='fila_rh', on_message_callback=processar_rh)

print(' [*] Worker RH aguardando ondas de dados. Para sair pressione CTRL+C')
channel.start_consuming()

# %%
