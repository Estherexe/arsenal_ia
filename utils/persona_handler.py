# utils/persona_handler.py
import os

def carregar_instrucoes_persona(nome_persona):
    """
    Lê o arquivo .md da persona e retorna o conteúdo formatado 
    para o System Prompt da IA.
    """
    caminho = f"data/personas/{nome_persona}.md"
    
    if not os.path.exists(caminho):
        return None
        
    with open(caminho, "r", encoding="utf-8") as f:
        conteúdo = f.read()
        
    # Aqui poderíamos fazer um parser complexo, mas por enquanto, 
    # passaremos o arquivo inteiro como instrução de sistema.
    return conteúdo