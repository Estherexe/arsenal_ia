from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import uvicorn
import asyncio

from core.engine import ArsenalEngine
from memory.retrieval import RetrievalEngine
from utils.logger import logger
from utils.system_monitor import SysMonitor

# --- Modelos de Dados (Esquema Tático) ---
class QueryRequest(BaseModel):
    prompt: str
    system_prompt: Optional[str] = "Você é a Arsenal IA, eficiente e direta."
    use_rag: bool = True

class QueryResponse(BaseModel):
    response: str
    status: str = "success"

# --- Inicialização do Servidor ---
app = FastAPI(title="Arsenal IA - API Gateway", version="3.0")
monitor = SysMonitor()

# Carregamento global do motor para evitar re-load em cada request
# Nota: Em produção, usaríamos um evento de startup
engine = ArsenalEngine(model_path="models/modelo_otimizado_Q4_K_M.gguf")
retriever = RetrievalEngine()

@app.on_event("startup")
async def startup_event():
    logger.info("Iniciando motor da API...")
    engine.load_model()
    logger.success("API pronta para receber conexões.")

# --- Endpoints ---

@app.get("/health")
async def health_check():
    """Verifica a saúde do sistema e recursos de hardware."""
    stats = monitor.get_stats()
    return {
        "status": "online",
        "hardware": stats
    }

@app.post("/chat", response_model=QueryResponse)
async def chat_endpoint(request: QueryRequest):
    """Processa uma ordem e retorna a resposta da IA com suporte a RAG."""
    try:
        context = ""
        if request.use_rag:
            # Recupera contexto da memória de longo prazo
            context = retriever.get_context(request.prompt)
        
        # Formata o prompt com o contexto recuperado
        full_prompt = retriever.format_prompt_with_context(request.prompt, context)
        
        # Executa a inferência assíncrona
        response_text = await engine.chat_async(full_prompt, system_prompt=request.system_prompt)
        
        return QueryResponse(response=response_text)
    
    except Exception as e:
        logger.error(f"Erro no processamento da API: {e}")
        raise HTTPException(status_code=500, detail=str(e))

def start_server(host="0.0.0.0", port=8000):
    """Lança o servidor no host e porta especificados."""
    logger.info(f"Lançando servidor em http://{host}:{port}")
    uvicorn.run(app, host=host, port=port, log_level="info")

if __name__ == "__main__":
    start_server()