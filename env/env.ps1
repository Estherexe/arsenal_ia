@"
# Configuração do Arsenal IA
MODEL_PATH=models/model.gguf
DEFAULT_PERSONA=viviane
CONTEXT_SIZE=2048
MAX_TOKENS=512
TEMPERATURE=0.7
TOP_P=0.9
THREADS=4
"@ | Out-File -FilePath .env -Encoding UTF8