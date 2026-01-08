"""DeepSearch - Recherche approfondie multi-sources"""

import asyncio
import httpx
from typing import List, Optional
from dataclasses import dataclass, field
from bs4 import BeautifulSoup
import json
import re

from src.core.config import config


@dataclass
class SearchResult:
    """Résultat d'une recherche"""
    title: str
    url: str
    snippet: str
    source: str  # "duckduckgo", "google", "wikipedia", etc.
    content: str = ""  # Contenu extrait de la page
    relevance: float = 0.0

    def to_dict(self) -> dict:
        return {
            "title": self.title,
            "url": self.url,
            "snippet": self.snippet,
            "source": self.source,
            "content": self.content[:1000] if self.content else "",
            "relevance": self.relevance
        }


@dataclass
class DeepSearchResult:
    """Résultat d'une recherche approfondie"""
    query: str
    results: List[SearchResult]
    summary: str
    sources_used: List[str]
    total_results: int

    def to_dict(self) -> dict:
        return {
            "query": self.query,
            "results": [r.to_dict() for r in self.results],
            "summary": self.summary,
            "sources_used": self.sources_used,
            "total_results": self.total_results
        }


class DeepSearch:
    """Recherche approfondie avec plusieurs sources"""

    def __init__(self):
        self.client = httpx.AsyncClient(timeout=30, follow_redirects=True)
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
        }

    async def search(
        self,
        query: str,
        num_results: int = 10,
        fetch_content: bool = True,
        sources: List[str] = None
    ) -> DeepSearchResult:
        """
        Recherche approfondie avec plusieurs sources

        Args:
            query: La requête de recherche
            num_results: Nombre de résultats souhaités
            fetch_content: Si True, récupère le contenu des pages
            sources: Liste des sources à utiliser (par défaut: toutes)
        """

        sources = sources or ["duckduckgo", "wikipedia"]
        all_results = []
        sources_used = []

        # Recherche en parallèle sur toutes les sources
        tasks = []

        if "duckduckgo" in sources:
            tasks.append(self._search_duckduckgo(query, num_results))
            sources_used.append("duckduckgo")

        if "wikipedia" in sources:
            tasks.append(self._search_wikipedia(query, 3))
            sources_used.append("wikipedia")

        if "github" in sources:
            tasks.append(self._search_github(query, 5))
            sources_used.append("github")

        # Exécute toutes les recherches en parallèle
        results_lists = await asyncio.gather(*tasks, return_exceptions=True)

        for results in results_lists:
            if isinstance(results, list):
                all_results.extend(results)

        # Déduplique par URL
        seen_urls = set()
        unique_results = []
        for r in all_results:
            if r.url not in seen_urls:
                seen_urls.add(r.url)
                unique_results.append(r)

        # Récupère le contenu des pages si demandé
        if fetch_content and unique_results:
            content_tasks = [self._fetch_content(r) for r in unique_results[:num_results]]
            await asyncio.gather(*content_tasks, return_exceptions=True)

        # Limite aux meilleurs résultats
        final_results = unique_results[:num_results]

        # Génère un résumé
        summary = self._generate_summary(query, final_results)

        return DeepSearchResult(
            query=query,
            results=final_results,
            summary=summary,
            sources_used=sources_used,
            total_results=len(final_results)
        )

    async def _search_duckduckgo(self, query: str, num_results: int) -> List[SearchResult]:
        """Recherche via DuckDuckGo HTML"""
        results = []
        try:
            url = "https://html.duckduckgo.com/html/"
            data = {"q": query, "b": ""}

            response = await self.client.post(url, data=data, headers=self.headers)

            if response.status_code == 200:
                soup = BeautifulSoup(response.text, "html.parser")

                for result in soup.select(".result")[:num_results]:
                    title_elem = result.select_one(".result__title")
                    snippet_elem = result.select_one(".result__snippet")
                    link_elem = result.select_one(".result__url")

                    if title_elem:
                        # Extrait l'URL
                        href = title_elem.find("a")
                        url = href.get("href", "") if href else ""

                        # Nettoie l'URL DuckDuckGo
                        if "uddg=" in url:
                            url = url.split("uddg=")[-1].split("&")[0]
                            from urllib.parse import unquote
                            url = unquote(url)

                        results.append(SearchResult(
                            title=title_elem.get_text(strip=True),
                            url=url,
                            snippet=snippet_elem.get_text(strip=True) if snippet_elem else "",
                            source="duckduckgo"
                        ))
        except Exception as e:
            print(f"Erreur DuckDuckGo: {e}")

        return results

    async def _search_wikipedia(self, query: str, num_results: int) -> List[SearchResult]:
        """Recherche via l'API Wikipedia"""
        results = []
        try:
            # API de recherche Wikipedia
            url = "https://fr.wikipedia.org/w/api.php"
            params = {
                "action": "query",
                "list": "search",
                "srsearch": query,
                "srlimit": num_results,
                "format": "json",
                "utf8": 1
            }

            response = await self.client.get(url, params=params, headers=self.headers)

            if response.status_code == 200:
                data = response.json()
                for item in data.get("query", {}).get("search", []):
                    # Nettoie le snippet HTML
                    snippet = BeautifulSoup(item.get("snippet", ""), "html.parser").get_text()

                    results.append(SearchResult(
                        title=item.get("title", ""),
                        url=f"https://fr.wikipedia.org/wiki/{item.get('title', '').replace(' ', '_')}",
                        snippet=snippet,
                        source="wikipedia",
                        relevance=0.9  # Wikipedia est généralement pertinent
                    ))
        except Exception as e:
            print(f"Erreur Wikipedia: {e}")

        return results

    async def _search_github(self, query: str, num_results: int) -> List[SearchResult]:
        """Recherche de code sur GitHub"""
        results = []
        try:
            url = "https://api.github.com/search/repositories"
            params = {
                "q": query,
                "sort": "stars",
                "order": "desc",
                "per_page": num_results
            }

            response = await self.client.get(url, params=params, headers=self.headers)

            if response.status_code == 200:
                data = response.json()
                for item in data.get("items", []):
                    results.append(SearchResult(
                        title=item.get("full_name", ""),
                        url=item.get("html_url", ""),
                        snippet=item.get("description", "") or "No description",
                        source="github",
                        relevance=min(item.get("stargazers_count", 0) / 1000, 1.0)
                    ))
        except Exception as e:
            print(f"Erreur GitHub: {e}")

        return results

    async def _fetch_content(self, result: SearchResult) -> None:
        """Récupère le contenu d'une page"""
        try:
            response = await self.client.get(result.url, headers=self.headers)

            if response.status_code == 200:
                soup = BeautifulSoup(response.text, "html.parser")

                # Supprime les scripts et styles
                for tag in soup(["script", "style", "nav", "header", "footer", "aside"]):
                    tag.decompose()

                # Extrait le texte principal
                main_content = soup.find("main") or soup.find("article") or soup.find("body")

                if main_content:
                    text = main_content.get_text(separator="\n", strip=True)
                    # Nettoie le texte
                    text = re.sub(r'\n{3,}', '\n\n', text)
                    result.content = text[:5000]  # Limite à 5000 caractères

        except Exception as e:
            result.content = f"Erreur: {e}"

    def _generate_summary(self, query: str, results: List[SearchResult]) -> str:
        """Génère un résumé des résultats"""
        if not results:
            return f"Aucun résultat trouvé pour '{query}'"

        summary_parts = [f"Recherche: '{query}'", f"Résultats: {len(results)}"]

        # Ajoute les titres des meilleurs résultats
        for i, r in enumerate(results[:5], 1):
            summary_parts.append(f"{i}. [{r.source}] {r.title}")

        return "\n".join(summary_parts)

    async def close(self):
        await self.client.aclose()


# Instance globale
deep_search = DeepSearch()


# Pour les tests
async def test_deepsearch():
    """Test du DeepSearch"""
    ds = DeepSearch()

    print("Test DeepSearch: 'Python FastAPI tutorial'")
    result = await ds.search("Python FastAPI tutorial", num_results=5)

    print(f"\nQuery: {result.query}")
    print(f"Sources: {result.sources_used}")
    print(f"Total: {result.total_results}")
    print(f"\nRésumé:\n{result.summary}")

    print("\n--- Résultats détaillés ---")
    for r in result.results:
        print(f"\n[{r.source}] {r.title}")
        print(f"URL: {r.url}")
        print(f"Snippet: {r.snippet[:100]}...")
        if r.content:
            print(f"Contenu: {r.content[:200]}...")

    await ds.close()


if __name__ == "__main__":
    asyncio.run(test_deepsearch())
