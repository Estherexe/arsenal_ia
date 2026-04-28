# test_memory.py
import os
import chromadb
from rich import print

# Garante que o diretório existe
db_path = "./data/vector_db"
os.makedirs(db_path, exist_ok=True)

try:
    client = chromadb.PersistentClient(path=db_path)
    collection = client.get_or_create_collection(name="arsenal_knowledge")

    print("[bold green]✨ Memória Vetorial Ativa![/bold green]")
    print(f"Coleção '[bold cyan]{collection.name}[/bold cyan]' pronta para o marco ambicioso, Yuui.")
except Exception as e:
    print(f"[bold red]Erro ao ativar memória: {e}[/bold red]")