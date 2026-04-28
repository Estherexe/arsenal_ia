import sys
import os
from loguru import logger

def setup_logger():
    """Configura o sistema de logs coloridos e persistentes."""
    
    # Remove a configuração padrão para customizarmos
    logger.remove()

    # 1. Log no Console (Visual tático)
    # Formato: Hora | Nível (Cores) | Mensagem
    logger.add(
        sys.stderr, 
        format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{message}</cyan>",
        colorize=True,
        level="DEBUG"
    )

    # 2. Log em Arquivo (Caixa preta do sistema)
    # Salva em logs/arsenal.log, rotaciona quando chegar a 10MB e mantém por 10 dias
    log_path = os.path.join("logs", "arsenal.log")
    os.makedirs("logs", exist_ok=True)
    
    logger.add(
        log_path,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}",
        level="INFO",
        rotation="10 MB",
        retention="10 days",
        compression="zip"
    )

    return logger

# Inicializa o logger para ser importado por outros módulos
logger = setup_logger()