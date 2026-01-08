"""Memory - Système de mémoire pour maintenir le contexte à travers les phases"""

from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional
from datetime import datetime
import json


@dataclass
class ResearchResult:
    """Résultat d'une recherche"""
    query: str
    source: str              # search, scrape, deepsearch
    findings: str            # Contenu trouvé
    url: Optional[str] = None
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def to_dict(self) -> dict:
        return {
            "query": self.query,
            "source": self.source,
            "findings": self.findings[:500],  # Tronqué pour les résumés
            "url": self.url,
            "timestamp": self.timestamp
        }


@dataclass
class PhaseResult:
    """Résultat d'une phase de travail"""
    phase_name: str
    status: str              # success, partial, failed
    output: str              # Ce qui a été produit
    files_created: List[str] = field(default_factory=list)
    discoveries: List[str] = field(default_factory=list)  # Nouvelles infos apprises
    
    def to_dict(self) -> dict:
        return {
            "phase_name": self.phase_name,
            "status": self.status,
            "output": self.output,
            "files_created": self.files_created,
            "discoveries": self.discoveries
        }


class TaskMemory:
    """Mémoire persistante pour une tâche complète"""
    
    def __init__(self):
        # Contexte global
        self.task_description: str = ""
        self.task_type: str = ""
        self.subject: str = ""
        
        # Recherches effectuées
        self.research: Dict[str, ResearchResult] = {}
        
        # Fichiers créés
        self.files: Dict[str, str] = {}  # path -> description/content summary
        
        # Données collectées (pour graphes, tableaux)
        self.data: Dict[str, Any] = {}
        
        # Résultats des phases
        self.phase_results: List[PhaseResult] = []
        
        # Décisions prises
        self.decisions: List[str] = []
        
        # Erreurs rencontrées (pour ne pas les répéter)
        self.errors: List[str] = []
        
        # Structure du document (pour les rapports)
        self.document_structure: Dict[str, Any] = {}
    
    def set_task_context(self, description: str, task_type: str, subject: str):
        """Initialise le contexte de la tâche"""
        self.task_description = description
        self.task_type = task_type
        self.subject = subject
    
    def add_research(self, query: str, source: str, findings: str, url: str = None):
        """Ajoute un résultat de recherche"""
        key = f"{source}:{query[:50]}"
        self.research[key] = ResearchResult(
            query=query,
            source=source,
            findings=findings,
            url=url
        )
    
    def get_research_summary(self) -> str:
        """Résume toutes les recherches effectuées"""
        if not self.research:
            return "Aucune recherche effectuée."
        
        summary = "## Recherches effectuées:\n"
        for key, result in self.research.items():
            summary += f"\n### {result.query}\n"
            summary += f"Source: {result.source}\n"
            summary += f"{result.findings[:300]}...\n" if len(result.findings) > 300 else f"{result.findings}\n"
        
        return summary
    
    def add_file(self, path: str, description: str):
        """Enregistre un fichier créé"""
        self.files[path] = description
    
    def add_data(self, key: str, data: Any):
        """Stocke des données (pour graphes, tableaux)"""
        self.data[key] = data
    
    def add_phase_result(self, phase_name: str, status: str, output: str, 
                         files: List[str] = None, discoveries: List[str] = None):
        """Enregistre le résultat d'une phase"""
        self.phase_results.append(PhaseResult(
            phase_name=phase_name,
            status=status,
            output=output,
            files_created=files or [],
            discoveries=discoveries or []
        ))
    
    def add_decision(self, decision: str):
        """Enregistre une décision prise"""
        self.decisions.append(decision)
    
    def add_error(self, error: str):
        """Enregistre une erreur pour ne pas la répéter"""
        if error not in self.errors:
            self.errors.append(error)
    
    def has_error(self, error: str) -> bool:
        """Vérifie si une erreur a déjà été rencontrée"""
        return error in self.errors
    
    def set_document_structure(self, structure: Dict[str, Any]):
        """Définit la structure du document (pour rapports)"""
        self.document_structure = structure
    
    def get_context_for_prompt(self, max_length: int = 2000) -> str:
        """Génère un contexte condensé pour inclure dans les prompts"""
        
        context_parts = []
        
        # Tâche
        context_parts.append(f"## Tâche: {self.task_description[:200]}")
        context_parts.append(f"Type: {self.task_type}, Sujet: {self.subject}")
        
        # Fichiers créés
        if self.files:
            files_str = ", ".join(self.files.keys())
            context_parts.append(f"\n## Fichiers créés: {files_str}")
        
        # Recherches clés
        if self.research:
            context_parts.append("\n## Recherches effectuées:")
            for key, result in list(self.research.items())[:5]:  # Max 5 recherches
                context_parts.append(f"- {result.query}: {result.findings[:100]}...")
        
        # Données collectées
        if self.data:
            context_parts.append(f"\n## Données: {list(self.data.keys())}")
        
        # Phases terminées
        if self.phase_results:
            phases = [f"{p.phase_name}({p.status})" for p in self.phase_results]
            context_parts.append(f"\n## Phases complétées: {', '.join(phases)}")
        
        # Erreurs à éviter
        if self.errors:
            context_parts.append(f"\n## Erreurs à éviter: {self.errors[-3:]}")  # 3 dernières
        
        full_context = "\n".join(context_parts)
        
        # Tronque si trop long
        if len(full_context) > max_length:
            full_context = full_context[:max_length] + "\n[...tronqué]"
        
        return full_context
    
    def to_dict(self) -> dict:
        """Sérialise la mémoire complète"""
        return {
            "task_description": self.task_description,
            "task_type": self.task_type,
            "subject": self.subject,
            "research": {k: v.to_dict() for k, v in self.research.items()},
            "files": self.files,
            "data": self.data,
            "phase_results": [p.to_dict() for p in self.phase_results],
            "decisions": self.decisions,
            "errors": self.errors,
            "document_structure": self.document_structure
        }
    
    def save_to_file(self, path: str):
        """Sauvegarde la mémoire dans un fichier JSON"""
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(self.to_dict(), f, indent=2, ensure_ascii=False)
    
    @classmethod
    def load_from_file(cls, path: str) -> 'TaskMemory':
        """Charge la mémoire depuis un fichier JSON"""
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        memory = cls()
        memory.task_description = data.get("task_description", "")
        memory.task_type = data.get("task_type", "")
        memory.subject = data.get("subject", "")
        memory.files = data.get("files", {})
        memory.data = data.get("data", {})
        memory.decisions = data.get("decisions", [])
        memory.errors = data.get("errors", [])
        memory.document_structure = data.get("document_structure", {})
        
        return memory


# Test
if __name__ == "__main__":
    memory = TaskMemory()
    memory.set_task_context(
        "Créer un rapport LaTeX sur le classement des IA",
        "document",
        "Classement IA 2025"
    )
    
    memory.add_research(
        "AI rankings 2025",
        "search",
        "GPT-4 leads in reasoning, Claude excels in coding..."
    )
    
    memory.add_file("/workspace/report.tex", "Fichier LaTeX principal")
    memory.add_data("ai_scores", {"GPT-4": 92, "Claude": 89, "Gemini": 87})
    
    print(memory.get_context_for_prompt())
