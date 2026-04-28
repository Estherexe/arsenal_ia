import streamlit as st
import os
import pandas as pd
from core.engine import ArsenalEngine
from memory.retrieval import RetrievalEngine
from memory.ingestion import DataIngestor
from utils.system_monitor import SysMonitor
from utils.logger import logger

class WebDashboard:
    """Modo Tático: Interface visual leve para controle e monitoramento."""

    def __init__(self):
        st.set_page_config(page_title="Arsenal IA - Dashboard", page_icon="🛡️", layout="wide")
        self.monitor = SysMonitor()
        
        # Inicializa o motor apenas uma vez para não estourar a RAM
        if 'engine' not in st.session_state:
            model_path = os.path.join("models", "modelo_otimizado_Q4_K_M.gguf")
            st.session_state.engine = ArsenalEngine(model_path=model_path)
            st.session_state.engine.load_model()
            st.session_state.retriever = RetrievalEngine()
            st.session_state.ingestor = DataIngestor()

    def render_sidebar(self):
        """Painel lateral de monitoramento de hardware."""
        with st.sidebar:
            st.title("🛡️ Monitor de Recursos")
            stats = self.monitor.get_stats()
            
            # Barras de progresso para CPU e RAM
            st.subheader("Uso de Hardware")
            st.progress(stats.get('cpu', 0) / 100, text=f"CPU: {stats.get('cpu')}%")
            st.progress(stats.get('ram', 0) / 100, text=f"RAM: {stats.get('ram')}%")
            
            st.divider()
            st.info("Status: Sistema Operacional Ativo")

    def render_chat(self):
        """Área central de combate (Chat com RAG)."""
        st.header("💬 Interface de Comunicação")
        
        if "messages" not in st.session_state:
            st.session_state.messages = []

        # Exibe o histórico de mensagens
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        if prompt := st.chat_input("Envie sua ordem, Yuui..."):
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)

            with st.chat_message("assistant"):
                # 1. Recuperação de contexto
                with st.spinner("Consultando arsenal de dados..."):
                    context = st.session_state.retriever.get_context(prompt)
                    full_prompt = st.session_state.retriever.format_prompt_with_context(prompt, context)
                
                # 2. Resposta da IA
                with st.spinner("Gerando resposta estratégica..."):
                    import asyncio
                    response = asyncio.run(st.session_state.engine.chat_async(full_prompt))
                    st.markdown(response)
                    
            st.session_state.messages.append({"role": "assistant", "content": response})

    def render_knowledge_manager(self):
        """Gerenciador de arquivos para a base de dados."""
        st.header("📚 Hangar de Conhecimento")
        uploaded_files = st.file_uploader("Upload de manuais (.txt, .md)", accept_multiple_files=True)
        
        if st.button("🚀 Injetar na Memória"):
            if uploaded_files:
                for uploaded_file in uploaded_files:
                    # Salva o arquivo temporariamente para o ingestor ler
                    save_path = os.path.join("data/knowledge_base", uploaded_file.name)
                    with open(save_path, "wb") as f:
                        f.write(uploaded_file.getbuffer())
                    
                    st.session_state.ingestor.process_file(save_path)
                st.success("Dados integrados ao arsenal com sucesso!")
            else:
                st.warning("Nenhum arquivo selecionado.")

    def run(self):
        self.render_sidebar()
        
        tab1, tab2 = st.tabs(["🎮 Operação", "🛠️ Gerenciamento"])
        
        with tab1:
            self.render_chat()
        
        with tab2:
            self.render_knowledge_manager()

if __name__ == "__main__":
    app = WebDashboard()
    app.run()