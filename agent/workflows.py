"""Workflows - Templates de travail pour différents types de tâches"""

from dataclasses import dataclass, field
from typing import List, Callable, Optional
from enum import Enum


class PhaseType(Enum):
    """Types de phases dans un workflow"""
    RESEARCH = "research"        # Recherche d'informations
    STRUCTURE = "structure"      # Planification/structure
    CREATE = "create"            # Création de contenu
    ENHANCE = "enhance"          # Amélioration (graphes, tableaux)
    VERIFY = "verify"            # Vérification/compilation
    ITERATE = "iterate"          # Phase itérative (boucle)


@dataclass
class WorkflowPhase:
    """Une phase de travail"""
    name: str
    phase_type: PhaseType
    goal: str                               # Objectif de cette phase
    instructions: str                       # Instructions détaillées
    required_tools: List[str] = field(default_factory=list)
    can_iterate: bool = False               # Phase peut boucler
    max_iterations: int = 5                 # Max itérations si can_iterate
    success_criteria: str = ""              # Comment savoir si c'est fini
    
    def to_prompt(self, context: str = "") -> str:
        """Génère le prompt pour cette phase"""
        prompt = f"""## Phase: {self.name} ({self.phase_type.value})

### Objectif
{self.goal}

### Instructions
{self.instructions}

### Outils disponibles
{', '.join(self.required_tools)}

### Critères de succès
{self.success_criteria}
"""
        if context:
            prompt += f"\n### Contexte actuel\n{context}"
        
        return prompt


@dataclass
class Workflow:
    """Template de workflow complet"""
    name: str
    description: str
    phases: List[WorkflowPhase]
    
    def get_phase(self, name: str) -> Optional[WorkflowPhase]:
        """Récupère une phase par son nom"""
        for phase in self.phases:
            if phase.name == name:
                return phase
        return None


# =============================================================================
# WORKFLOW: DOCUMENT (Rapports, LaTeX, articles)
# =============================================================================

