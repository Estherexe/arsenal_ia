import os
from llama_cpp import Llama
from memory.vector_store import TacticalMemory


class ArsenalEngine:
    def __init__(self, model_path="models/model.gguf"):
        self.model_path = model_path
        self.llm = None
        self.memory = TacticalMemory()
        self.system_prompt = ""
        self.history = []  # Histórico da conversa (últimos turnos)
        self.max_history = 6  # Mantém apenas 6 turnos (3 pares)
        self._load_model()

    def _load_model(self):
        if os.path.exists(self.model_path):
            try:
                print(f"[ENGINE] Carregando modelo: {self.model_path}...")
                self.llm = Llama(
                    model_path=self.model_path,
                    n_ctx=1024,          # Otimizado para i3
                    n_threads=4,         # Threads para i3
                    n_batch=256,         # Batch menor = resposta mais rápida
                    use_mlock=True,      # Mantém na RAM
                    verbose=False
                )
                print("[ENGINE] ✅ Modelo carregado!")
                print(f"[ENGINE] KV Cache: {self.llm.n_ctx()} tokens disponíveis")
            except Exception as e:
                print(f"[ENGINE] ⚠️ Erro: {e}")
                self.llm = None
        else:
            print(f"[ENGINE] ⚠️ Modelo não encontrado: {self.model_path}")

    def definir_persona(self, instrucoes_persona, nome_persona="Persona"):
        self.system_prompt = instrucoes_persona
        self.history = []  # Limpa histórico ao trocar persona
        print(f"[ENGINE] 🎭 Persona: {nome_persona}")

    def set_system_prompt(self, prompt):
        self.definir_persona(prompt)

    def _construir_contexto_historico(self):
        """Retorna apenas os últimos turnos, evitando estouro de contexto."""
        if not self.history:
            return ""
        
        # Pega apenas os últimos turnos
        recente = self.history[-self.max_history:]
        contexto = ""
        for msg in recente:
            if msg["role"] == "user":
                contexto += f"<|user|>\n{msg['content']}<|end|>\n"
            else:
                contexto += f"<|assistant|>\n{msg['content']}<|end|>\n"
        return contexto

    def consultar_e_responder(self, user_input):
        # 1. Busca contexto EXTERNO (apenas conhecimento, NÃO a persona)
        contexto_externo = self.memory.buscar_contexto(user_input)
        
        # Filtra LIXO: ignora se for metadados de persona
        if len(contexto_externo) > 2000 or "## METADADOS" in contexto_externo:
            contexto_externo = ""

        if not self.llm:
            return f"[MODO OFFLINE]\nContexto: {contexto_externo}"

        # 2. Adiciona input ao histórico
        self.history.append({"role": "user", "content": user_input})

        # 3. Monta o prompt OTIMIZADO
        # System prompt (persona) + contexto histórico curto + conhecimento externo
        prompt = f"<|system|>\n{self.system_prompt}<|end|>\n"
        
        # Adiciona contexto histórico (últimos turnos)
        prompt += self._construir_contexto_historico()
        
        # Adiciona conhecimento externo relevante (se houver)
        if contexto_externo:
            prompt += f"<|user|>\n[Informação relevante da base de conhecimento: {contexto_externo}]<|end|>\n"
        
        # Input atual
        prompt += f"<|user|>\n{user_input}<|end|>\n<|assistant|>"

        # 4. Gera resposta
        try:
            output = self.llm(
                prompt,
                max_tokens=512,
                temperature=0.8,    # Mais criatividade
                top_p=0.95,          # Mais diversidade
                top_k=50,            # Evita repetições
                repeat_penalty=1.1,  # Penaliza repetição
                stop=["<|user|>", "<|system|>"]
            )
            resposta = output["choices"][0]["text"].strip()
            
            # Adiciona resposta ao histórico
            self.history.append({"role": "assistant", "content": resposta})
            
            # Mantém histórico limitado
            if len(self.history) > self.max_history * 2:
                self.history = self.history[-self.max_history * 2:]
            
            return resposta
        except Exception as e:
            return f"[ERRO] {e}"

    def consultar_doutrina(self, pergunta):
        return self.consultar_e_responder(pergunta)