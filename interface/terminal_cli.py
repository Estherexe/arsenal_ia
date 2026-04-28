# interface/terminal_cli.py
import os
import sys
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.table import Table
from rich.markdown import Markdown
from datetime import datetime

# Adiciona o diretório raiz ao path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.engine import ArsenalEngine
from memory.vector_store import TacticalMemory
from memory.persona_manager import PersonaManager

console = Console()

class TacticalCLI:
    def __init__(self):
        self.engine = None
        self.memory = TacticalMemory()
        self.persona_manager = PersonaManager()
        self.history = []  # Histórico da conversa
        self._banner()
        self.load_engine()
        self._load_default_persona()
    
    def _banner(self):
        """Exibe o banner de inicialização."""
        banner = """
╔══════════════════════════════════════════════╗
║          ⚔️  ARSENAL IA - TERMINAL DE COMANDO  ⚔️        ║
║     Sistema Tático com Personas Adaptativas      ║
║              v0.2.0 - "Fase Persona"              ║
╚══════════════════════════════════════════════╝
        """
        console.print(banner, style="bold cyan")
    
    def load_engine(self):
        """Tenta carregar o motor Llama."""
        model_path = os.getenv("MODEL_PATH", "models/model.gguf")
        if os.path.exists(model_path):
            with console.status("[bold yellow]Carregando motor tático...[/bold yellow]"):
                self.engine = ArsenalEngine(model_path=model_path)
        else:
            console.print(f"[bold red]⚠️ Motor não encontrado em {model_path}.[/bold red]")
            console.print("[yellow]   Operando em modo 'Somente Memória'.[/yellow]")
    
    def _load_default_persona(self):
        """Carrega a persona padrão (Viviane) se disponível."""
        default = os.getenv("DEFAULT_PERSONA", "viviane")
        prompt = self.persona_manager.load_persona(default)
        if prompt and self.engine and hasattr(self.engine, 'set_system_prompt'):
            self.engine.set_system_prompt(prompt)
    
    def show_status(self):
        """Exibe o status do sistema em uma tabela."""
        table = Table(title="📊 STATUS DO ARSENAL")
        table.add_column("Componente", style="cyan", no_wrap=True)
        table.add_column("Status", style="green")
        table.add_column("Detalhes", style="dim")

        # Engine
        if self.engine and hasattr(self.engine, 'llm') and self.engine.llm:
            engine_status = "[green]✅ Online[/green]"
            engine_details = "Llama carregado"
        else:
            engine_status = "[yellow]⚠️ Offline[/yellow]"
            engine_details = "Apenas memória"
        table.add_row("Motor Llama", engine_status, engine_details)

        # Memória Vetorial
        memory_status = "[green]✅ Online[/green]" if self.memory else "[red]❌ Offline[/red]"
        table.add_row("Memória Vetorial", memory_status, "ChromaDB ativo")

        # Persona
        persona_info = self.persona_manager.get_current_persona_info()
        if persona_info:
            persona_status = "[green]✅ Ativa[/green]"
            persona_details = f"{persona_info['emoji']} {persona_info['nome']}"
        else:
            persona_status = "[yellow]⚠️ Nenhuma[/yellow]"
            persona_details = "Persona não carregada"
        table.add_row("Persona Atual", persona_status, persona_details)

        # Histórico
        hist_status = "[dim]📝[/dim]"
        hist_details = f"{len(self.history)} mensagens"
        table.add_row("Histórico", hist_status, hist_details)

        console.print(table)
    
    def carregar_persona(self, nome: str):
        """Carrega uma persona pelo nome."""
        system_prompt = self.persona_manager.load_persona(nome)
        
        if system_prompt:
            if self.engine and hasattr(self.engine, 'set_system_prompt'):
                self.engine.set_system_prompt(system_prompt)
            
            persona_info = self.persona_manager.get_current_persona_info()
            console.print(f"\n[bold green]{persona_info['emoji']} Persona '{persona_info['nome']}' carregada com sucesso![/bold green]")
            
            # Mostra uma prévia da identidade
            preview = system_prompt.split('\n')[0] if system_prompt else ""
            console.print(f"[dim]   {preview[:80]}...[/dim]\n")
            
            # Limpa histórico ao trocar de persona
            self.history = []
            console.print("[yellow]   Histórico limpo para a nova persona.[/yellow]")
        else:
            console.print(f"\n[bold red]❌ Erro: Persona '{nome}' não encontrada.[/bold red]")
            self.listar_personas()
    
    def listar_personas(self):
        """Lista todas as personas disponíveis."""
        personas = self.persona_manager.list_personas()
        
        if not personas:
            console.print("\n[yellow]Nenhuma persona encontrada em data/personas/[/yellow]")
            console.print("[dim]Adicione arquivos .md na pasta para criar personas.[/dim]")
            return
        
        table = Table(title="\n🎭 PERSONAS DISPONÍVEIS")
        table.add_column("Emoji", style="bold", width=5)
        table.add_column("ID", style="cyan")
        table.add_column("Nome", style="green")
        
        for p in personas:
            table.add_row(p['emoji'], p['id'], p['nome'])
        
        console.print(table)
        console.print("\n[dim]Use: persona carregar <id> para trocar de persona[/dim]")
    
    def processar_consulta(self, query: str):
        """Processa uma consulta usando o motor e a persona atuais."""
        # Adiciona ao histórico
        self.history.append({"role": "user", "content": query, "time": datetime.now()})
        
        if self.engine and hasattr(self.engine, 'consultar_doutrina'):
            # Modo com LLM + RAG
            with console.status("[bold cyan]Processando...[/bold cyan]"):
                resposta = self.engine.consultar_doutrina(query)
        else:
            # Modo apenas RAG
            resposta = self.memory.buscar_contexto(query)
            if not resposta or resposta == "Nenhum contexto encontrado na doutrina.":
                resposta = "*(Modo offline - sem LLM)* Não encontrei contexto na doutrina, mas estou aqui para conversar!"
        
        # Adiciona resposta ao histórico
        self.history.append({"role": "assistant", "content": resposta, "time": datetime.now()})
        
        # Exibe a resposta
        persona_info = self.persona_manager.get_current_persona_info()
        emoji = persona_info['emoji'] if persona_info else "💬"
        nome = persona_info['nome'] if persona_info else "IA"
        
        panel_title = f"[bold]{emoji} {nome}[/bold]"
        console.print(Panel(resposta, title=panel_title, border_style="green"))
    
    def mostrar_ajuda(self):
        """Exibe a ajuda do sistema."""
        help_text = """
# 📋 COMANDOS DISPONÍVEIS

## 🎭 Personas
- **persona listar** — Lista todas as personas disponíveis
- **persona carregar <id>** — Carrega uma persona (ex: persona carregar viviane)
- **persona atual** — Mostra a persona ativa

## 💬 Conversa
- **consulta: <texto>** — Faz uma pergunta à IA
- **historico** — Mostra o histórico da conversa atual
- **limpar** — Limpa o histórico da conversa

## 📊 Sistema
- **status** — Mostra o status dos componentes
- **reload** — Recarrega personas do disco
- **ajuda** ou **help** — Mostra esta ajuda
- **sair** ou **exit** ou **quit** — Encerra o sistema

## 💡 Dicas
- A IA adapta seu tom ao seu!
- Troque de persona no meio da conversa
- Cada persona tem sua própria "voz" e personalidade
        """
        console.print(Markdown(help_text))
    
    def run(self):
        """Loop principal do terminal."""
        while True:
            try:
                # Prompt com info da persona
                persona_info = self.persona_manager.get_current_persona_info()
                if persona_info:
                    prompt_text = f"[bold cyan]{persona_info['emoji']} YUUI>[/bold cyan]"
                else:
                    prompt_text = "[bold yellow]YUUI>[/bold yellow]"
                
                command = Prompt.ask(prompt_text)
                
                if not command or not command.strip():
                    continue
                
                command = command.strip()
                cmd_lower = command.lower()
                
                # Comandos de saída
                if cmd_lower in ["sair", "exit", "quit", "q"]:
                    console.print("\n[bold yellow]🫡 Encerrando sistema...[/bold yellow]")
                    persona_info = self.persona_manager.get_current_persona_info()
                    if persona_info:
                        console.print(f"[dim]{persona_info['emoji']} Até logo, Comandante.[/dim]")
                    console.print("[bold green]Sistema encerrado.[/bold green]\n")
                    break
                
                # Comandos de persona
                elif cmd_lower == "persona listar":
                    self.listar_personas()
                
                elif cmd_lower.startswith("persona carregar "):
                    nome = command.replace("persona carregar ", "", 1).strip()
                    self.carregar_persona(nome)
                
                elif cmd_lower == "persona atual":
                    persona_info = self.persona_manager.get_current_persona_info()
                    if persona_info:
                        console.print(f"\n[green]Persona atual: {persona_info['emoji']} {persona_info['nome']}[/green]\n")
                    else:
                        console.print("\n[yellow]Nenhuma persona carregada.[/yellow]\n")
                
                # Comandos de sistema
                elif cmd_lower == "status":
                    self.show_status()
                
                elif cmd_lower == "reload":
                    self.persona_manager.reload_personas()
                    console.print("[green]✅ Personas recarregadas do disco.[/green]")
                    self._load_default_persona()
                
                elif cmd_lower == "historico":
                    if not self.history:
                        console.print("\n[yellow]Histórico vazio.[/yellow]\n")
                    else:
                        console.print("\n[bold]📜 HISTÓRICO DA CONVERSA[/bold]")
                        for msg in self.history[-10:]:  # Últimas 10 mensagens
                            role_icon = "👤" if msg['role'] == 'user' else "🤖"
                            console.print(f"{role_icon} [{dim}{msg['time'].strftime('%H:%M:%S')}[/dim]] {msg['content'][:100]}...")
                        console.print()
                
                elif cmd_lower == "limpar":
                    self.history = []
                    console.print("[green]✅ Histórico limpo.[/green]")
                
                elif cmd_lower in ["ajuda", "help", "?"]:
                    self.mostrar_ajuda()
                
                # Comandos de consulta
                elif cmd_lower.startswith("consulta:") or cmd_lower.startswith("ask:"):
                    query = command.split(":", 1)[1].strip()
                    if query:
                        self.processar_consulta(query)
                    else:
                        console.print("[yellow]⚠️ Digite uma pergunta após os dois pontos.[/yellow]")
                
                # Qualquer outra coisa = consulta direta
                else:
                    # Trata como consulta direta
                    self.processar_consulta(command)
            
            except KeyboardInterrupt:
                console.print("\n[yellow]⚠️ Interrupção detectada. Digite 'sair' para encerrar.[/yellow]")
            except Exception as e:
                console.print(f"\n[red]❌ Erro: {e}[/red]")
                console.print("[dim]O sistema continua operacional.[/dim]")

if __name__ == "__main__":
    cli = TacticalCLI()
    cli.run()