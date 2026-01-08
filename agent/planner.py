"""Planner - Génère un plan structuré à partir d'une tâche"""

from typing import List
from dataclasses import dataclass
from llm import OllamaClient
from config import config


@dataclass
class PlanStep:
    """Une étape du plan"""
    id: int
    title: str
    description: str
    dependencies: List[int]  # IDs des étapes qui doivent être faites avant
    estimated_complexity: str  # "simple", "medium", "complex"
    required_tools: List[str]  # ["terminal", "search", "code", "file"]

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "dependencies": self.dependencies,
            "estimated_complexity": self.estimated_complexity,
            "required_tools": self.required_tools
        }


@dataclass
class Plan:
    """Plan complet pour une tâche"""
    task: str
    steps: List[PlanStep]
    total_steps: int
    estimated_complexity: str

    def to_dict(self) -> dict:
        return {
            "task": self.task,
            "steps": [s.to_dict() for s in self.steps],
            "total_steps": self.total_steps,
            "estimated_complexity": self.estimated_complexity
        }

    def get_ready_steps(self, completed_ids: List[int]) -> List[PlanStep]:
        """Retourne les étapes prêtes à être exécutées (dépendances satisfaites)"""
        ready = []
        for step in self.steps:
            if step.id not in completed_ids:
                # Vérifie si toutes les dépendances sont complétées
                if all(dep in completed_ids for dep in step.dependencies):
                    ready.append(step)
        return ready


PLANNER_SYSTEM_PROMPT = """Tu es un planificateur pour un AGENT IA AUTONOME qui a accès à un terminal bash illimité et à la recherche web.

## IMPORTANT - L'agent est AUTONOME
L'agent qui exécutera ce plan n'est PAS un humain. C'est un programme qui:
- Exécute des commandes bash via terminal
- Fait des recherches web pour trouver des solutions
- Ne peut PAS ouvrir d'éditeur graphique, cliquer sur des boutons, ou interagir avec une GUI
- Doit tout faire via des commandes terminal (echo, cat, sed, pip, python, curl, etc.)

## Règles de planification
1. Chaque étape doit être **exécutable par commandes terminal**
2. Pour créer/modifier des fichiers: utiliser echo, cat avec heredoc, ou python -c
3. Pour installer: pip install, apt-get, brew, etc.
4. Pour tester: python script.py, pytest, curl, etc.
5. JAMAIS d'étapes comme "ouvrir un éditeur", "cliquer sur", "sauvegarder manuellement"

## Outils disponibles
- "terminal": Exécuter des commandes bash (principal outil)
- "search": Rechercher sur internet pour trouver des solutions/documentation

## Format de réponse
Tu dois TOUJOURS répondre en JSON valide avec cette structure:

```json
{
    "analysis": "ton analyse de la tâche",
    "estimated_complexity": "simple|medium|complex",
    "steps": [
        {
            "id": 1,
            "title": "Titre court",
            "description": "Commande(s) exacte(s) à exécuter ou action précise",
            "dependencies": [],
            "estimated_complexity": "simple|medium|complex",
            "required_tools": ["terminal"]
        }
    ]
}
```

## Exemples CORRECTS pour un agent autonome

Pour "Créer un fichier hello.py qui affiche Bonjour":
```json
{
    "analysis": "Tâche simple: créer un fichier Python avec une commande echo",
    "estimated_complexity": "simple",
    "steps": [
        {
            "id": 1,
            "title": "Créer hello.py",
            "description": "echo 'print(\\\"Bonjour\\\")' > hello.py",
            "dependencies": [],
            "estimated_complexity": "simple",
            "required_tools": ["terminal"]
        },
        {
            "id": 2,
            "title": "Exécuter le script",
            "description": "python hello.py",
            "dependencies": [1],
            "estimated_complexity": "simple",
            "required_tools": ["terminal"]
        }
    ]
}
```

Pour "Créer une API FastAPI":
```json
{
    "analysis": "Créer une API avec FastAPI via commandes terminal uniquement",
    "estimated_complexity": "medium",
    "steps": [
        {
            "id": 1,
            "title": "Installer FastAPI",
            "description": "pip install fastapi uvicorn",
            "dependencies": [],
            "estimated_complexity": "simple",
            "required_tools": ["terminal"]
        },
        {
            "id": 2,
            "title": "Créer app.py",
            "description": "cat << 'EOF' > app.py\\nfrom fastapi import FastAPI\\napp = FastAPI()\\n@app.get('/health')\\ndef health(): return {'status': 'ok'}\\nEOF",
            "dependencies": [1],
            "estimated_complexity": "simple",
            "required_tools": ["terminal"]
        },
        {
            "id": 3,
            "title": "Lancer et tester",
            "description": "uvicorn app:app --host 0.0.0.0 --port 8000 & sleep 2 && curl http://localhost:8000/health",
            "dependencies": [2],
            "estimated_complexity": "simple",
            "required_tools": ["terminal"]
        }
    ]
}
```
"""