DOCUMENT_WORKFLOW = Workflow(
    name="Document Generation",
    description="Workflow pour créer des rapports, articles et documents structurés",
    phases=[
        WorkflowPhase(
            name="Recherche initiale",
            phase_type=PhaseType.RESEARCH,
            goal="Collecter des informations sur le sujet avant d'écrire",
            instructions="""Tu dois faire des recherches approfondies sur le sujet AVANT de commencer à écrire.

AVANT de faire une recherche, vérifie ta MÉMOIRE:
- Si tu as déjà fait cette recherche, NE la refais PAS
- Fais des recherches DIFFÉRENTES à chaque itération

Types de recherches à faire (une par itération):
1. Recherche générale: "classement IA 2025"
2. Recherche spécifique: "GPT-4 vs Claude vs Gemini benchmark 2025"
3. Recherche données: "AI model performance statistics 2025"
4. Deepsearch pour Wikipedia/détails: utilise deepsearch pour infos structurées

RÈGLES:
- Utilise **search** pour des recherches rapides (3-5 résultats)
- Utilise **deepsearch** pour des recherches approfondies (Wikipedia, etc.)
- Maximum 4-5 recherches au total
- Après 3+ recherches réussies, marque la phase comme "done"

Marque "is_phase_complete": true quand tu as assez d'informations.""",
            required_tools=["search", "deepsearch", "scrape"],
            can_iterate=True,
            max_iterations=5,
            success_criteria="Au moins 3 recherches DIFFÉRENTES effectuées avec des données exploitables"
        ),
        
        WorkflowPhase(
            name="Structure du document",
            phase_type=PhaseType.STRUCTURE,
            goal="Définir le plan et la structure du document",
            instructions="""Crée la structure du document basée sur tes recherches:

1. D'ABORD, installe les dépendances LaTeX si nécessaire:
   apt-get update && apt-get install -y texlive-latex-base texlive-latex-extra texlive-fonts-recommended

2. Crée le document LaTeX COMPLET avec:
   - \\documentclass et tous les \\usepackage nécessaires (graphicx, tikz, pgfplots, etc.)
   - \\title, \\author, \\date
   - \\begin{document} et \\maketitle
   - Toutes les sections avec des paragraphes de contenu RÉEL basés sur tes recherches
   - \\end{document} à la fin

3. UTILISE LES DONNÉES de tes recherches pour écrire du VRAI contenu dans chaque section

IMPORTANT:
- Le document doit être COMPLET et COMPILABLE dès cette phase
- Inclus du VRAI contenu basé sur tes recherches, pas des placeholders
- N'oublie JAMAIS \\end{document}""",
            required_tools=["terminal"],
            success_criteria="Document LaTeX complet créé avec \\end{document} et contenu réel"
        ),
        
        WorkflowPhase(
            name="Rédaction des sections",
            phase_type=PhaseType.ITERATE,
            goal="Écrire le contenu de chaque section du document",
            instructions="""Pour CHAQUE section du document LaTeX:

1. D'ABORD, vérifie le contenu actuel avec: cat rapport.tex
2. Identifie quelle section doit être complétée ENSUITE
3. N'ajoute PAS une section qui existe déjà!
4. Rédige le contenu en utilisant tes données de recherche
5. Ajoute au fichier .tex (PAS .md!)

IMPORTANT - Syntaxe heredoc:
- Remplace les apostrophes ' par \\textquotesingle{} dans le texte LaTeX
- Ou utilise des guillemets doubles " au lieu de simples '
- Exemple: "l'intelligence" devient "l\\textquotesingle{}intelligence" ou "l'intelligence" (guillemets)

EXEMPLE de commande correcte:
```
cat >> rapport.tex << 'EOF'
\\section{Introduction}
L intelligence artificielle en 2025...
EOF
```

APRÈS chaque ajout: vérifie avec `tail -20 rapport.tex`

Marque la phase comme "done" quand TOUTES les sections sont complètes.""",
            required_tools=["terminal", "search"],
            can_iterate=True,
            max_iterations=10,
            success_criteria="Toutes les sections ont du contenu rédigé et vérifié"
        ),
        
        WorkflowPhase(
            name="Ajout des éléments visuels",
            phase_type=PhaseType.ENHANCE,
            goal="Ajouter graphiques, tableaux et images au document",
            instructions="""Enrichis le document avec des éléments visuels:

1. Crée des graphiques avec TikZ/pgfplots ou matplotlib
2. Ajoute des tableaux de données
3. Intègre les éléments dans le document

Pour les graphiques LaTeX, utilise pgfplots:
\\begin{tikzpicture}
\\begin{axis}[...]
\\addplot coordinates {...};
\\end{axis}
\\end{tikzpicture}

Pour matplotlib, génère des images PNG puis inclus-les.""",
            required_tools=["terminal"],
            can_iterate=True,
            max_iterations=5,
            success_criteria="Au moins un graphique ou tableau ajouté"
        ),
        
        WorkflowPhase(
            name="Compilation et vérification",
            phase_type=PhaseType.VERIFY,
            goal="Compiler le document et corriger les erreurs",
            instructions="""Compile le document et vérifie le résultat:

1. Exécute pdflatex (ou autre compilateur)
2. Si erreurs, analyse le log et corrige
3. Recompile jusqu'à succès
4. Vérifie que le PDF est généré

Commandes utiles:
- pdflatex -interaction=nonstopmode document.tex
- cat document.log | grep -i error
- ls -la *.pdf""",
            required_tools=["terminal"],
            success_criteria="PDF généré sans erreurs"
        )
    ]
)


# =============================================================================
# WORKFLOW: CODE (Développement, scripts)
# =============================================================================

