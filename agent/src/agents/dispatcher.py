"""Dispatcher - Distribue et coordonne l'exécution des étapes du plan"""

import asyncio
from typing import List, Dict, Optional
from dataclasses import dataclass, field
from enum import Enum

from src.agents.planner import Plan, PlanStep
from src.agents.subagent import SubAgent, StepResult, StepStatus


class DispatcherStatus(Enum):
    IDLE = "idle"
    RUNNING = "running"
    SUCCESS = "success"
    PARTIAL = "partial"  # Certaines étapes ont réussi
    FAILED = "failed"


@dataclass
class DispatchResult:
    """Résultat de l'exécution d'un plan"""
    status: DispatcherStatus
    completed_steps: List[int]
    failed_steps: List[int]
    results: Dict[int, StepResult]
    total_attempts: int

    def to_dict(self) -> dict:
        return {
            "status": self.status.value,
            "completed_steps": self.completed_steps,
            "failed_steps": self.failed_steps,
            "results": {k: v.to_dict() for k, v in self.results.items()},
            "total_attempts": self.total_attempts
        }


class Dispatcher:
    """Coordonne l'exécution séquentielle des étapes d'un plan"""

    def __init__(self, workspace: str, max_retries_per_step: int = 5):
        self.workspace = workspace
        self.max_retries = max_retries_per_step
        self.results: Dict[int, StepResult] = {}
        self.completed_ids: List[int] = []
        self.failed_ids: List[int] = []

    async def execute_plan(self, plan: Plan) -> DispatchResult:
        """Exécute un plan complet, étape par étape"""

        print(f"\n{'='*60}")
        print(f"🚀 DISPATCHER - Exécution du plan")
        print(f"📋 Tâche: {plan.task}")
        print(f"📁 Workspace: {self.workspace}")
        print(f"📊 {plan.total_steps} étapes à exécuter")
        print(f"{'='*60}\n")

        total_attempts = 0

        # Exécute tant qu'il y a des étapes prêtes
        # Crée un SubAgent unique pour toute l'exécution (persistance du conteneur)
        async with SubAgent(
            workspace=self.workspace,
            max_retries=self.max_retries
        ) as subagent:
            
            while True:
                # Récupère les étapes prêtes
                ready_steps = plan.get_ready_steps(self.completed_ids)
                
                # Filtre celles qui ont déjà échoué pour ne pas boucler
                ready_steps = [s for s in ready_steps if s.id not in self.failed_ids]

                if not ready_steps:
                    # Plus d'étapes prêtes
                    if len(self.completed_ids) == plan.total_steps:
                        # Tout est fait!
                        break
                    elif self.failed_ids:
                        # Des étapes ont échoué, on ne peut pas continuer
                        print(f"\n⚠️  Étapes bloquées par des échecs: {self.failed_ids}")
                        break
                    else:
                        # Pas d'étapes prêtes mais pas tout fait - bug?
                        print(f"\n⚠️  Aucune étape prête mais plan incomplet")
                        break

                # Exécute les étapes prêtes (pour l'instant séquentiellement)
                for step in ready_steps:
                    print(f"\n{'─'*50}")
                    print(f"📌 Étape {step.id}/{plan.total_steps}: {step.title}")
                    print(f"   Description: {step.description[:100]}...")
                    print(f"   Dépendances: {step.dependencies}")
                    print(f"{'─'*50}")

                    # Construit le contexte des étapes précédentes
                    context = self._build_context()

                    # Exécute l'étape avec le subagent persistant
                    result = await subagent.execute_step(
                        step_id=step.id,
                        step_title=step.title,
                        step_description=step.description,
                        required_tools=step.required_tools,
                        context=context
                    )

                    total_attempts += result.attempts
                    self.results[step.id] = result

                    if result.status == StepStatus.SUCCESS:
                        self.completed_ids.append(step.id)
                        print(f"\n✅ Étape {step.id} terminée avec succès")
                    else:
                        self.failed_ids.append(step.id)
                        print(f"\n❌ Étape {step.id} échouée: {result.error}")

        # Détermine le statut final
        if len(self.completed_ids) == plan.total_steps:
            status = DispatcherStatus.SUCCESS
        elif self.completed_ids:
            status = DispatcherStatus.PARTIAL
        else:
            status = DispatcherStatus.FAILED

        print(f"\n{'='*60}")
        print(f"🏁 DISPATCHER - Terminé")
        print(f"   Status: {status.value}")
        print(f"   Étapes réussies: {len(self.completed_ids)}/{plan.total_steps}")
        print(f"   Tentatives totales: {total_attempts}")
        print(f"{'='*60}\n")

        return DispatchResult(
            status=status,
            completed_steps=self.completed_ids,
            failed_steps=self.failed_ids,
            results=self.results,
            total_attempts=total_attempts
        )

    def _build_context(self) -> str:
        """Construit le contexte des étapes précédentes"""
        if not self.completed_ids:
            return ""

        context = "## Étapes précédentes complétées:\n"
        for step_id in self.completed_ids:
            result = self.results.get(step_id)
            if result:
                context += f"- Étape {step_id}: {result.output[:200]}...\n"

        return context


# Pour les tests
async def test_dispatcher():
    """Test du Dispatcher avec un plan simple"""
    import tempfile
    from planner import Planner

    # Crée un workspace temporaire
    workspace = tempfile.mkdtemp(prefix="dispatcher_test_")
    print(f"Workspace: {workspace}")

    # Crée un plan
    planner = Planner()
    plan = await planner.create_plan(
        "Créer un fichier hello.py qui affiche 'Bonjour', puis l'exécuter"
    )

    print(f"\n📋 Plan généré: {plan.total_steps} étapes")
    for step in plan.steps:
        print(f"  {step.id}. {step.title}")
        print(f"     → {step.description[:80]}...")

    # Exécute le plan
    dispatcher = Dispatcher(workspace=workspace, max_retries_per_step=3)
    result = await dispatcher.execute_plan(plan)

    print(f"\n📊 Résultat final:")
    print(f"   Status: {result.status.value}")
    print(f"   Réussies: {result.completed_steps}")
    print(f"   Échouées: {result.failed_steps}")

    # Vérifie les fichiers créés
    import os
    print(f"\n📁 Fichiers dans le workspace:")
    for f in os.listdir(workspace):
        print(f"   - {f}")

    return result


if __name__ == "__main__":
    asyncio.run(test_dispatcher())
