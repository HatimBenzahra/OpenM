"""IterativeExecutor - Le cerveau de l'agent intelligent

Exécute les phases de workflow de manière itérative avec mémoire et adaptation.
"""

import json
from typing import List, Optional, Dict, Any
from dataclasses import dataclass
from enum import Enum

from src.core.llm import OllamaClient
from src.tools.terminal import TerminalTool, ExecutionMode
from src.tools.web import web_search
from src.tools.deepsearch import deep_search
from src.tools.scraper import scraper
from src.tools.docker_tool import DockerTool
from src.core.memory import TaskMemory
from workflows import WorkflowPhase, PhaseType
from src.core.config import config


class ActionType(Enum):
    """Types d'actions possibles"""
    TERMINAL = "terminal"
    SEARCH = "search"
    DEEPSEARCH = "deepsearch"
    SCRAPE = "scrape"
    WRITE_FILE = "write_file"
    THINK = "think"           # Juste réfléchir
    DONE = "done"             # Phase terminée
    FAILED = "failed"         # Échec


@dataclass
class ActionResult:
    """Résultat d'une action"""
    action: ActionType
    success: bool
    output: str = ""
    error: str = ""
    data: Dict[str, Any] = None  # Données extraites


EXECUTOR_SYSTEM_PROMPT = """Tu es l'agent d'exécution intelligent. Tu travailles par phases itératives.

## Ta phase actuelle
{phase_prompt}

## Mémoire - Ce que tu sais déjà
{memory_context}

## RÈGLES CRITIQUES

### 1. Avant d'agir, RÉFLÉCHIS
- Qu'est-ce que je dois accomplir dans cette phase ?
- Qu'est-ce que je sais déjà grâce à mes recherches précédentes ?
- Quelle est la MEILLEURE action suivante ?

### 2. Travaille de manière ITÉRATIVE
- NE FAIS PAS tout d'un coup
- Fais une action, vérifie le résultat, puis décide de la suivante
- Si tu crées un fichier, VÉRIFIE qu'il existe (ls, cat)

### 3. Utilise ta MÉMOIRE
- Les recherches passées sont dans ta mémoire, UTILISE-LES
- Ne refais PAS les mêmes recherches
- Si tu as collecté des données, inclus-les dans tes créations

### 4. Sois INTELLIGENT sur les fichiers
Pour créer un fichier avec contenu multi-lignes, utilise:
```
cat > fichier.ext << 'EOF'
contenu
multi-lignes
EOF
```
Puis VÉRIFIE: `ls -la fichier.ext && head fichier.ext`

## Format de réponse
```json
{{
    "thinking": "ton raisonnement détaillé",
    "action": "terminal|search|deepsearch|scrape|done|failed",
    "action_input": {{
        "command": "..." (si terminal),
        "query": "..." (si search/deepsearch),
        "url": "..." (si scrape)
    }},
    "data_to_remember": {{
        "key": "value"
    }},
    "phase_progress": "description de où on en est",
    "is_phase_complete": false
}}
```

## Actions
- **terminal**: Exécuter une commande bash
- **search**: Recherche web rapide
- **deepsearch**: Recherche approfondie multi-sources
- **scrape**: Extraire contenu d'une URL
- **done**: Cette phase est TERMINÉE (avec message de succès)
- **failed**: Cette phase a ÉCHOUÉ (avec raison)
"""


