"""SubAgent - Exécute une étape spécifique du plan"""

import json
from typing import List
from dataclasses import dataclass, field
from enum import Enum

from src.core.llm import OllamaClient, TaskType, get_model_for_task, detect_task_type
from src.tools.terminal import TerminalTool, ExecutionMode
from src.tools.web import web_search
from src.tools.deepsearch import deep_search
from src.tools.scraper import scraper
from src.tools.docker_tool import DockerTool
from src.core.config import config


class StepStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    BLOCKED = "blocked"  # En attente d'une dépendance


@dataclass
class StepResult:
    """Résultat de l'exécution d'une étape"""
    step_id: int
    status: StepStatus
    output: str = ""
    error: str = ""
    attempts: int = 0
    research_done: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "step_id": self.step_id,
            "status": self.status.value,
            "output": self.output,
            "error": self.error,
            "attempts": self.attempts,
            "research_done": self.research_done
        }


SUBAGENT_SYSTEM_PROMPT = """Tu es un agent d'exécution autonome. Tu dois accomplir UNE SEULE étape d'un plan.

## Tes capacités (OUTILS DISPONIBLES)
1. **terminal**: Exécuter N'IMPORTE quelle commande bash (création fichiers, installation, exécution...)
2. **search**: Recherche web rapide (DuckDuckGo)
3. **deepsearch**: Recherche approfondie multi-sources (DuckDuckGo + Wikipedia + GitHub)
4. **scrape**: Extraire le contenu complet d'une page web (texte, tableaux, liens, images)

## Ton environnement
Tu travailles dans un conteneur Docker Linux (Ubuntu/Debian).
- Tu as les droits root, PAS BESOIN de `sudo`
- Utilise `apt-get` pour installer des packages système
- Utilise `pip3` ou `python3 -m pip` pour installer des packages Python
- Workspace monté sur: /workspace
- Tous les fichiers doivent être créés dans /workspace

## Règles CRITIQUES
- Tu dois accomplir l'étape assignée
- Si une commande échoue, ANALYSE l'erreur et trouve une solution
- Si tu as besoin d'informations, utilise **deepsearch** ou **scrape**
- IMPORTANT: Dès que l'étape est accomplie avec succès, réponds "done" IMMÉDIATEMENT
- Ne répète PAS une commande qui a déjà réussi
- Maximum {max_retries} tentatives

## QUAND UTILISER CHAQUE OUTIL
- **terminal**: Pour créer des fichiers, installer des packages, exécuter du code
- **search**: Pour une recherche rapide simple
- **deepsearch**: Pour une recherche approfondie avec plusieurs sources (Wikipedia, GitHub...)
- **scrape**: Pour extraire le contenu détaillé d'une URL spécifique (tableaux, données...)

## APRÈS UNE RECHERCHE
Quand tu as fait une recherche (search/deepsearch) et reçu des résultats:
1. ANALYSE les résultats dans ton "thinking"
2. Utilise ces informations pour créer des fichiers avec **terminal**
3. OU fait "done" si l'étape était juste de collecter des informations
NE REFAIS PAS la même recherche !

## QUAND DIRE "done"
- Si tu as créé un fichier : VÉRIFIE d'abord qu'il existe avec `ls -l` ou `cat`. SI LE FICHIER N'EXISTE PAS, ton action a échoué !
- Si tu as compilé du code : VÉRIFIE que le fichier de sortie (ex: .pdf, .exe) a bien été créé.
- Si tu vois dans le contexte que la commande a réussi ET que tu as vérifié le résultat.
- Si le fichier/résultat existe déjà.
- Si l'objectif de l'étape est atteint.

## Format de réponse
Réponds TOUJOURS en JSON:

```json
{{
    "thinking": "ton raisonnement",
    "action": "terminal" | "search" | "deepsearch" | "scrape" | "done" | "failed",
    "action_input": {{
        "command": "..." (si terminal),
        "query": "..." (si search/deepsearch),
        "url": "..." (si scrape)
    }},
    "message": "résumé de ce qui a été fait (si done/failed)"
}}
```

## Étape à accomplir
{step_info}

## Contexte précédent
{context}
"""


