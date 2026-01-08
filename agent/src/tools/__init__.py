"""Tools pour l'agent"""

from .terminal import terminal, TerminalTool
from .web import web_search, WebSearchTool
from .deepsearch import deep_search, DeepSearch
from .scraper import scraper, WebScraper

__all__ = [
    "terminal", "TerminalTool",
    "web_search", "WebSearchTool",
    "deep_search", "DeepSearch",
    "scraper", "WebScraper"
]
