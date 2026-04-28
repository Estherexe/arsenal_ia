import os
from llama_cpp import Llama
from memory.vector_store import TacticalMemory


class ArsenalEngine:
    def __init__(self, model_path="models/model.gguf"):
        self.model_path = model_path
        self.llm = None
        self.memory = TacticalMemory()
        self.system_prompt = ""
        self._load_model()

    def _load_model(self):
        if os.path.exists(self.model_path):
            try:
                print(f"[ENGINE] Carregando modelo: {self.model_path}...")
                self.llm = Llama(
                    model_path=self.model_path,
                    n_ctx=2048,
                    n_threads=4,
                    verbose=False
                )
                print("[ENGINE] Modelo carregado com sucesso!")
            except Exception as e:
                print(f"[ENGINE] Erro ao carregar modelo: {e}")
                print("[ENGINE] Operando em modo offline")
                self.llm = None
        else:
            print(f"[ENGINE] Modelo nao encontrado em: {self.model_path}")
            print("[ENGINE] Operando em modo offline")

    def definir_persona(self, instrucoes_persona, nome_persona="Persona"):
        self.system_prompt = instrucoes_persona
        print(f"[ENGINE] Persona definida: {nome_persona}")

    def set_system_prompt(self, prompt):
        self.definir_persona(prompt)

    def consultar_e_responder(self, user_input):
        contexto_externo = self.memory.buscar_contexto(user_input)
        if "## METADADOS" in contexto_externo or "## IDENTIDADE" in contexto_externo:
            contexto_externo = ""
        if not self.llm:
            return f"[MODO OFFLINE]\n\nContexto:\n{contexto_externo}"
        if self.system_prompt:
            prompt = f"<|system|>\n{self.system_prompt}\n\n"
            if contexto_externo:
                prompt += f"Conhecimento adicional relevante:\n{contexto_externo}\n"
            prompt += "<|end|>\n"
        else:
            prompt = "<|system|>\nVoce e um assistente util.<|end|>\n"
        prompt += f"<|user|>\n{user_input}<|end|>\n<|assistant|>"
        try:
            output = self.llm(prompt, max_tokens=512, temperature=0.7, top_p=0.9, stop=["<|user|>", "<|system|>"])
            return output["choices"][0]["text"].strip()
        except Exception as e:
            return f"[ERRO] {e}"

    def consultar_doutrina(self, pergunta):
        return self.consultar_e_responder(pergunta)