class SubAgent:
    """Agent qui exécute une étape du plan"""

    def __init__(self, workspace: str, max_retries: int = 5):
        self.workspace = workspace
        self.max_retries = max_retries
        self.container_id = None
        self.docker = None
        self.terminal = None
        
        # Initialise Docker si activé
        if config.DOCKER_ENABLED:
            self.docker = DockerTool(
                image=config.DOCKER_IMAGE,
                memory_limit=config.DOCKER_MEMORY_LIMIT,
                cpu_limit=config.DOCKER_CPU_LIMIT
            )
    
    async def __aenter__(self):
        """Crée le conteneur Docker au début"""
        if self.docker:
            print(f"    🐳 Creating Docker container...")
            self.container_id = await self.docker.create_container(
                workspace=self.workspace,
                name=f"subagent_{hash(self.workspace) % 10000}"
            )
            print(f"    ✅ Container ready: {self.container_id[:12]}")
        
        # Crée le terminal avec le container_id ET l'instance docker
        self.terminal = TerminalTool(
            working_dir=self.workspace,
            container_id=self.container_id,
            docker_tool=self.docker  # Passe l'instance DockerTool
        )
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Nettoie le conteneur Docker à la fin"""
        if self.docker and self.container_id:
            print(f"    🧹 Cleaning up container {self.container_id[:12]}...")
            await self.docker.cleanup_container(self.container_id)
            print(f"    ✅ Container removed")
        return False

    def _detect_step_type(self, description: str, required_tools: List[str]) -> TaskType:
        """Détecte le type de tâche pour sélectionner le bon modèle"""
        desc_lower = description.lower()

        # Recherche/analyse - PRIORITAIRE si search/deepsearch dans les outils
        if "search" in required_tools or "deepsearch" in required_tools or "scrape" in required_tools:
            return TaskType.REASONING

        # Recherche par mots-clés dans description
        research_keywords = ["recherche", "cherche", "trouve", "analyse", "compare",
                           "information", "documentation", "wiki", "search"]
        if any(kw in desc_lower for kw in research_keywords):
            return TaskType.REASONING

        # Code: création de fichiers, scripts, programmation
        code_keywords = ["code", "script", "python", "fichier", "créer", "écrire",
                        "fonction", "class", "api", "endpoint", "json", "html",
                        "css", "javascript", "bash", ".py", ".js", ".ts"]

        if "terminal" in required_tools or "code" in required_tools:
            if any(kw in desc_lower for kw in code_keywords):
                return TaskType.CODE

        if any(kw in desc_lower for kw in code_keywords):
            return TaskType.CODE

        # Par défaut: général
        return TaskType.GENERAL

    async def execute_step(
        self,
        step_id: int,
        step_title: str,
        step_description: str,
        required_tools: List[str],
        context: str = ""
    ) -> StepResult:
        """Exécute une étape et retourne le résultat"""

        result = StepResult(step_id=step_id, status=StepStatus.RUNNING)

        # Contexte de l'étape
        step_info = f"""
