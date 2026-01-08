"""IntelligentOrchestrator - Orchestrateur principal pour l'agent intelligent

Coordonne: TaskAnalyzer → Workflow → IterativeExecutor → Output
"""

import asyncio
from typing import Optional
from dataclasses import dataclass
from enum import Enum

from src.core.config import config, create_session_dir
from src.agents.task_analyzer import TaskAnalyzer, TaskContext, TaskType
from src.core.memory import TaskMemory
from workflows import get_workflow_for_task_type, Workflow
from src.executors.iterative_executor import IterativeExecutor


class Status(Enum):
    """Status de l'orchestrateur"""
    IDLE = "idle"
    ANALYZING = "analyzing"
    EXECUTING = "executing"
    SUCCESS = "success"
    PARTIAL = "partial"
    FAILED = "failed"


@dataclass
class TaskResult:
    """Résultat final d'une tâche"""
    status: Status
    task: str
    workspace: str
    task_context: Optional[TaskContext]
    memory: Optional[TaskMemory]
    phases_completed: int
    phases_total: int
    error: Optional[str] = None
    
    def to_dict(self) -> dict:
        return {
            "status": self.status.value,
            "task": self.task,
            "workspace": self.workspace,
            "task_type": self.task_context.task_type.value if self.task_context else None,
            "subject": self.task_context.subject if self.task_context else None,
            "phases_completed": self.phases_completed,
            "phases_total": self.phases_total,
            "files_created": list(self.memory.files.keys()) if self.memory else [],
            "error": self.error
        }


class IntelligentOrchestrator:
    """Orchestrateur intelligent qui utilise des workflows adaptatifs"""
    
    def __init__(self):
        self.task_analyzer = TaskAnalyzer()
        self.status = Status.IDLE
        self.current_task: Optional[str] = None
        self.workspace: Optional[str] = None
    
    async def run(self, task: str) -> TaskResult:
        """Exécute une tâche de manière intelligente"""
        
        # Crée le workspace
        self.workspace = str(create_session_dir())
        self.current_task = task
        
        # Header
        print(f"\n{'='*70}")
        print(f"🧠 AGENT INTELLIGENT - Nouvelle tâche")
        print(f"{'='*70}")
        print(f"📋 Tâche: {task}")
        print(f"📁 Workspace: {self.workspace}")
        print(f"{'='*70}\n")
        
        # =========================================================
        # PHASE 1: ANALYSE DE LA TÂCHE
        # =========================================================
        self.status = Status.ANALYZING
        print(f"🔍 Étape 1: ANALYSE DE LA TÂCHE...")
        
        try:
            context = await self.task_analyzer.analyze(task)
        except Exception as e:
            print(f"❌ Erreur d'analyse: {e}")
            return TaskResult(
                status=Status.FAILED,
                task=task,
                workspace=self.workspace,
                task_context=None,
                memory=None,
                phases_completed=0,
                phases_total=0,
                error=str(e)
            )
        
        print(f"   ✅ Type détecté: {context.task_type.value}")
        print(f"   📌 Sujet: {context.subject}")
        print(f"   🔑 Topics: {', '.join(context.key_topics[:5])}")
        print(f"   📊 Complexité: {context.complexity}")
        if context.output_format:
            print(f"   📄 Format: {context.output_format}")
        
        # =========================================================
        # PHASE 2: SÉLECTION DU WORKFLOW
        # =========================================================
        print(f"\n📋 Étape 2: SÉLECTION DU WORKFLOW...")
        
        workflow = get_workflow_for_task_type(context.task_type.value)
        print(f"   ✅ Workflow: {workflow.name}")
        print(f"   📝 Phases: {len(workflow.phases)}")
        for i, phase in enumerate(workflow.phases, 1):
            print(f"      {i}. {phase.name} ({phase.phase_type.value})")
        
        # =========================================================
        # PHASE 3: INITIALISATION DE LA MÉMOIRE
        # =========================================================
        print(f"\n🧠 Étape 3: INITIALISATION DE LA MÉMOIRE...")
        
        memory = TaskMemory()
        memory.set_task_context(
            description=task,
            task_type=context.task_type.value,
            subject=context.subject
        )
        
        # Ajoute les topics clés comme points de départ
        for topic in context.key_topics:
            memory.add_decision(f"Topic à rechercher: {topic}")
        
        print(f"   ✅ Mémoire initialisée")
        
        # =========================================================
        # PHASE 4: EXÉCUTION ITÉRATIVE
        # =========================================================
        self.status = Status.EXECUTING
        print(f"\n⚡ Étape 4: EXÉCUTION DES PHASES...")
        print(f"{'='*70}")
        
        phases_completed = 0
        phases_total = len(workflow.phases)
        
        async with IterativeExecutor(self.workspace, memory) as executor:
            for phase in workflow.phases:
                print(f"\n{'='*60}")
                print(f"🚀 Démarrage phase {phases_completed + 1}/{phases_total}: {phase.name}")
                print(f"{'='*60}")
                
                success = await executor.execute_phase(phase)
                
                if success:
                    phases_completed += 1
                    print(f"\n✅ Phase '{phase.name}' terminée avec succès")
                else:
                    print(f"\n⚠️ Phase '{phase.name}' partiellement complétée")
                    # On continue quand même vers les phases suivantes
                
                # Sauvegarde la mémoire après chaque phase
                memory.save_to_file(f"{self.workspace}/memory.json")
        
        # =========================================================
        # RÉSULTAT FINAL
        # =========================================================
        if phases_completed == phases_total:
            self.status = Status.SUCCESS
        elif phases_completed > 0:
            self.status = Status.PARTIAL
        else:
            self.status = Status.FAILED
        
        print(f"\n{'='*70}")
        print(f"🏁 AGENT INTELLIGENT - Terminé")
        print(f"{'='*70}")
        print(f"   Status: {self.status.value}")
        print(f"   Phases complétées: {phases_completed}/{phases_total}")
        print(f"   Fichiers créés: {list(memory.files.keys())}")
        print(f"   Workspace: {self.workspace}")
        print(f"{'='*70}\n")
        
        return TaskResult(
            status=self.status,
            task=task,
            workspace=self.workspace,
            task_context=context,
            memory=memory,
            phases_completed=phases_completed,
            phases_total=phases_total
        )


# Instance globale
intelligent_orchestrator = IntelligentOrchestrator()


async def execute(task: str) -> TaskResult:
    """Interface simple pour exécuter une tâche"""
    return await intelligent_orchestrator.run(task)


# Test
async def test():
    """Test de l'orchestrateur intelligent"""
    result = await execute(
        "Créer moi un rapport en latex avec des graphes pour représenter "
        "des données, le sujet c'est le classement des IA en 2025"
    )
    print(f"\nRésultat: {result.to_dict()}")


if __name__ == "__main__":
    asyncio.run(test())
