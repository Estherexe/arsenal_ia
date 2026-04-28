import os
from llama_cpp import Llama
from utils.logger import logger

class ModelFactory:
    """Fábrica responsável por identificar e preparar os modelos do Hangar."""
    
    @staticmethod
    def get_model(model_name: str, n_ctx: int = 2048):
        # Caminho absoluto para o hangar de modelos
        base_path = os.path.join(os.getcwd(), "models")
        model_path = os.path.join(base_path, model_name)

        if not os.path.exists(model_path):
            logger.error(f"Alvo não encontrado no hangar: {model_path}")
            return None

        # Identificação por extensão
        if model_path.endswith(".gguf"):
            return ModelFactory._load_gguf(model_path, n_ctx)
        elif model_path.endswith(".onnx"):
            return ModelFactory._load_onnx(model_path)
        else:
            logger.warning(f"Tipo de munição desconhecida: {model_name}")
            return None

    @staticmethod
    def _load_gguf(path, n_ctx):
        """Carregamento otimizado para GGUF (Llama-cpp)."""
        try:
            logger.info(f"Iniciando ignição GGUF: {os.path.basename(path)}")
            return Llama(
                model_path=path,
                n_ctx=n_ctx,
                n_gpu_layers=0,  # Mude para > 0 se tiver GPU dedicada (NVIDIA)
                verbose=False
            )
        except Exception as e:
            logger.critical(f"Falha crítica ao carregar GGUF: {e}")
            return None

    @staticmethod
    def _load_onnx(path):
        """Placeholder para carregamento ONNX (Focado em CPU/Mobile)."""
        logger.info("Preparando motor ONNX (Experimental)...")
        # Aqui integrariamos com onnxruntime se necessário
        return None

    @staticmethod
    def list_hangar():
        """Lista todos os modelos disponíveis no diretório models/."""
        base_path = os.path.join(os.getcwd(), "models")
        modelos = [f for f in os.listdir(base_path) if not f.startswith('.')]
        logger.info(f"Modelos detectados no arsenal: {modelos}")
        return modelos