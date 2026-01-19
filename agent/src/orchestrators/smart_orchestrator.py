"""SmartOrchestrator - L'orchestrateur intelligent nouvelle génération

Ce module coordonne tout le processus:
1. COMPRENDRE la tâche (ThinkingEngine)
2. DÉCOMPOSER en sous-problèmes
3. EXÉCUTER chaque sous-problème (AdaptiveExecutor)
4. CRITIQUER le résultat
5. ITÉRER si nécessaire

La différence fondamentale avec l'ancien système:
- L'agent RÉFLÉCHIT vraiment au lieu de suivre des workflows fixes
- L'agent s'ADAPTE en temps réel
- L'agent CRITIQUE son propre travail
- L'agent peut ITÉRER pour améliorer
"""

import asyncio
import json
import os
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

from src.core.thinking_engine import ThinkingEngine, Understanding, SubProblem
from src.executors.adaptive_executor import AdaptiveExecutor, SubProblemResult, ActionStatus, SmartMemory
from src.core.config import config, create_session_dir


class OrchestratorStatus(Enum):
    """Status de l'orchestrateur"""
    IDLE = "idle"
    UNDERSTANDING = "understanding"
    DECOMPOSING = "decomposing"
    EXECUTING = "executing"
    CRITIQUING = "critiquing"
    IMPROVING = "improving"
    SUCCESS = "success"
    PARTIAL = "partial"
    FAILED = "failed"


@dataclass
class ExecutionResult:
    """Résultat final de l'exécution"""
    status: OrchestratorStatus
    task: str
    workspace: str
    understanding: Optional[Understanding]
    subproblems_total: int
    subproblems_completed: int
    files_created: List[str]
    quality_score: float
    critique: Optional[Dict[str, Any]]
    iterations: int
    total_duration_seconds: float
    errors: List[str]

    def to_dict(self) -> dict:
        return {
            "status": self.status.value,
            "task": self.task,
            "workspace": self.workspace,
            "understanding": self.understanding.to_dict() if self.understanding else None,
            "subproblems_total": self.subproblems_total,
            "subproblems_completed": self.subproblems_completed,
            "files_created": self.files_created,
            "quality_score": self.quality_score,
            "critique": self.critique,
            "iterations": self.iterations,
            "total_duration_seconds": self.total_duration_seconds,
            "errors": self.errors
        }


