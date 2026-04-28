import sys
import argparse
from utils import logger, settings, SysMonitor
from interface import TerminalInterface, WebDashboard, ArsenalAPI

def display_banner():
    """Exibe a identidade visual do Arsenal no console."""
    banner = """
    [bold red]
    █████╗ ██████╗ ███████╗███████╗███╗   ██╗ █████╗ ██╗     
    ██╔══██╗██╔══██╗██╔════╝██╔════╝████╗  ██║██╔══██╗██║     
    ███████║██████╔╝███████╗█████╗  ██╔██╗ ██║███████║██║     
    ██╔══██║██╔══██╗╚════██║██╔══╝  ██║╚██╗██║██╔══██║██║     
    ██║  ██║██║  ██║███████║███████╗██║ ╚████║██║  ██║███████╗
    ╚═╝  ╚═╝╚═╝  ╚═╝╚══════╝╚══════╝╚═╝  ╚═══╝╚═╝  ╚═╝╚══════╝
    [/bold red]
    [bold white]SISTEMA DE DEFESA E INTELIGÊNCIA V3.0 - STATUS: ONLINE[/bold white]
    """
    from rich.console import Console
    from rich.panel import Panel
    console = Console()
    console.print(Panel(banner, border_style="red"))

def main():
    parser = argparse.ArgumentParser(description="Arsenal IA - Sistema de Comando")
    
    # Define os modos de operação
    parser.add_argument(
        "--mode", 
        type=str, 
        default="cli", 
        choices=["cli", "web", "api"],
        help="Escolha o modo de operação: cli (Terminal), web (Dashboard) ou api (Servidor)"
    )

    args = parser.parse_args()
    display_banner()
    
    logger.info(f"Iniciando Arsenal IA no modo: {args.mode.upper()}")
    monitor = SysMonitor()
    monitor.log_system_status()

    try:
        if args.mode == "cli":
            # Modo Brutal: Direto no Terminal
            app = TerminalInterface()
            app.run()
            
        elif args.mode == "web":
            # Modo Tático: Interface Streamlit
            import subprocess
            logger.info("Lançando Dashboard Web...")
            subprocess.run(["streamlit", "run", "interface/web_dashboard.py"])
            
        elif args.mode == "api":
            # Modo Integração: Servidor FastAPI
            import uvicorn
            from interface.server import app as fastapi_app
            logger.info(f"Servidor API ativo em {settings.API_HOST}:{settings.API_PORT}")
            uvicorn.run(fastapi_app, host=settings.API_HOST, port=settings.API_PORT)

    except KeyboardInterrupt:
        logger.warning("\nInterrupção detectada. Desligando sistemas com segurança...")
    except Exception as e:
        logger.critical(f"Falha catastrófica no sistema: {e}")
    finally:
        logger.success("Sistemas encerrados. Até a próxima, Yuui.")

if __name__ == "__main__":
    main()