"""Web Scraper - Extraction avancée de contenu web"""

import asyncio
import httpx
import re
from typing import List, Optional, Dict, Any
from dataclasses import dataclass, field
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import json


@dataclass
class ScrapedPage:
    """Page web scrapée"""
    url: str
    title: str
    content: str  # Texte principal
    html: str = ""  # HTML brut (optionnel)
    links: List[str] = field(default_factory=list)
    images: List[str] = field(default_factory=list)
    tables: List[Dict] = field(default_factory=list)
    metadata: Dict[str, str] = field(default_factory=dict)
    success: bool = True
    error: str = ""

    def to_dict(self) -> dict:
        return {
            "url": self.url,
            "title": self.title,
            "content": self.content[:2000] if self.content else "",
            "links_count": len(self.links),
            "images_count": len(self.images),
            "tables_count": len(self.tables),
            "metadata": self.metadata,
            "success": self.success,
            "error": self.error
        }


class WebScraper:
    """Scraper web avancé"""

    def __init__(self):
        self.client = httpx.AsyncClient(
            timeout=30,
            follow_redirects=True,
            limits=httpx.Limits(max_connections=10)
        )
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "fr-FR,fr;q=0.9,en;q=0.8"
        }

    async def scrape(
        self,
        url: str,
        extract_links: bool = True,
        extract_images: bool = True,
        extract_tables: bool = True,
        include_html: bool = False
    ) -> ScrapedPage:
        """
        Scrape une page web

        Args:
            url: URL à scraper
            extract_links: Extraire les liens
            extract_images: Extraire les URLs des images
            extract_tables: Extraire les tableaux en JSON
            include_html: Inclure le HTML brut
        """
        try:
            response = await self.client.get(url, headers=self.headers)

            if response.status_code != 200:
                return ScrapedPage(
                    url=url,
                    title="",
                    content="",
                    success=False,
                    error=f"HTTP {response.status_code}"
                )

            soup = BeautifulSoup(response.text, "html.parser")

            # Extrait le titre
            title = ""
            title_tag = soup.find("title")
            if title_tag:
                title = title_tag.get_text(strip=True)

            # Supprime les éléments non pertinents
            for tag in soup(["script", "style", "nav", "header", "footer", "aside", "noscript", "iframe"]):
                tag.decompose()

            # Extrait le contenu principal
            content = self._extract_content(soup)

            # Extrait les métadonnées
            metadata = self._extract_metadata(soup)

            # Extrait les liens
            links = []
            if extract_links:
                links = self._extract_links(soup, url)

            # Extrait les images
            images = []
            if extract_images:
                images = self._extract_images(soup, url)

            # Extrait les tableaux
            tables = []
            if extract_tables:
                tables = self._extract_tables(soup)

            return ScrapedPage(
                url=url,
                title=title,
                content=content,
                html=response.text if include_html else "",
                links=links,
                images=images,
                tables=tables,
                metadata=metadata,
                success=True
            )

        except Exception as e:
            return ScrapedPage(
                url=url,
                title="",
                content="",
                success=False,
                error=str(e)
            )

    def _extract_content(self, soup: BeautifulSoup) -> str:
        """Extrait le contenu textuel principal"""
        # Cherche le contenu principal
        main = soup.find("main") or soup.find("article") or soup.find("div", {"class": re.compile(r"content|article|post|entry")})

        if not main:
            main = soup.find("body")

        if not main:
            return ""

        # Extrait le texte
        text = main.get_text(separator="\n", strip=True)

        # Nettoie
        text = re.sub(r'\n{3,}', '\n\n', text)
        text = re.sub(r' {2,}', ' ', text)

        return text

    def _extract_metadata(self, soup: BeautifulSoup) -> Dict[str, str]:
        """Extrait les métadonnées de la page"""
        metadata = {}

        # Meta description
        desc = soup.find("meta", {"name": "description"})
        if desc:
            metadata["description"] = desc.get("content", "")

        # Meta keywords
        keywords = soup.find("meta", {"name": "keywords"})
        if keywords:
            metadata["keywords"] = keywords.get("content", "")

        # Open Graph
        og_title = soup.find("meta", {"property": "og:title"})
        if og_title:
            metadata["og_title"] = og_title.get("content", "")

        og_desc = soup.find("meta", {"property": "og:description"})
        if og_desc:
            metadata["og_description"] = og_desc.get("content", "")

        # Author
        author = soup.find("meta", {"name": "author"})
        if author:
            metadata["author"] = author.get("content", "")

        return metadata

    def _extract_links(self, soup: BeautifulSoup, base_url: str) -> List[str]:
        """Extrait tous les liens de la page"""
        links = []
        for a in soup.find_all("a", href=True):
            href = a["href"]
            # Convertit en URL absolue
            full_url = urljoin(base_url, href)
            # Filtre les liens valides
            if full_url.startswith(("http://", "https://")):
                links.append(full_url)

        # Déduplique
        return list(set(links))

    def _extract_images(self, soup: BeautifulSoup, base_url: str) -> List[str]:
        """Extrait les URLs des images"""
        images = []
        for img in soup.find_all("img", src=True):
            src = img["src"]
            full_url = urljoin(base_url, src)
            if full_url.startswith(("http://", "https://")):
                images.append(full_url)

        return list(set(images))

    def _extract_tables(self, soup: BeautifulSoup) -> List[Dict]:
        """Extrait les tableaux en format JSON"""
        tables = []

        for table in soup.find_all("table"):
            table_data = {
                "headers": [],
                "rows": []
            }

            # Extrait les en-têtes
            headers = table.find_all("th")
            if headers:
                table_data["headers"] = [th.get_text(strip=True) for th in headers]

            # Extrait les lignes
            for tr in table.find_all("tr"):
                cells = tr.find_all(["td", "th"])
                if cells and not all(c.name == "th" for c in cells):
                    row = [cell.get_text(strip=True) for cell in cells]
                    if any(row):  # Ignore les lignes vides
                        table_data["rows"].append(row)

            if table_data["rows"]:
                tables.append(table_data)

        return tables

    async def scrape_multiple(self, urls: List[str], **kwargs) -> List[ScrapedPage]:
        """Scrape plusieurs pages en parallèle"""
        tasks = [self.scrape(url, **kwargs) for url in urls]
        return await asyncio.gather(*tasks)

    async def crawl(
        self,
        start_url: str,
        max_pages: int = 10,
        same_domain: bool = True,
        **scrape_kwargs
    ) -> List[ScrapedPage]:
        """
        Crawl à partir d'une URL de départ

        Args:
            start_url: URL de départ
            max_pages: Nombre maximum de pages à crawler
            same_domain: Rester sur le même domaine
        """
        visited = set()
        to_visit = [start_url]
        results = []
        base_domain = urlparse(start_url).netloc

        while to_visit and len(results) < max_pages:
            url = to_visit.pop(0)

            if url in visited:
                continue

            visited.add(url)

            # Vérifie le domaine si nécessaire
            if same_domain and urlparse(url).netloc != base_domain:
                continue

            # Scrape la page
            page = await self.scrape(url, **scrape_kwargs)
            results.append(page)

            # Ajoute les nouveaux liens à visiter
            if page.success:
                for link in page.links:
                    if link not in visited:
                        to_visit.append(link)

        return results

    async def close(self):
        await self.client.aclose()


# Instance globale
scraper = WebScraper()


# Pour les tests
async def test_scraper():
    """Test du scraper"""
    s = WebScraper()

    # Test simple
    print("Test 1: Scrape Wikipedia")
    page = await s.scrape("https://fr.wikipedia.org/wiki/Intelligence_artificielle")

    print(f"URL: {page.url}")
    print(f"Titre: {page.title}")
    print(f"Contenu: {page.content[:500]}...")
    print(f"Liens: {len(page.links)}")
    print(f"Images: {len(page.images)}")
    print(f"Tableaux: {len(page.tables)}")
    print(f"Métadonnées: {page.metadata}")

    if page.tables:
        print(f"\nPremier tableau:")
        print(f"  Headers: {page.tables[0].get('headers', [])}")
        print(f"  Rows: {len(page.tables[0].get('rows', []))}")

    await s.close()


if __name__ == "__main__":
    asyncio.run(test_scraper())
