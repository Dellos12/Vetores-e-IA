# %%
import chromadb
from llama_index.core import VectorStoreIndex, StorageContext
from llama_index.vector_stores.chroma import ChromaVectorStore
from llama_index.embeddings.huggingface import HuggingFaceEmbedding

# 1. Configuração da "Antena" de Embeddings (Local na sua RAM)
embed_model = HuggingFaceEmbedding(model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")
# %%
def obter_motor_de_busca():
    # Conecta ao ChromaDB que está no Docker
    db = chromadb.HttpClient(host='localhost', port=8000)
    chroma_collection = db.get_or_create_collection("rh_vetores")
    
    # Define o armazém vetorial (Vector Store)
    vector_store = ChromaVectorStore(chroma_collection=chroma_collection)
    storage_context = StorageContext.from_defaults(vector_store=vector_store)
    
    # Cria o Índice (A estrutura algébrica que o LLM entende)
    index = VectorStoreIndex.from_vector_store(
        vector_store, 
        storage_context=storage_context,
        embed_model=embed_model
    )
    
    return index.as_query_engine()
# %%
