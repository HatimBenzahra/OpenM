"""Recherche Web - Accès internet pour l'agent"""

import httpx
import os
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from bs4 import BeautifulSoup
import asyncio
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.core.config import config


@dataclass
class SearchResult:
    title: str
    url: str
    snippet: str
    content: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "title": self.title,
            "url": self.url,
            "snippet": self.snippet,
            "content": self.content
        }


class WebSearchTool:
    """Recherche internet et récupération de contenu"""

    def __init__(self):
        self.client = httpx.AsyncClient(
            timeout=config.WEB_TIMEOUT,
            follow_redirects=True,
            headers={
                "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
            }
        )
        self.serper_api_key = config.SERPER_API_KEY

    async def search(
        self,
        query: str,
        num_results: int = 5
    ) -> List[SearchResult]:
        """Recherche Google via Serper.dev"""

        if not self.serper_api_key:
            # Fallback: DuckDuckGo HTML (gratuit, sans API)
            return await self._search_duckduckgo(query, num_results)

        try:
            response = await self.client.post(
                "https://google.serper.dev/search",
                headers={"X-API-KEY": self.serper_api_key},
                json={"q": query, "num": num_results}
            )

            results = []
            for item in response.json().get("organic", []):
                results.append(SearchResult(
                    title=item.get("title", ""),
                    url=item.get("link", ""),
                    snippet=item.get("snippet", "")
                ))

            return results

        except Exception as e:
            print(f"Erreur Serper: {e}, fallback DuckDuckGo")
            return await self._search_duckduckgo(query, num_results)

    async def _search_duckduckgo(
        self,
        query: str,
        num_results: int = 5
    ) -> List[SearchResult]:
        """Recherche DuckDuckGo (fallback gratuit)"""

        try:
            response = await self.client.get(
                "https://html.duckduckgo.com/html/",
                params={"q": query}
            )

            soup = BeautifulSoup(response.text, "html.parser")
            results = []

            for result in soup.select(".result")[:num_results]:
                title_elem = result.select_one(".result__title")
                snippet_elem = result.select_one(".result__snippet")
                link_elem = result.select_one(".result__url")

                if title_elem:
                    # Extrait le vrai URL
                    href = title_elem.select_one("a")
                    url = ""
                    if href and href.get("href"):
                        # DuckDuckGo encode les URLs
                        url = href.get("href", "")
                        if "uddg=" in url:
                            import urllib.parse
                            parsed = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
                            url = parsed.get("uddg", [url])[0]

                    results.append(SearchResult(
                        title=title_elem.get_text(strip=True),
                        url=url,
                        snippet=snippet_elem.get_text(strip=True) if snippet_elem else ""
                    ))

            return results

        except Exception as e:
            print(f"Erreur DuckDuckGo: {e}")
            return []

    async def fetch_page(self, url: str, max_length: int = 15000) -> str:
        """Récupère et nettoie le contenu d'une page web"""

        try:
            response = await self.client.get(url)
            html = response.text

            soup = BeautifulSoup(html, "html.parser")

            # Supprime les éléments non pertinents
            for tag in soup(["script", "style", "nav", "footer", "header",
                            "aside", "iframe", "noscript", "meta", "link"]):
                tag.decompose()

            # Extrait le texte principal
            # Priorité: article > main > body
            main_content = (
                soup.find("article") or
                soup.find("main") or
                soup.find("body") or
                soup
            )

            text = main_content.get_text(separator="\n", strip=True)

            # Nettoie les lignes vides multiples
            lines = [line.strip() for line in text.split("\n") if line.strip()]
            text = "\n".join(lines)

            return text[:max_length]

        except Exception as e:
            return f"Erreur lors de la récupération: {e}"

    async def search_and_fetch(
        self,
        query: str,
        num_results: int = 3,
        fetch_content: bool = True
    ) -> List[SearchResult]:
        """Recherche et récupère le contenu des pages"""

        results = await self.search(query, num_results)

        if fetch_content:
            # Fetch en parallèle
            fetch_tasks = [self.fetch_page(r.url) for r in results if r.url]
            contents = await asyncio.gather(*fetch_tasks, return_exceptions=True)

            for i, content in enumerate(contents):
                if isinstance(content, str) and not content.startswith("Erreur"):
                    results[i].content = content

        return results

    async def search_stackoverflow(self, query: str) -> List[Dict]:
        """Recherche StackOverflow"""

        try:
            response = await self.client.get(
                "https://api.stackexchange.com/2.3/search/advanced",
                params={
                    "order": "desc",
                    "sort": "relevance",
                    "q": query,
                    "site": "stackoverflow",
                    "accepted": "True",
                    "pagesize": 3
                }
            )

            solutions = []
            for item in response.json().get("items", []):
                solutions.append({
                    "title": item.get("title", ""),
                    "url": item.get("link", ""),
                    "score": item.get("score", 0),
                    "answered": item.get("is_answered", False)
                })

            return solutions

        except Exception as e:
            print(f"Erreur StackOverflow: {e}")
            return []

    async def close(self):
        await self.client.aclose()


# Instance globale
web_search = WebSearchTool()


# Fonctions simples pour utilisation directe
async def search(query: str, num_results: int = 5) -> List[Dict]:
    """Recherche simple"""
    results = await web_search.search(query, num_results)
    return [r.to_dict() for r in results]


async def search_and_read(query: str, num_results: int = 3) -> List[Dict]:
    """Recherche et lit le contenu"""
    results = await web_search.search_and_fetch(query, num_results)
    return [r.to_dict() for r in results]


async def fetch(url: str) -> str:
    """Récupère une page"""
    return await web_search.fetch_page(url)
