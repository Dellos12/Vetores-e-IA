# %%
import pika, json, chromadb
from sentence_transformers import SentenceTransformer
from apps.shared.models import DadoFinanceiro

# %%
print("Iniciando Worker Financeiro...")
model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
chroma_client = chromadb.HttpClient(host='localhost', port=8000)
colecao_fin = chroma_client.get_or_create_collection(name="fin_vetores")
# %%
def processar_fin(ch, method, properties, body):
    dado = DadoFinanceiro(**json.loads(body))
    print(f" [v] Processando Transação: {dado.transacao_id}")
    vetor = model.encode(f"{dado.descricao} valor {dado.valor}").tolist()
    colecao_fin.add(embeddings=[vetor], documents=[dado.descricao], 
                    metadatas=[{"valor": dado.valor, "id": dado.id}], ids=[dado.id])
    ch.basic_ack(delivery_tag=method.delivery_tag)

connection = pika.BlockingConnection(pika.ConnectionParameters(host='localhost', credentials=pika.PlainCredentials('admin', 'industria40')))
channel = connection.channel()
channel.queue_declare(queue='fila_financeiro', durable=True)
channel.basic_consume(queue='fila_financeiro', on_message_callback=processar_fin)
channel.start_consuming()