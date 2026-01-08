"""Tools pour l'agent"""

from .terminal import terminal, TerminalTool
from .web import web_search, WebSearchTool

__all__ = ["terminal", "TerminalTool", "web_search", "WebSearchTool"]