class SmartOrchestrator:
    """Orchestrateur intelligent qui pense avant d'agir"""

    def __init__(
        self,
        min_quality_score: float = 6.0,
        max_iterations: int = 5,  # Augmenté de 3 à 5 pour permettre plus d'améliorations
        auto_improve: bool = True
    ):
        self.min_quality_score = min_quality_score
        self.max_iterations = max_iterations
        self.auto_improve = auto_improve

        self.status = OrchestratorStatus.IDLE
        self.workspace: Optional[str] = None
        self.thinking: Optional[ThinkingEngine] = None
        self.memory: Optional[SmartMemory] = None

    async def run(self, task: str) -> ExecutionResult:
        """Exécute une tâche de manière intelligente"""

        start_time = datetime.now()
        errors = []
        iteration = 0
        quality_score = 0.0
        critique = None
        all_files = []

        # Crée le workspace
        self.workspace = str(create_session_dir())

        # Header
        print("\n" + "="*70)
        print("🧠 SMART ORCHESTRATOR - Agent Intelligent v2.0")
        print("="*70)
        print(f"📋 Tâche: {task}")
        print(f"📁 Workspace: {self.workspace}")
        print(f"🎯 Qualité minimum: {self.min_quality_score}/10")
        print(f"🔄 Max itérations: {self.max_iterations}")
        print("="*70)

        # Initialise le ThinkingEngine
        self.thinking = ThinkingEngine()

        # =========================================================
        # PHASE 1: COMPRENDRE LA TÂCHE
        # =========================================================
        self.status = OrchestratorStatus.UNDERSTANDING
        print(f"\n{'🔵'*3} PHASE 1: COMPRÉHENSION {'🔵'*3}")

        try:
            understanding = await self.thinking.understand(task)
        except Exception as e:
            print(f"❌ Erreur de compréhension: {e}")
            errors.append(f"Understanding error: {e}")
            return ExecutionResult(
                status=OrchestratorStatus.FAILED,
                task=task,
                workspace=self.workspace,
                understanding=None,
                subproblems_total=0,
                subproblems_completed=0,
                files_created=[],
                quality_score=0,
                critique=None,
                iterations=0,
                total_duration_seconds=(datetime.now() - start_time).total_seconds(),
                errors=errors
            )

        # =========================================================
        # PHASE 2: DÉCOMPOSER EN SOUS-PROBLÈMES
        # =========================================================
        self.status = OrchestratorStatus.DECOMPOSING
        print(f"\n{'🔵'*3} PHASE 2: DÉCOMPOSITION {'🔵'*3}")

        try:
            subproblems = await self.thinking.decompose()
        except Exception as e:
            print(f"❌ Erreur de décomposition: {e}")
            errors.append(f"Decomposition error: {e}")
            return ExecutionResult(
                status=OrchestratorStatus.FAILED,
                task=task,
                workspace=self.workspace,
                understanding=understanding,
                subproblems_total=0,
                subproblems_completed=0,
                files_created=[],
                quality_score=0,
                critique=None,
                iterations=0,
                total_duration_seconds=(datetime.now() - start_time).total_seconds(),
                errors=errors
            )

        # =========================================================
        # BOUCLE D'ITÉRATION PRINCIPALE
        # =========================================================
        while iteration < self.max_iterations:
            iteration += 1
            print(f"\n{'🟢'*3} ITÉRATION {iteration}/{self.max_iterations} {'🟢'*3}")

            # =========================================================
            # PHASE 3: EXÉCUTER LES SOUS-PROBLÈMES
            # =========================================================
            self.status = OrchestratorStatus.EXECUTING
            print(f"\n{'🔵'*3} PHASE 3: EXÉCUTION {'🔵'*3}")

            subproblem_results = []
            completed_ids = set()

            async with AdaptiveExecutor(self.workspace) as executor:
                # Exécute les sous-problèmes dans l'ordre des dépendances
                execution_order = self._get_execution_order(subproblems, completed_ids)

                for sp in execution_order:
                    # Vérifie les dépendances
                    if not all(dep in completed_ids for dep in sp.dependencies):
                        print(f"\n⏭️  Skip {sp.id} - dépendances non satisfaites")
                        continue

                    print(f"\n{'─'*60}")
                    print(f"▶️  Exécution: [{sp.id}] {sp.title}")

                    result = await executor.execute_subproblem(sp, understanding)
                    subproblem_results.append(result)

                    if result.status == ActionStatus.SUCCESS:
                        completed_ids.add(sp.id)
                        all_files.extend(result.files_created)
                    else:
                        errors.append(f"{sp.id}: {result.output}")

                # Récupère la mémoire de l'exécuteur
                self.memory = executor.memory

            subproblems_completed = len(completed_ids)
            print(f"\n📊 Sous-problèmes complétés: {subproblems_completed}/{len(subproblems)}")

            # =========================================================
            # PHASE 4: CRITIQUER LE RÉSULTAT
            # =========================================================
            self.status = OrchestratorStatus.CRITIQUING
            print(f"\n{'🔵'*3} PHASE 4: CRITIQUE {'🔵'*3}")

            # Prépare le résumé du travail produit
            work_summary = self._summarize_work(subproblem_results, all_files)

            try:
                critique = await self.thinking.critique(
                    task=task,
                    success_criteria=understanding.success_criteria,
                    work_produced=work_summary,
                    files_created={f: "Fichier créé" for f in all_files}
                )
                quality_score = critique.get("score", 0)
            except Exception as e:
                print(f"⚠️ Erreur de critique: {e}")
                quality_score = 5.0  # Score par défaut si critique échoue
                critique = {"error": str(e)}

            # =========================================================
            # DÉCISION: CONTINUER OU ARRÊTER?
            # =========================================================
            print(f"\n📈 Score de qualité: {quality_score}/10")

            if quality_score >= self.min_quality_score:
                print(f"✅ Qualité suffisante atteinte!")
                break

            if not self.auto_improve:
                print(f"⚠️ Auto-amélioration désactivée")
                break

            if iteration >= self.max_iterations:
                print(f"⚠️ Maximum d'itérations atteint")
                break

            # =========================================================
            # PHASE 5: AMÉLIORATION (si nécessaire)
            # =========================================================
            self.status = OrchestratorStatus.IMPROVING
            print(f"\n{'🔵'*3} PHASE 5: AMÉLIORATION {'🔵'*3}")

            should_improve = critique.get("should_improve", False)
            improvement_priority = critique.get("improvement_priority", [])

            if should_improve and improvement_priority:
                print(f"🔧 Améliorations à faire:")
                for i, imp in enumerate(improvement_priority[:3], 1):
                    print(f"   {i}. {imp}")

                # Adapte le plan
                try:
                    adaptation = await self.thinking.adapt(
                        initial_plan=json.dumps([sp.to_dict() for sp in subproblems], ensure_ascii=False),
                        work_done=work_summary,
                        feedback=critique,
                        problems=critique.get("weaknesses", []) + critique.get("missing_elements", [])
                    )

                    strategy = adaptation.get("strategy", "fix")
                    print(f"📋 Stratégie: {strategy}")

                    # Si la stratégie est "restart", on recommence avec de nouveaux sous-problèmes
                    if strategy == "restart":
                        print("🔄 Redémarrage avec nouvelle approche...")
                        subproblems = await self.thinking.decompose()
                        completed_ids = set()
                    # Sinon on continue avec les mêmes sous-problèmes

                except Exception as e:
                    print(f"⚠️ Erreur d'adaptation: {e}")
                    errors.append(f"Adaptation error: {e}")
            else:
                print(f"ℹ️ Pas d'amélioration suggérée")
                break

        # =========================================================
        # RÉSULTAT FINAL
        # =========================================================
        duration = (datetime.now() - start_time).total_seconds()

        # Détermine le status final
        if quality_score >= self.min_quality_score:
            final_status = OrchestratorStatus.SUCCESS
        elif subproblems_completed > 0:
            final_status = OrchestratorStatus.PARTIAL
        else:
            final_status = OrchestratorStatus.FAILED

        # Sauvegarde le rapport final
        self._save_final_report(
            task, understanding, subproblems, critique, quality_score, all_files, errors, duration
        )

        # Affiche le résumé
        print("\n" + "="*70)
        print("🏁 SMART ORCHESTRATOR - Terminé")
        print("="*70)
        print(f"   Status: {final_status.value}")
        print(f"   Qualité: {quality_score}/10")
        print(f"   Itérations: {iteration}")
        print(f"   Sous-problèmes: {subproblems_completed}/{len(subproblems)}")
        print(f"   Fichiers créés: {len(all_files)}")
        print(f"   Durée: {duration:.1f}s")
        print(f"   Workspace: {self.workspace}")
        print("="*70)

        return ExecutionResult(
            status=final_status,
            task=task,
            workspace=self.workspace,
            understanding=understanding,
            subproblems_total=len(subproblems),
            subproblems_completed=subproblems_completed,
            files_created=list(set(all_files)),
            quality_score=quality_score,
            critique=critique,
            iterations=iteration,
            total_duration_seconds=duration,
            errors=errors
        )

    def _get_execution_order(
        self,
        subproblems: List[SubProblem],
        completed_ids: set
    ) -> List[SubProblem]:
        """Retourne les sous-problèmes dans l'ordre d'exécution (respect des dépendances)"""
        ordered = []
        remaining = [sp for sp in subproblems if sp.id not in completed_ids]

        while remaining:
            # Trouve les sous-problèmes dont toutes les dépendances sont satisfaites
            ready = [
                sp for sp in remaining
                if all(dep in completed_ids or dep in [o.id for o in ordered] for dep in sp.dependencies)
            ]

            if not ready:
                # Cycle de dépendances ou tous bloqués - ajoute le reste
                ordered.extend(remaining)
                break

            # Ajoute les prêts et les retire des restants
            for sp in ready:
                if sp not in ordered:
                    ordered.append(sp)
            remaining = [sp for sp in remaining if sp not in ordered]

        return ordered

    def _summarize_work(
        self,
        results: List[SubProblemResult],
        files: List[str]
    ) -> str:
        """Génère un résumé du travail accompli"""
        summary_parts = []

        # Résumé des sous-problèmes
        summary_parts.append("## Sous-problèmes exécutés")
        for r in results:
            status_emoji = "✅" if r.status == ActionStatus.SUCCESS else "❌"
            summary_parts.append(f"- {status_emoji} {r.subproblem_id}: {r.output[:100]}")

        # Fichiers créés
        if files:
            summary_parts.append("\n## Fichiers créés")
            for f in set(files):
                summary_parts.append(f"- {f}")

        return "\n".join(summary_parts)

    def _save_final_report(
        self,
        task: str,
        understanding: Understanding,
        subproblems: List[SubProblem],
        critique: Optional[Dict],
        quality_score: float,
        files: List[str],
        errors: List[str],
        duration: float
    ):
        """Sauvegarde un rapport final de l'exécution"""
        report = {
            "task": task,
            "timestamp": datetime.now().isoformat(),
            "duration_seconds": duration,
            "quality_score": quality_score,
            "understanding": understanding.to_dict() if understanding else None,
            "subproblems": [sp.to_dict() for sp in subproblems],
            "critique": critique,
            "files_created": list(set(files)),
            "errors": errors,
            "thinking_log": self.thinking.export_thoughts() if self.thinking else []
        }

        report_path = os.path.join(self.workspace, "execution_report.json")
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)

        print(f"\n📄 Rapport sauvegardé: {report_path}")


# Interface simple
async def execute(task: str, **kwargs) -> ExecutionResult:
    """Interface simple pour exécuter une tâche"""
    orchestrator = SmartOrchestrator(**kwargs)
    return await orchestrator.run(task)


# Test
async def test_orchestrator():
    """Test du SmartOrchestrator"""

    # Test avec une tâche simple
    result = await execute(
        "Créer un script Python qui calcule les nombres premiers jusqu'à 100 et les affiche",
        min_quality_score=5.0,
        max_iterations=2,
        auto_improve=True
    )

    print(f"\n\nRésultat final:")
    print(json.dumps(result.to_dict(), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    asyncio.run(test_orchestrator())
