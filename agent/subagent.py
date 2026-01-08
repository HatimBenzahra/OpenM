"""SubAgent - Exécute une étape spécifique du plan"""

import json
from typing import Optional, List, Dict, Any
from dataclasses import dataclass, field
from enum import Enum

from llm import OllamaClient
from tools.terminal import terminal, ExecutionMode
from tools.web import web_search
from config import config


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

## Tes capacités
1. **Terminal**: Tu peux exécuter N'IMPORTE quelle commande bash
2. **Recherche Web**: Tu peux chercher sur internet si tu es bloqué

## Ton workspace
Tu travailles dans: {workspace}
TOUS les fichiers doivent être créés dans ce répertoire.

## Règles CRITIQUES
- Tu dois accomplir l'étape assignée
- Si une commande échoue, ANALYSE l'erreur et trouve une solution
- Si tu ne sais pas comment résoudre un problème, fais une RECHERCHE WEB
- IMPORTANT: Dès que l'étape est accomplie avec succès, réponds "done" IMMÉDIATEMENT
- Ne répète PAS une commande qui a déjà réussi
- Maximum {max_retries} tentatives

## QUAND DIRE "done"
- Si tu vois dans le contexte que la commande a réussi (success: true, stdout contient le résultat attendu)
- Si le fichier/résultat existe déjà
- Si l'objectif de l'étape est atteint

## Format de réponse
Réponds TOUJOURS en JSON:

```json
{{
    "thinking": "ton raisonnement",
    "action": "terminal" | "search" | "done" | "failed",
    "action_input": {{
        "command": "..." (si terminal),
        "query": "..." (si search)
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

            # Créer le client LLM
            llm = OllamaClient(model=config.MODEL)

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

            action = response.get("action", "")
            action_input = response.get("action_input", {})
            thinking = response.get("thinking", "")

            print(f"    💭 [{step_id}] {thinking[:80]}...")
            print(f"    🎯 Action: {action}")

            if action == "terminal":
                command = action_input.get("command", "")
                if not command:
                    last_action_result = {"error": "Commande vide"}
                    continue

                print(f"    📟 Commande: {command[:100]}...")

                exec_result = await terminal.execute(
                    command,
                    ExecutionMode.SYNC,
                    working_dir=self.workspace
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
