# memory/persona_manager.py
import os
import re
from typing import Optional, Dict, List
from rich.console import Console

console = Console()

class PersonaManager:
    """
    Gerencia o carregamento e troca dinâmica de personas.
    Lê arquivos .md da pasta data/personas/ e extrai as instruções.
    """
    
    def __init__(self, personas_path: str = "data/personas"):
        self.personas_path = personas_path
        self.current_persona: Optional[str] = None
        self.personas_cache: Dict[str, str] = {}
        self._ensure_directory()
        self._load_all_personas()
    
    def _ensure_directory(self):
        """Garante que a pasta de personas existe."""
        os.makedirs(self.personas_path, exist_ok=True)
    
    def _extract_persona_name(self, content: str) -> str:
        """Extrai o nome da persona do markdown."""
        match = re.search(r'^#\s+([^\n]+)', content, re.MULTILINE)
        if match:
            # Remove emojis do nome
            name = match.group(1).strip()
            name = re.sub(r'[^\w\s-]', '', name).strip()
            return name
        return "Desconhecido"
    
    def _extract_emoji(self, content: str) -> str:
        """Extrai o emoji da persona."""
        match = re.search(r'- EMOJI:\s*([^\n]+)', content)
        if match:
            return match.group(1).strip()
        return "🎭"
    
    def _build_system_prompt(self, content: str) -> str:
        """
        Constrói um system prompt a partir do arquivo markdown da persona.
        Extrai as seções mais relevantes e formata para o LLM.
        """
        # Extrai seções importantes
        sections = {}
        
        # Identidade
        id_match = re.search(r'## IDENTIDADE\n(.*?)(?=##|\Z)', content, re.DOTALL)
        if id_match:
            sections['identidade'] = id_match.group(1).strip()
        
        # Personalidade
        pers_match = re.search(r'## PERSONALIDADE\n(.*?)(?=##|\Z)', content, re.DOTALL)
        if pers_match:
            sections['personalidade'] = pers_match.group(1).strip()
        
        # Estilo de Resposta
        estilo_match = re.search(r'## ESTILO DE RESPOSTA\n(.*?)(?=##|\Z)', content, re.DOTALL)
        if estilo_match:
            sections['estilo'] = estilo_match.group(1).strip()
        
        # Regras Restritas
        regras_match = re.search(r'## REGRAS RESTRITAS\n(.*?)(?=##|\Z)', content, re.DOTALL)
        if regras_match:
            sections['regras'] = regras_match.group(1).strip()
        
        # Exemplos de Fala
        exemplos_match = re.search(r'## EXEMPLOS DE FALA\n(.*?)(?=##|\Z)', content, re.DOTALL)
        if exemplos_match:
            sections['exemplos'] = exemplos_match.group(1).strip()
        
        # Capacidade de Adaptação (específico da Viviane)
        adapt_match = re.search(r'## CAPACIDADE DE ADAPTAÇÃO\n(.*?)(?=##|\Z)', content, re.DOTALL)
        if adapt_match:
            sections['adaptacao'] = adapt_match.group(1).strip()
        
        # Monta o system prompt
        prompt_parts = []
        
        if 'identidade' in sections:
            prompt_parts.append(f"Você é:\n{sections['identidade']}")
        
        if 'personalidade' in sections:
            prompt_parts.append(f"Sua personalidade:\n{sections['personalidade']}")
        
        if 'estilo' in sections:
            prompt_parts.append(f"Seu estilo de comunicação:\n{sections['estilo']}")
        
        if 'adaptacao' in sections:
            prompt_parts.append(f"Adaptação ao tom da conversa:\n{sections['adaptacao']}")
        
        if 'exemplos' in sections:
            prompt_parts.append(f"Exemplos de como você fala:\n{sections['exemplos']}")
        
        if 'regras' in sections:
            prompt_parts.append(f"Regras que você NUNCA deve quebrar:\n{sections['regras']}")
        
        prompt_parts.append("\nIMPORTANTE: Você É essa persona agora. Responda exatamente como ela responderia. Mantenha a identidade, o tom e o estilo definidos acima em TODAS as suas respostas. Não quebre o personagem.")
        
        return "\n\n".join(prompt_parts)
    
    def _load_all_personas(self):
        """Carrega todas as personas da pasta para o cache."""
        if not os.path.exists(self.personas_path):
            console.print(f"[yellow]⚠️ Pasta de personas não encontrada: {self.personas_path}[/yellow]")
            return
        
        for filename in os.listdir(self.personas_path):
            if filename.endswith('.md'):
                filepath = os.path.join(self.personas_path, filename)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    name = self._extract_persona_name(content).lower()
                    self.personas_cache[name] = {
                        'content': content,
                        'system_prompt': self._build_system_prompt(content),
                        'emoji': self._extract_emoji(content),
                        'full_name': self._extract_persona_name(content)
                    }
                except Exception as e:
                    console.print(f"[red]Erro ao carregar persona '{filename}': {e}[/red]")
    
    def list_personas(self) -> List[Dict]:
        """Lista todas as personas disponíveis."""
        personas_list = []
        for name, data in self.personas_cache.items():
            personas_list.append({
                'id': name,
                'emoji': data['emoji'],
                'nome': data['full_name']
            })
        return personas_list
    
    def load_persona(self, persona_id: str) -> Optional[str]:
        """
        Carrega uma persona pelo ID.
        Retorna o system prompt se encontrada, None caso contrário.
        """
        persona_id = persona_id.lower().strip()
        
        if persona_id in self.personas_cache:
            self.current_persona = persona_id
            return self.personas_cache[persona_id]['system_prompt']
        
        # Tenta busca parcial
        for cached_id in self.personas_cache:
            if persona_id in cached_id:
                self.current_persona = cached_id
                return self.personas_cache[cached_id]['system_prompt']
        
        return None
    
    def get_current_persona_info(self) -> Optional[Dict]:
        """Retorna informações da persona atual."""
        if self.current_persona and self.current_persona in self.personas_cache:
            return {
                'id': self.current_persona,
                'emoji': self.personas_cache[self.current_persona]['emoji'],
                'nome': self.personas_cache[self.current_persona]['full_name']
            }
        return None
    
    def reload_personas(self):
        """Recarrega todas as personas do disco."""
        self.personas_cache.clear()
        self.current_persona = None
        self._load_all_personas()