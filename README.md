# Indústria 4.0: Pipeline RAG com RabbitMQ e Llama 3

Este projeto é um protótipo de **Inteligência de Dados** que utiliza uma arquitetura de mensageria assíncrona para processar informações de RH e Financeiro em um espaço vetorial.

## 🛠️ Geometria do Sistema
- **Ingestão:** API RESTful com FastAPI e Pydantic (Validação de Ondas).
- **Mensageria:** RabbitMQ (Transporte Binário e Resiliência).
- **Vetorização:** SentenceTransformers (Embedding Seno/Cosseno) rodando em Workers.
- **Memória:** ChromaDB (Banco Vetorial para Geometria da Informação).
- **Cérebro:** Llama 3 via Ollama (Inference Engine Local).
- **Orquestração:** LlamaIndex (Norma de Contexto para RAG).

## 🚀 Como Operar a Manobra
1. **Infraestrutura:** `docker compose up -d`
2. **Gateway:** `uvicorn apps.api.main:app --port 8080`
3. **Operários:** `python -m apps.workers.worker_rh` e `worker_fin`
4. **Cérebro:** `ollama serve`
5. **Interface:** `streamlit run apps/api/interface.py`

## 📚 Conceitos Aplicados
- Teoria da Medida e Probabilidade em Espaços Vetoriais.
- Arquitetura Orientada a Eventos (EDA).
- Recuperação Aumentada por Geração (RAG).

