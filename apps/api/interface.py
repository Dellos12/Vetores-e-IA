# %%
import streamlit as st
import requests

# %%
st.set_page_config(page_title="Indústria 4.0 - RH Inteligente", layout="wide")

st.title("🤖 Assistente Cognitivo de RH")
st.markdown("---")

# Layout de duas colunas: Esquerda (Entrada) | Direita (Busca/IA)
col1, col2 = st.columns([1, 2])

with col1:
    st.header("📥 Ingestão de Dados")
    nome = st.text_input("Nome do Candidato")
    curriculo = st.text_area("Currículo (Texto)", height=200)
    if st.button("Transmitir para RabbitMQ"):
        if nome and curriculo:
            payload = {"nome": nome, "curriculo": curriculo, "setor": "RH"}
            res = requests.post("http://localhost:8080/ingestao", json=payload)
            st.success(f"Onda enviada! ID: {res.json().get('id')}")
        else:
            st.warning("Preencha todos os campos.")

with col2:
    st.header("🔍 Consulta Inteligente (RAG)")
    pergunta = st.text_input("O que deseja analisar nos candidatos?")
    
    if pergunta:
        with st.spinner("IA processando na RAM..."):
            # Chama o endpoint de IA que criamos no seu FastAPI
            response = requests.get(f"http://localhost:8080/pergunta_ia?q={pergunta}")
            if response.status_code == 200:
                st.write("### Análise da Indústria 4.0:")
                st.info(response.json().get("resposta"))
            else:
                st.error("Erro ao conectar com o motor de busca.")
# %%