class Planner:
    """Génère des plans structurés"""

    def __init__(self):
        pass  # On crée le client à chaque appel

    async def create_plan(self, task: str, context: str = "") -> Plan:
        """Crée un plan pour une tâche donnée"""
        llm = OllamaClient(model=config.MODEL_FAST)  # Modèle rapide pour planifier

        prompt = f"""## Tâche à planifier
{task}

"""
        if context:
            prompt += f"""## Contexte additionnel
{context}

"""
        prompt += "Génère un plan détaillé pour accomplir cette tâche."

        response = await llm.generate_json(prompt, system=PLANNER_SYSTEM_PROMPT)

        # Parse la réponse
        steps = []
        for step_data in response.get("steps", []):
            step = PlanStep(
                id=step_data.get("id", len(steps) + 1),
                title=step_data.get("title", ""),
                description=step_data.get("description", ""),
                dependencies=step_data.get("dependencies", []),
                estimated_complexity=step_data.get("estimated_complexity", "medium"),
                required_tools=step_data.get("required_tools", ["terminal"])
            )
            steps.append(step)

        plan = Plan(
            task=task,
            steps=steps,
            total_steps=len(steps),
            estimated_complexity=response.get("estimated_complexity", "medium")
        )

        await llm.close()
        return plan

    async def validate_plan(self, plan: Plan) -> dict:
        """Valide qu'un plan est cohérent"""

        issues = []

        # Vérifie les dépendances
        step_ids = {s.id for s in plan.steps}
        for step in plan.steps:
            for dep in step.dependencies:
                if dep not in step_ids:
                    issues.append(f"Étape {step.id}: dépendance {dep} n'existe pas")
                if dep >= step.id:
                    issues.append(f"Étape {step.id}: dépendance circulaire avec {dep}")

        # Vérifie qu'il y a au moins une étape sans dépendance (point d'entrée)
        entry_points = [s for s in plan.steps if not s.dependencies]
        if not entry_points:
            issues.append("Aucun point d'entrée (étape sans dépendance)")

        return {
            "valid": len(issues) == 0,
            "issues": issues,
            "entry_points": [s.id for s in entry_points]
        }


# Pour les tests
async def test_planner():
    """Test du planner"""
    planner = Planner()

    # Test 1: Tâche simple
    print("=" * 50)
    print("TEST 1: Tâche simple")
    print("=" * 50)

    plan1 = await planner.create_plan("Crée un fichier hello.py qui affiche Bonjour")
    print(f"Plan généré: {plan1.total_steps} étapes")
    for step in plan1.steps:
        print(f"  {step.id}. {step.title}")
        print(f"     Description: {step.description}")
        print(f"     Dépendances: {step.dependencies}")
        print(f"     Outils: {step.required_tools}")
        print()

    validation1 = await planner.validate_plan(plan1)
    print(f"Validation: {validation1}")
    print()

    # Test 2: Tâche complexe
    print("=" * 50)
    print("TEST 2: Tâche complexe")
    print("=" * 50)

    plan2 = await planner.create_plan(
        "Crée une API REST avec FastAPI qui a un endpoint /health, "
        "un endpoint /add pour additionner deux nombres, "
        "et des tests unitaires. Lance les tests à la fin."
    )
    print(f"Plan généré: {plan2.total_steps} étapes")
    for step in plan2.steps:
        print(f"  {step.id}. {step.title}")
        print(f"     Description: {step.description}")
        print(f"     Dépendances: {step.dependencies}")
        print(f"     Complexité: {step.estimated_complexity}")
        print(f"     Outils: {step.required_tools}")
        print()

    validation2 = await planner.validate_plan(plan2)
    print(f"Validation: {validation2}")

    return plan1, plan2


if __name__ == "__main__":
    import asyncio
    asyncio.run(test_planner())