class IterativeExecutor:
    """Exécuteur intelligent qui travaille par phases itératives"""
    
    def __init__(self, workspace: str, memory: TaskMemory):
        self.workspace = workspace
        self.memory = memory
        self.docker: Optional[DockerTool] = None
        self.container_id: Optional[str] = None
        self.terminal: Optional[TerminalTool] = None
        self.llm: Optional[OllamaClient] = None
        
        # Configuration
        if config.DOCKER_ENABLED:
            self.docker = DockerTool(
                image=config.DOCKER_IMAGE,
                memory_limit=config.DOCKER_MEMORY_LIMIT,
                cpu_limit=config.DOCKER_CPU_LIMIT
            )
    
    async def __aenter__(self):
        """Initialise l'environnement Docker"""
        if self.docker:
            print(f"    🐳 Creating execution container...")
            self.container_id = await self.docker.create_container(
                workspace=self.workspace,
                name=f"intelligent_agent_{hash(self.workspace) % 10000}"
            )
            print(f"    ✅ Container ready: {self.container_id[:12]}")
        
        self.terminal = TerminalTool(
            working_dir=self.workspace,
            container_id=self.container_id,
            docker_tool=self.docker
        )
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Nettoie l'environnement"""
        if self.docker and self.container_id:
            print(f"    🧹 Cleaning up container...")
            await self.docker.cleanup_container(self.container_id)
            print(f"    ✅ Container removed")
        return False
    
    async def execute_phase(
        self, 
        phase: WorkflowPhase,
        max_iterations: int = None
    ) -> bool:
        """Exécute une phase de workflow de manière itérative"""
        
        max_iter = max_iterations or phase.max_iterations
        iteration = 0
        
        print(f"\n{'─'*60}")
        print(f"📌 Phase: {phase.name}")
        print(f"   Objectif: {phase.goal}")
        print(f"   Type: {phase.phase_type.value}")
        print(f"{'─'*60}")
        
        while iteration < max_iter:
            iteration += 1
            print(f"\n    🔄 Itération {iteration}/{max_iter}")
            
            # Sélectionne le modèle approprié
            model = self._select_model(phase)
            
            try:
                self.llm = OllamaClient(model=model)
                print(f"    🤖 Modèle: {model}")
                
                # Construit le prompt avec contexte
                system_prompt = EXECUTOR_SYSTEM_PROMPT.format(
                    phase_prompt=phase.to_prompt(),
                    memory_context=self.memory.get_context_for_prompt()
                )
                
                # Appel LLM
                response = await self.llm.generate_json(
                    f"Tu es dans la phase '{phase.name}'. Quelle est ta prochaine action?",
                    system=system_prompt
                )
                
            except Exception as e:
                print(f"    ❌ Erreur LLM: {e}")
                self.memory.add_error(f"LLM error: {e}")
                continue
            finally:
                if self.llm:
                    await self.llm.close()
            
            # Parse la réponse
            thinking = response.get("thinking", "")
            action = response.get("action", "").lower()
            action_input = response.get("action_input", {})
            data_to_remember = response.get("data_to_remember", {})
            is_complete = response.get("is_phase_complete", False)
            
            # Affiche le raisonnement
            print(f"    💭 {thinking[:100]}...")
            
            # Stocke les données à retenir
            for key, value in data_to_remember.items():
                self.memory.add_data(key, value)
            
            # Exécute l'action
            result = await self._execute_action(action, action_input)
            
            if result.action == ActionType.DONE:
                print(f"    ✅ Phase terminée: {result.output}")
                self.memory.add_phase_result(
                    phase.name, "success", result.output
                )
                return True
            
            if result.action == ActionType.FAILED:
                print(f"    ❌ Phase échouée: {result.error}")
                self.memory.add_phase_result(
                    phase.name, "failed", result.error
                )
                return False
            
            # Si action de recherche, stocke les résultats
            if result.action in [ActionType.SEARCH, ActionType.DEEPSEARCH, ActionType.SCRAPE]:
                if result.success:
                    query = action_input.get("query", action_input.get("url", ""))
                    self.memory.add_research(
                        query=query,
                        source=result.action.value,
                        findings=result.output,
                        url=action_input.get("url")
                    )
            
            # Vérifie si la phase est complète
            if is_complete:
                print(f"    ✅ Phase marquée comme complète")
                self.memory.add_phase_result(
                    phase.name, "success", "Phase completed"
                )
                return True
        
        # Max itérations atteintes
        print(f"    ⚠️ Maximum d'itérations atteint ({max_iter})")
        self.memory.add_phase_result(
            phase.name, "partial", "Max iterations reached"
        )
        return False
    
    async def _execute_action(
        self, 
        action: str, 
        action_input: Dict[str, Any]
    ) -> ActionResult:
        """Exécute une action et retourne le résultat"""
        
        try:
            if action == "terminal":
                command = action_input.get("command", "")
                print(f"    📟 Commande: {command[:80]}...")
                
                result = await self.terminal.execute(
                    command, 
                    ExecutionMode.SYNC
                )
                
                if result.success:
                    print(f"    ✅ Succès")
                    # Vérifie si un fichier a été créé
                    if ">" in command or "cat" in command:
                        # Extrait le nom du fichier
                        import re
                        match = re.search(r'>\s*(\S+)', command)
                        if match:
                            self.memory.add_file(match.group(1), "Fichier créé")
                else:
                    print(f"    ❌ Erreur: {result.stderr[:80] if result.stderr else result.error}")
                
                return ActionResult(
                    action=ActionType.TERMINAL,
                    success=result.success,
                    output=result.stdout,
                    error=result.stderr or result.error
                )
            
            elif action == "search":
                query = action_input.get("query", "")
                print(f"    🔍 Recherche: {query}")
                
                # web_search est une instance de WebSearchTool, on appelle .search()
                results = await web_search.search(query)
                output = "\n".join([f"- {r.title}: {r.snippet}" for r in results[:5]])
                print(f"    📚 {len(results)} résultats trouvés")
                
                return ActionResult(
                    action=ActionType.SEARCH,
                    success=True,
                    output=output
                )
            
            elif action == "deepsearch":
                query = action_input.get("query", "")
                print(f"    🔎 DeepSearch: {query}")
                
                # deep_search est une instance de DeepSearch, on appelle .search()
                result = await deep_search.search(query)
                # Le résultat est un DeepSearchResult avec .results, .summary, etc.
                output = f"Résumé: {result.summary}\n\nRésultats:\n"
                for r in result.results[:5]:
                    output += f"- [{r.source}] {r.title}: {r.snippet[:100]}...\n"
                sources = result.sources_used
                print(f"    📚 {len(result.results)} résultats depuis {sources}")
                
                return ActionResult(
                    action=ActionType.DEEPSEARCH,
                    success=True,
                    output=output,
                    data=result.to_dict()
                )
            
            elif action == "scrape":
                url = action_input.get("url", "")
                print(f"    🌐 Scrape: {url}")
                
                result = await scraper.scrape(url)
                if result.success:
                    output = f"Title: {result.title}\n\n{result.text[:1000]}"
                    print(f"    ✅ Scrapé: {result.title[:50]}...")
                else:
                    output = result.error
                    print(f"    ❌ Erreur: {result.error}")
                
                return ActionResult(
                    action=ActionType.SCRAPE,
                    success=result.success,
                    output=output
                )
            
            elif action == "done":
                message = action_input.get("message", "Phase completed")
                return ActionResult(
                    action=ActionType.DONE,
                    success=True,
                    output=message
                )
            
            elif action == "failed":
                reason = action_input.get("reason", "Unknown error")
                return ActionResult(
                    action=ActionType.FAILED,
                    success=False,
                    error=reason
                )
            
            else:
                print(f"    ⚠️ Action inconnue: {action}")
                return ActionResult(
                    action=ActionType.FAILED,
                    success=False,
                    error=f"Unknown action: {action}"
                )
                
        except Exception as e:
            print(f"    ❌ Exception: {e}")
            return ActionResult(
                action=ActionType.FAILED,
                success=False,
                error=str(e)
            )
    
    def _select_model(self, phase: WorkflowPhase) -> str:
        """Sélectionne le meilleur modèle pour une phase"""
        
        if phase.phase_type == PhaseType.RESEARCH:
            return config.MODEL_REASONING
        elif phase.phase_type == PhaseType.CREATE:
            if "code" in phase.name.lower() or "script" in phase.name.lower():
                return config.MODEL_CODE
            return config.MODEL_GENERAL
        elif phase.phase_type == PhaseType.VERIFY:
            return config.MODEL_CODE
        else:
            return config.MODEL_GENERAL
