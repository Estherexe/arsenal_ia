import os
import uuid
import chromadb
from chromadb.utils import embedding_functions
from rich import print

class DocumentIngestor:
    def __init__(self, docs_path="data/knowledge_base", db_path="data/vector_db"):
        self.docs_path = docs_path
        os.makedirs(db_path, exist_ok=True)
        self.client = chromadb.PersistentClient(path=db_path)
        self.embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name="all-MiniLM-L6-v2"
        )
        self.collection = self.client.get_or_create_collection(
            name="doutrina_tatica",
            embedding_function=self.embedding_fn
        )

    def ingest_directory(self):
        if not os.path.exists(self.docs_path):
            print(f"[bold red]Erro: Pasta {self.docs_path} não encontrada![/bold red]")
            return

        for file in os.listdir(self.docs_path):
            if file.endswith(".md"):
                with open(os.path.join(self.docs_path, file), 'r', encoding='utf-8') as f:
                    text = f.read()
                    self.collection.add(
                        ids=[str(uuid.uuid4())],
                        documents=[text]
                    )
        print("[bold green]✅ Doutrina integrada à memória com sucesso![/bold green]")
