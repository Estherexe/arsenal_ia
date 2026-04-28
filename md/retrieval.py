from sentence_transformers import SentenceTransformer
from memory.vector_store import VectorInterface
from utils.logger import logger

class RetrievalEngine:
    """O sistema de busca tática: localiza informações na memória de longo prazo."""

    def __init__(self, model_name='all-MiniLM-L6-v2'):
        # Usamos o mesmo modelo do Ingestor para que os vetores "falem a mesma língua"
        logger.info("Sincronizando rastreador semântico...")
        self.model = SentenceTransformer(model_name)
        self.vector_store = VectorInterface()

    def get_context(self, user_query, top_k=3):
        """
        Transforma a pergunta do usuário em vetor e busca os fragmentos 
        mais importantes na memória.
        """
        try:
            # 1. Converte a pergunta em um vetor numérico
            query_vector = self.model.encode([user_query])
            
            # 2. Busca os textos mais próximos no FAISS
            relevant_chunks = self.vector_store.search(query_vector, top_k=top_k)
            
            if not relevant_chunks:
                logger.warning("Nenhuma informação relevante encontrada no arsenal.")
                return ""

            # 3. Formata os fragmentos encontrados para serem entregues à IA
            context = "\n---\n".join(relevant_chunks)
            logger.success(f"Recuperados {len(relevant_chunks)} fragmentos de contexto para análise.")
            
            return context

        except Exception as e:
            logger.error(f"Falha na recuperação de contexto: {e}")
            return ""

    def format_prompt_with_context(self, user_query, context):
        """Cria o prompt final injetando o conhecimento recuperado."""
        if not context:
            return user_query
            
        full_prompt = (
            "Utilize as informações abaixo extraídas do arsenal de dados para responder à pergunta.\n"
            "Se a informação não estiver presente, responda com base no seu conhecimento técnico.\n\n"
            f"### CONTEXTO TÁTICO:\n{context}\n\n"
            f"### PERGUNTA DO USUÁRIO:\n{user_query}"
        )
        return full_prompt