CODE_WORKFLOW = Workflow(
    name="Code Development",
    description="Workflow pour le développement de code et applications",
    phases=[
        WorkflowPhase(
            name="Analyse des requis",
            phase_type=PhaseType.RESEARCH,
            goal="Comprendre ce qui doit être développé",
            instructions="""Analyse la demande de développement:

1. Identifie les fonctionnalités requises
2. Recherche des exemples de code similaires si besoin
3. Identifie les dépendances nécessaires
4. Planifie l'architecture (fichiers, modules)""",
            required_tools=["search"],
            success_criteria="Liste claire des fonctionnalités et dépendances"
        ),
        
        WorkflowPhase(
            name="Setup environnement",
            phase_type=PhaseType.CREATE,
            goal="Préparer l'environnement de développement",
            instructions="""Configure l'environnement:

1. Crée la structure de dossiers si nécessaire
2. Installe les dépendances (pip install, apt-get, etc.)
3. Crée les fichiers de configuration (requirements.txt, etc.)""",
            required_tools=["terminal"],
            success_criteria="Environnement prêt, dépendances installées"
        ),
        
        WorkflowPhase(
            name="Implémentation",
            phase_type=PhaseType.ITERATE,
            goal="Écrire le code composant par composant",
            instructions="""Développe le code de manière itérative:

1. Implémente un composant/fonction à la fois
2. Teste chaque composant après l'avoir écrit
3. Corrige les erreurs avant de passer au suivant
4. Intègre les composants progressivement

IMPORTANT:
- Vérifie toujours que le fichier a été créé (cat, ls)
- Teste le code après chaque modification significative
- N'écris pas tout le code d'un coup""",
            required_tools=["terminal"],
            can_iterate=True,
            max_iterations=15,
            success_criteria="Toutes les fonctionnalités implémentées"
        ),
        
        WorkflowPhase(
            name="Tests et validation",
            phase_type=PhaseType.VERIFY,
            goal="Tester le code et valider le fonctionnement",
            instructions="""Teste le code:

1. Exécute le programme principal
2. Teste les cas d'utilisation demandés
3. Vérifie les cas limites
4. Corrige les bugs trouvés""",
            required_tools=["terminal"],
            success_criteria="Programme fonctionne correctement"
        )
    ]
)


# =============================================================================
# WORKFLOW: RESEARCH (Recherche pure)
# =============================================================================

RESEARCH_WORKFLOW = Workflow(
    name="Research",
    description="Workflow pour la recherche d'informations",
    phases=[
        WorkflowPhase(
            name="Recherche large",
            phase_type=PhaseType.RESEARCH,
            goal="Collecter des informations générales",
            instructions="""Fais une recherche large:

1. Recherches générales avec search
2. Recherches approfondies avec deepsearch
3. Extraction de pages spécifiques avec scrape""",
            required_tools=["search", "deepsearch", "scrape"],
            can_iterate=True,
            max_iterations=10,
            success_criteria="Informations complètes collectées"
        ),
        
        WorkflowPhase(
            name="Synthèse",
            phase_type=PhaseType.CREATE,
            goal="Synthétiser les informations trouvées",
            instructions="""Crée une synthèse des informations:

1. Organise les informations par thème
2. Crée un fichier de synthèse (markdown, txt, etc.)
3. Présente les conclusions""",
            required_tools=["terminal"],
            success_criteria="Synthèse créée et sauvegardée"
        )
    ]
)


# =============================================================================
# WORKFLOW: SIMPLE (Tâches simples)
# =============================================================================

SIMPLE_WORKFLOW = Workflow(
    name="Simple Task",
    description="Workflow pour les tâches simples et rapides",
    phases=[
        WorkflowPhase(
            name="Exécution directe",
            phase_type=PhaseType.CREATE,
            goal="Accomplir la tâche directement",
            instructions="""Exécute la tâche demandée:

1. Identifie l'action principale à faire
2. Exécute-la
3. Vérifie le résultat""",
            required_tools=["terminal", "search"],
            success_criteria="Tâche accomplie"
        )
    ]
)


# =============================================================================
# Fonction pour obtenir le workflow approprié
# =============================================================================

def get_workflow_for_task_type(task_type: str) -> Workflow:
    """Retourne le workflow approprié pour un type de tâche"""
    workflows = {
        "document": DOCUMENT_WORKFLOW,
        "code": CODE_WORKFLOW,
        "research": RESEARCH_WORKFLOW,
        "data": DOCUMENT_WORKFLOW,  # Utilise document workflow pour data
        "simple": SIMPLE_WORKFLOW,
        "complex": DOCUMENT_WORKFLOW,  # Par défaut pour complex
    }
    return workflows.get(task_type, SIMPLE_WORKFLOW)


# Test
if __name__ == "__main__":
    workflow = get_workflow_for_task_type("document")
    print(f"Workflow: {workflow.name}")
    print(f"Phases: {len(workflow.phases)}")
    for phase in workflow.phases:
        print(f"\n  - {phase.name} ({phase.phase_type.value})")
        print(f"    Objectif: {phase.goal}")
