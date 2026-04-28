import os
import subprocess
from utils.logger import logger

class ArsenalQuantizer:
    """Classe responsável por comprimir modelos para eficiência máxima."""

    def __init__(self, output_dir="models/"):
        self.output_dir = output_dir
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def convert_to_gguf(self, input_path: str, model_name: str):
        """
        Converte modelos (ex: Safetensors/PyTorch) para o formato GGUF.
        Requer o script 'convert.py' do llama.cpp instalado no ambiente.
        """
        output_path = os.path.join(self.output_dir, f"{model_name}.gguf")
        
        logger.info(f"Iniciando conversão tática: {input_path} -> {output_path}")
        
        # Comando para chamar o script de conversão do llama.cpp
        # Nota: Assume-se que o repositório llama.cpp está clonado ou instalado
        cmd = [
            "python3", "convert.py", 
            input_path, 
            "--outfile", output_path
        ]

        try:
            subprocess.run(cmd, check=True)
            logger.success(f"Conversão concluída: {output_path}")
            return output_path
        except Exception as e:
            logger.error(f"Falha na conversão de munição: {e}")
            return None

    def quantize_model(self, input_gguf: str, method="Q4_K_M"):
        """
        Aplica a quantização pesada em um arquivo GGUF existente.
        Métodos sugeridos: Q4_K_M (Equilibrado), Q5_K_M (Forte), Q8_0 (Pesado).
        """
        output_path = input_gguf.replace(".gguf", f"_{method}.gguf")
        
        logger.info(f"Aplicando compressão {method} em {input_gguf}...")
        
        # Chama o binário 'quantize' do llama.cpp
        cmd = [
            "./quantize", 
            input_gguf, 
            output_path, 
            method
        ]

        try:
            subprocess.run(cmd, check=True)
            logger.success(f"Modelo quantizado e pronto para o arsenal: {output_path}")
            # Opcional: Remover o arquivo original não quantizado para poupar espaço
            # os.remove(input_gguf) 
            return output_path
        except Exception as e:
            logger.error(f"Erro crítico na compressão: {e}")
            return None

    def get_compression_stats(self, original_path, quant_path):
        """Compara o tamanho dos arquivos para validar a eficiência."""
        size_orig = os.path.getsize(original_path) / (1024 * 1024 * 1024)
        size_quant = os.path.getsize(quant_path) / (1024 * 1024 * 1024)
        
        reduction = (1 - (size_quant / size_orig)) * 100
        logger.info(f"Estatísticas de Combate: {reduction:.2f}% de redução de peso!")
        return reduction