"""Orchestrateur Principal - Coordonne Planner, Dispatcher et SubAgents"""

import asyncio
from typing import Optional
from dataclasses import dataclass
from enum import Enum

from src.core.config import config, create_session_dir
from src.agents.planner import Planner, Plan
from src.agents.dispatcher import Dispatcher, DispatchResult, DispatcherStatus


class OrchestratorStatus(Enum):
    IDLE = "idle"
    PLANNING = "planning"
    EXECUTING = "executing"
    SUCCESS = "success"
    FAILED = "failed"


@dataclass
class TaskResult:
    """Résultat final d'une tâche"""
    status: OrchestratorStatus
    task: str
    workspace: str
    plan: Optional[Plan]
    dispatch_result: Optional[DispatchResult]
    error: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "status": self.status.value,
            "task": self.task,
            "workspace": self.workspace,
            "plan": self.plan.to_dict() if self.plan else None,
            "dispatch_result": self.dispatch_result.to_dict() if self.dispatch_result else None,
            "error": self.error
        }


class Orchestrator:
    """
    Orchestrateur principal qui:
    1. Reçoit une tâche utilisateur
    2. Génère un plan via le Planner
    3. Exécute le plan via le Dispatcher (qui utilise des SubAgents)
    4. Retourne le résultat
    """

    def __init__(self):
        self.planner = Planner()
        self.status = OrchestratorStatus.IDLE
        self.current_task = None
        self.workspace = None

    async def run(self, task: str, context: str = "") -> TaskResult:
        """Exécute une tâche de bout en bout"""

        # Crée un workspace pour cette tâche
        self.workspace = str(create_session_dir())
        self.current_task = task

        print(f"\n{'='*70}")
        print(f"🎯 ORCHESTRATEUR - Nouvelle tâche")
        print(f"{'='*70}")
        print(f"📋 Tâche: {task}")
        print(f"📁 Workspace: {self.workspace}")
        print(f"🤖 Modèles Ollama:")
        print(f"   - Planner: {config.MODEL_FAST}")
        print(f"   - Code: {config.MODEL_CODE}")
        print(f"   - Général: {config.MODEL_GENERAL}")
        print(f"   - Raisonnement: {config.MODEL_REASONING}")
        print(f"{'='*70}\n")

        # Phase 1: Planification
        self.status = OrchestratorStatus.PLANNING
        print(f"📝 Phase 1: PLANIFICATION...")

        try:
            plan = await self.planner.create_plan(task, context)
        except Exception as e:
            print(f"❌ Erreur de planification: {e}")
            return TaskResult(
                status=OrchestratorStatus.FAILED,
                task=task,
                workspace=self.workspace,
                plan=None,
                dispatch_result=None,
                error=f"Erreur de planification: {str(e)}"
            )

        # Valide le plan
        validation = await self.planner.validate_plan(plan)
        if not validation["valid"]:
            print(f"⚠️  Plan invalide: {validation['issues']}")
            # On continue quand même, le dispatcher gérera

        print(f"\n✅ Plan généré: {plan.total_steps} étapes")
        print(f"   Complexité: {plan.estimated_complexity}")
        for step in plan.steps:
            deps = f" (après {step.dependencies})" if step.dependencies else ""
            print(f"   {step.id}. {step.title}{deps}")

        # Phase 2: Exécution
        self.status = OrchestratorStatus.EXECUTING
        print(f"\n⚡ Phase 2: EXÉCUTION...")

        dispatcher = Dispatcher(
            workspace=self.workspace,
            max_retries_per_step=config.MAX_RETRIES
        )

        try:
            dispatch_result = await dispatcher.execute_plan(plan)
        except Exception as e:
            print(f"❌ Erreur d'exécution: {e}")
            return TaskResult(
                status=OrchestratorStatus.FAILED,
                task=task,
                workspace=self.workspace,
                plan=plan,
                dispatch_result=None,
                error=f"Erreur d'exécution: {str(e)}"
            )

        # Détermine le statut final
        if dispatch_result.status == DispatcherStatus.SUCCESS:
            self.status = OrchestratorStatus.SUCCESS
        else:
            self.status = OrchestratorStatus.FAILED

        # Résumé final
        print(f"\n{'='*70}")
        print(f"🏁 ORCHESTRATEUR - Terminé")
        print(f"{'='*70}")
        print(f"   Status: {self.status.value}")
        print(f"   Étapes réussies: {len(dispatch_result.completed_steps)}/{plan.total_steps}")
        print(f"   Tentatives totales: {dispatch_result.total_attempts}")
        print(f"   Workspace: {self.workspace}")
        print(f"{'='*70}\n")

        return TaskResult(
            status=self.status,
            task=task,
            workspace=self.workspace,
            plan=plan,
            dispatch_result=dispatch_result
        )


# Instance globale
orchestrator = Orchestrator()


# Interface simplifiée
async def execute(task: str, context: str = "") -> TaskResult:
    """Exécute une tâche (interface simple)"""
    return await orchestrator.run(task, context)


# Pour les tests
async def test_orchestrator():
    """Tests de l'orchestrateur"""

    # Test 1: Tâche simple
    print("\n" + "=" * 70)
    print("TEST 1: Tâche simple - Créer et exécuter un script")
    print("=" * 70)

    result1 = await execute(
        "Créer un script Python calculator.py avec une fonction add(a, b) "
        "qui additionne deux nombres, puis tester cette fonction"
    )

    print(f"\nRésultat Test 1: {result1.status.value}")

    # Test 2: Tâche plus complexe
    print("\n" + "=" * 70)
    print("TEST 2: Tâche complexe - Créer un mini-projet")
    print("=" * 70)

    result2 = await execute(
        "Créer un projet Python avec: "
        "1) Un fichier utils.py avec une fonction greet(name) qui retourne 'Bonjour {name}!' "
        "2) Un fichier main.py qui importe utils et appelle greet('World') "
        "3) Exécuter main.py pour vérifier que ça fonctionne"
    )

    print(f"\nRésultat Test 2: {result2.status.value}")

    return result1, result2


if __name__ == "__main__":
    asyncio.run(test_orchestrator())
