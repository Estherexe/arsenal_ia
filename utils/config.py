import os
from pathlib import Path
from dotenv import load_dotenv

# Carrega as variáveis do arquivo .env se ele existir
load_dotenv()

class Settings:
    """Configurações Globais do Arsenal IA."""
    
    # --- Caminhos de Diretório (Baseados na raiz do projeto) ---
    BASE_DIR = Path(__file__).resolve().parent.parent
    
    MODELS_DIR = os.getenv("MODELS_DIR", os.path.join(BASE_DIR, "models"))
    DATA_DIR = os.getenv("DATA_DIR", os.path.join(BASE_DIR, "data"))
    KNOWLEDGE_BASE_DIR = os.path.join(DATA_DIR, "knowledge_base")
    LOGS_DIR = os.path.join(BASE_DIR, "logs")
    
    # Criar diretórios automaticamente se não existirem
    for dist in [MODELS_DIR, DATA_DIR, KNOWLEDGE_BASE_DIR, LOGS_DIR]:
        os.makedirs(dist, exist_ok=True)

    # --- Configurações do Modelo (O Hangar) ---
    # Altere o nome do arquivo aqui para trocar de IA globalmente
    DEFAULT_MODEL_NAME = os.getenv("MODEL_NAME", "modelo_otimizado_Q4_K_M.gguf")
    MODEL_PATH = os.path.join(MODELS_DIR, DEFAULT_MODEL_NAME)
    
    CONTEXT_WINDOW = int(os.getenv("CONTEXT_WINDOW", 2048))
    THREADS = int(os.getenv("THREADS", 4)) # Ajuste conforme os núcleos do seu CPU

    # --- Configurações de Memória (RAG) ---
    VECTOR_INDEX_PATH = os.path.join(DATA_DIR, "vector_index.faiss")
    EMBEDDING_MODEL = "all-MiniLM-L6-v2" # Modelo leve para Termux/Localhost
    TOP_K_RESULTS = 3 # Quantos fragmentos de memória recuperar por vez

    # --- Configurações do Servidor API ---
    API_HOST = "0.0.0.0"
    API_PORT = 8000

# Instância única para ser importada
settings = Settings()