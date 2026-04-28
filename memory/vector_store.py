import os
import uuid
import chromadb
from chromadb.utils import embedding_functions
from typing import Optional, Dict

class VectorInterface:
    def __init__(self, db_path: str = "data/vector_db"):
        os.makedirs(db_path, exist_ok=True)
        self.client = chromadb.PersistentClient(path=db_path)
        self.embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name="all-MiniLM-L6-v2"
        )

class TacticalMemory(VectorInterface):
    def __init__(self, db_path: str = "data/vector_db"):
        super().__init__(db_path)
        self.collection = self.client.get_or_create_collection(
            name="doutrina_tatica",
            embedding_function=self.embedding_fn
        )

    def buscar_contexto(self, query: str, top_k: int = 3) -> str:
        results = self.collection.query(query_texts=[query], n_results=top_k)
        if results and results.get('documents') and results['documents'][0]:
            return "\n\n".join(results['documents'][0])
        return "Nenhum contexto encontrado na doutrina."

    def adicionar_documento(self, texto: str, metadata: Optional[Dict] = None):
        self.collection.add(
            ids=[str(uuid.uuid4())],
            documents=[texto],
            metadatas=[metadata or {}]
        )

    def buscar_contexto(self, query: str, top_k: int = 3) -> str:
        results = self.collection.query(query_texts=[query], n_results=top_k)
        if results and results.get('documents') and results['documents'][0]:
            # Filtra resultados que são arquivos de persona
            docs_filtrados = []
            for doc in results['documents'][0]:
                # Ignora documentos que contêm metadados de persona
                if "## METADADOS" not in doc and "## IDENTIDADE" not in doc:
                    docs_filtrados.append(doc)
            
            if docs_filtrados:
                return "\n\n".join(docs_filtrados)
        
        return "Nenhum contexto encontrado na doutrina."
