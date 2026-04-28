"""
Arsenal IA - Interface Module (MCP)
Ponto de entrada para as interfaces de controle: Terminal, Web e API.
"""

from .terminal_cli import TerminalInterface
from .web_dashboard import WebDashboard
from .server import ArsenalAPI

# Facilita a inicialização do modo de operação no main.py
__all__ = [
    'TerminalInterface',
    'WebDashboard',
    'ArsenalAPI'
]

# Metadados da Interface
__interface_version__ = "3.0-Standard"
__active_modes__ = ["CLI", "Streamlit", "FastAPI"]