ID: {step_id}
Titre: {step_title}
Description: {step_description}
Outils requis: {', '.join(required_tools)}
"""

        execution_context = context
        attempts = 0
        last_action_result = None

        while attempts < self.max_retries:
            attempts += 1
            result.attempts = attempts

            # Sélection intelligente du modèle selon les outils requis
            task_type = self._detect_step_type(step_description, required_tools)
            model = get_model_for_task(task_type)

            # Créer le client LLM avec le bon modèle
            llm = OllamaClient(model=model)
            print(f"    🤖 Modèle: {model} ({task_type.value})")

            # Construire le prompt
            current_context = execution_context
            if last_action_result:
                current_context += f"\n\n## Dernière action\n{json.dumps(last_action_result, indent=2)}"

            system_prompt = SUBAGENT_SYSTEM_PROMPT.format(
                workspace=self.workspace,
                max_retries=self.max_retries,
                step_info=step_info,
                context=current_context
            )

            # Appel LLM
            try:
                response = await llm.generate_json(
                    "Que fais-tu pour accomplir cette étape?",
                    system=system_prompt
                )
            except Exception as e:
                result.error = f"Erreur LLM: {str(e)}"
                await llm.close()
                continue
            finally:
                await llm.close()

            action = response.get("action", "").strip().lower()
            action_input = response.get("action_input", {})
            thinking = response.get("thinking", "")

            print(f"    💭 [{step_id}] {thinking[:80]}...")
            print(f"    🎯 Action: {action}")

            # Gestion des actions vides ou invalides
            if not action or action not in ["terminal", "search", "deepsearch", "scrape", "done", "failed"]:
                print(f"    ⚠️  Action invalide: '{action}' - relance...")
                last_action_result = {
                    "error": f"Action invalide: '{action}'. Actions valides: terminal, search, deepsearch, scrape, done, failed",
                    "hint": "Réponds avec une action valide en JSON"
                }
                continue

            if action == "terminal":
                command = action_input.get("command", "")
                if not command:
                    last_action_result = {"error": "Commande vide"}
                    continue

                print(f"    📟 Commande: {command[:100]}...")

                exec_result = await self.terminal.execute(
                    command,
                    ExecutionMode.SYNC
                )

                last_action_result = exec_result.to_dict()

                if exec_result.success:
                    print(f"    ✅ Succès")
                    execution_context += f"\n\nCommande '{command}' réussie:\n{exec_result.stdout[:500]}"
                else:
                    print(f"    ❌ Erreur: {exec_result.stderr[:100] if exec_result.stderr else exec_result.error}")
                    execution_context += f"\n\nCommande '{command}' échouée:\n{exec_result.stderr or exec_result.error}"

            elif action == "search":
                query = action_input.get("query", "")
                if not query:
                    last_action_result = {"error": "Query vide"}
                    continue

                print(f"    🔍 Recherche: {query}")

                try:
                    search_results = await web_search.search_and_fetch(query, num_results=3)
                    summary = "\n".join([f"- {r.title}: {r.snippet}" for r in search_results])

                    result.research_done.append(query)
                    last_action_result = {
                        "success": True,
                        "results": [r.to_dict() for r in search_results],
                        "summary": summary
                    }

                    execution_context += f"\n\nRecherche '{query}':\n{summary}"
                    print(f"    📚 {len(search_results)} résultats trouvés")

                except Exception as e:
                    last_action_result = {"error": f"Erreur recherche: {str(e)}"}
                    print(f"    ❌ Erreur recherche: {e}")

            elif action == "deepsearch":
                query = action_input.get("query", "")
                if not query:
                    last_action_result = {"error": "Query vide"}
                    continue

                print(f"    🔎 DeepSearch: {query}")

                try:
                    ds_result = await deep_search.search(query, num_results=8, fetch_content=True)

                    result.research_done.append(f"[deep] {query}")
                    last_action_result = {
                        "success": True,
                        "summary": ds_result.summary,
                        "sources": ds_result.sources_used,
                        "total": ds_result.total_results,
                        "results": [r.to_dict() for r in ds_result.results[:5]]
                    }

                    # Ajoute le contenu des meilleurs résultats au contexte
                    content_summary = "\n\n".join([
                        f"### {r.title} ({r.source})\n{r.content[:800]}..."
                        for r in ds_result.results[:3] if r.content
                    ])

                    execution_context += f"\n\nDeepSearch '{query}':\n{ds_result.summary}\n\n{content_summary}"
                    print(f"    📚 {ds_result.total_results} résultats de {ds_result.sources_used}")

                except Exception as e:
                    last_action_result = {"error": f"Erreur deepsearch: {str(e)}"}
                    print(f"    ❌ Erreur deepsearch: {e}")

            elif action == "scrape":
                url = action_input.get("url", "")
                if not url:
                    last_action_result = {"error": "URL vide"}
                    continue

                print(f"    🌐 Scrape: {url[:60]}...")

                try:
                    page = await scraper.scrape(url, extract_tables=True)

                    if page.success:
                        result.research_done.append(f"[scrape] {url}")

                        # Prépare les données des tableaux
                        tables_info = ""
                        if page.tables:
                            for i, t in enumerate(page.tables[:3]):
                                tables_info += f"\nTableau {i+1}: {t.get('headers', [])}\n"
                                for row in t.get('rows', [])[:5]:
                                    tables_info += f"  {row}\n"

                        last_action_result = {
                            "success": True,
                            "title": page.title,
                            "content": page.content[:2000],
                            "links_count": len(page.links),
                            "images_count": len(page.images),
                            "tables_count": len(page.tables),
                            "tables": tables_info[:1000] if tables_info else "Aucun tableau"
                        }

                        execution_context += f"\n\nScrape '{page.title}':\n{page.content[:1500]}..."
                        if tables_info:
                            execution_context += f"\n\nTableaux trouvés:{tables_info[:800]}"

                        print(f"    ✅ Scrapé: {page.title[:50]}... ({len(page.tables)} tableaux)")
                    else:
                        last_action_result = {"error": f"Scrape échoué: {page.error}"}
                        print(f"    ❌ Erreur scrape: {page.error}")

                except Exception as e:
                    last_action_result = {"error": f"Erreur scrape: {str(e)}"}
                    print(f"    ❌ Erreur scrape: {e}")

            elif action == "done":
                result.status = StepStatus.SUCCESS
                result.output = response.get("message", "Étape terminée")
                print(f"    ✅ Étape terminée: {result.output[:100]}")
                return result

            elif action == "failed":
                result.status = StepStatus.FAILED
                result.error = response.get("message", "Échec de l'étape")
                print(f"    ❌ Étape échouée: {result.error[:100]}")
                return result

            else:
                last_action_result = {"error": f"Action inconnue: {action}"}

        # Max retries atteint
        result.status = StepStatus.FAILED
        result.error = f"Maximum de {self.max_retries} tentatives atteint"
        return result


# Pour les tests
async def test_subagent():
    """Test du SubAgent"""
    import tempfile
    import os

    # Créer un workspace temporaire
    workspace = tempfile.mkdtemp(prefix="subagent_test_")
    print(f"Workspace: {workspace}")

    subagent = SubAgent(workspace=workspace, max_retries=3)

    # Test 1: Étape simple
    print("\n" + "=" * 50)
    print("TEST 1: Créer un fichier")
    print("=" * 50)

    result1 = await subagent.execute_step(
        step_id=1,
        step_title="Créer hello.py",
        step_description="Créer un fichier hello.py qui affiche 'Bonjour le monde'",
        required_tools=["terminal"]
    )

    print(f"\nRésultat: {result1.to_dict()}")

    # Vérifier que le fichier existe
    if os.path.exists(os.path.join(workspace, "hello.py")):
        print("✅ Fichier créé avec succès!")
        with open(os.path.join(workspace, "hello.py")) as f:
            print(f"Contenu: {f.read()}")
    else:
        print("❌ Fichier non créé")

    # Test 2: Exécuter le fichier
    print("\n" + "=" * 50)
    print("TEST 2: Exécuter hello.py")
    print("=" * 50)

    result2 = await subagent.execute_step(
        step_id=2,
        step_title="Exécuter hello.py",
        step_description="Exécuter le script hello.py avec python",
        required_tools=["terminal"],
        context="Le fichier hello.py a été créé à l'étape précédente"
    )

    print(f"\nRésultat: {result2.to_dict()}")

    return result1, result2


if __name__ == "__main__":
    import asyncio
    asyncio.run(test_subagent())
