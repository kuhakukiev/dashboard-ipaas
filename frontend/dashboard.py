import streamlit as st
import requests
import plotly.graph_objects as go
import json
import pandas as pd

st.set_page_config(page_title="Dashboard Interativo", layout="wide")

API_BASE_URL = "http://localhost:8000"

st.title("🚀 Dashboard Interativo com IA")
st.markdown("Visualize dados de múltiplas fontes com comandos de texto")

# Sidebar para configurações
with st.sidebar:
    st.header("⚙️ Configurações")
    data_source = st.selectbox(
        "Fonte de Dados",
        ["PostgreSQL", "Google Sheets", "API Externa", "Excel Online"]
    )
    
    if st.button("🔄 Atualizar Dados"):
        st.session_state.data_updated = True

# Área principal
col1, col2 = st.columns([1, 2])

with col1:
    st.subheader("💬 Comandos para IA")
    
    user_prompt = st.text_area(
        "Digite seu comando:",
        placeholder="Ex: Crie um gráfico de barras mostrando vendas por região",
        height=100
    )
    
    if st.button("🎯 Gerar Visualização", type="primary"):
        if user_prompt and 'current_data' in st.session_state:
            with st.spinner("Processando com IA..."):
                try:
                    response = requests.post(
                        f"{API_BASE_URL}/ask_ai",
                        json={
                            "prompt": user_prompt,
                            "data": st.session_state.current_data
                        }
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        if result["status"] == "success":
                            st.session_state.chart_data = result["chart"]
                            st.session_state.generated_code = result["code"]
                            st.success("✅ Visualização gerada!")
                        else:
                            st.error(f"❌ Erro: {result.get('message', 'Erro desconhecido')}")
                    else:
                        st.error("❌ Erro na comunicação com a API")
                        
                except Exception as e:
                    st.error(f"❌ Erro: {str(e)}")
        else:
            st.warning("⚠️ Carregue dados primeiro ou digite um comando")

with col2:
    st.subheader("📊 Visualização")
    
    # Dados de exemplo para demonstração
    if 'current_data' not in st.session_state:
        sample_data = [
            {"regiao": "Norte", "vendas": 1200, "mes": "Janeiro"},
            {"regiao": "Sul", "vendas": 1500, "mes": "Janeiro"},
            {"regiao": "Leste", "vendas": 1100, "mes": "Janeiro"},
            {"regiao": "Oeste", "vendas": 1300, "mes": "Janeiro"},
            {"regiao": "Norte", "vendas": 1400, "mes": "Fevereiro"},
            {"regiao": "Sul", "vendas": 1600, "mes": "Fevereiro"},
        ]
        st.session_state.current_data = sample_data
        st.info("📝 Usando dados de exemplo. Configure o n8n para dados reais.")
    
    # Exibir gráfico gerado pela IA
    if 'chart_data' in st.session_state:
        fig = go.Figure(json.loads(st.session_state.chart_data))
        st.plotly_chart(fig, use_container_width=True)
        
        # Mostrar código gerado
        with st.expander("🔍 Ver código gerado"):
            st.code(st.session_state.generated_code, language="python")
    
    # Prévia dos dados
    st.subheader("📋 Dados Atuais")
    df = pd.DataFrame(st.session_state.current_data)
    st.dataframe(df, use_container_width=True)

# Footer
st.markdown("---")
st.markdown("💡 **Dica:** Use comandos como 'gráfico de pizza', 'linha temporal', 'comparação por categoria'")