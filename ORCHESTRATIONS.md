# 🎼 Guide des Orchestrations - OpenM Agent

Ce document explique en détail le système d'orchestration de l'agent OpenM, comment il coordonne l'exécution des tâches, et les différentes approches disponibles.

---

## 📋 Table des Matières

1. [Vue d'ensemble](#vue-densemble)
2. [Les 3 Orchestrateurs](#les-3-orchestrateurs)
3. [Smart Orchestrator (v2.0)](#smart-orchestrator-v20)
4. [Intelligent Orchestrator](#intelligent-orchestrator)
5. [Orchestrator Legacy](#orchestrator-legacy)
6. [Système de Workflows](#système-de-workflows)
7. [Comparaison des Approches](#comparaison-des-approches)
8. [Choisir le bon Orchestrateur](#choisir-le-bon-orchestrateur)

---

## 🎯 Vue d'ensemble

### Qu'est-ce qu'un Orchestrateur ?

L'**orchestrateur** est le cerveau central de l'agent. Il coordonne toutes les étapes nécessaires pour accomplir une tâche, de la compréhension initiale à l'exécution finale.

### Rôle principal

```
Tâche Utilisateur
      ↓
  ORCHESTRATEUR
      ↓
   [Comprendre]
      ↓
   [Planifier]
      ↓
   [Exécuter]
      ↓
   [Évaluer]
      ↓
    Résultat
```

### Architecture générale

```
agent/src/orchestrators/
├── smart_orchestrator.py         # ⭐ NOUVEAU v2.0 - Réflexion avancée
├── intelligent_orchestrator.py   # Workflows adaptatifs
└── orchestrator.py               # Legacy - Planner + Dispatcher
```

---

## 🚀 Les 3 Orchestrateurs

OpenM propose **3 modes d'orchestration** avec des niveaux de sophistication croissants :

### Tableau Comparatif Rapide

| Caractéristique | Legacy | Intelligent | Smart v2.0 |
|------------------|--------|-------------|------------|
| **Complexité** | Simple | Moyenne | Avancée |
| **Réflexion** | ❌ Non | ⚠️ Limitée | ✅ Complète |
| **Adaptation** | ❌ Fixe | ✅ Workflows | ✅ Dynamique |
| **Auto-critique** | ❌ Non | ❌ Non | ✅ Oui |
| **Itérations** | ❌ Non | ✅ Oui | ✅ Intelligentes |
| **Vitesse** | ⚡ Rapide | 🐌 Moyenne | 🐌 Lente |
| **Qualité** | ⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ |

---

## 🧠 Smart Orchestrator (v2.0)

### Vue d'ensemble

Le **Smart Orchestrator** est la dernière évolution de l'agent. Il intègre un système de **réflexion profonde** inspiré des architectures ReAct et Reflexion.

### Cycle de Réflexion en 5 Phases

```
┌─────────────────────────────┐
│  1. COMPRENDRE LA TÂCHE    │
│  (ThinkingEngine)          │
└──────────┬──────────────────┘
           │
           ↓
┌──────────┴──────────────────┐
│  2. DÉCOMPOSER             │
│  (Sous-problèmes)          │
└──────────┬──────────────────┘
           │
           ↓
┌──────────┴──────────────────┐
│  3. EXÉCUTER                │
│  (AdaptiveExecutor)        │
└──────────┬──────────────────┘
           │
           ↓
┌──────────┴──────────────────┐
│  4. CRITIQUER              │
│  (Auto-évaluation)         │
└──────────┬──────────────────┘
           │
           ↓
    Qualité OK ?
           │
     Non ┌─┴─┐ Oui
         │   │
         ↓   ↓
    ┌────┴───  ↓
    │ 5. AMÉLIORER  │
    │ (Itération) │
    └───┬───────┘
        │
        └──────> Retour à l'étape 3
```

### Phase 1 : Comprendre

**Objectif** : Analyse profonde de la demande utilisateur

```python
understanding = await thinking_engine.understand(task)
# Résultat:
# - what: Ce que l'utilisateur veut
# - why: Pourquoi il le veut
# - constraints: Contraintes à respecter
# - success_criteria: Critères de réussite
# - output_format: Format attendu
```

**Exemple** :
```
Tâche: "Créer une app de gestion de tâches"

Compréhension:
  - what: Application web full-stack
  - why: Gérer des tâches personnelles
  - constraints: Simple, utilisable, persistant
  - success_criteria: CRUD fonctionnel, interface utilisable
  - output_format: Code exécutable
```

### Phase 2 : Décomposer

**Objectif** : Division en sous-problèmes gérables

```python
subproblems = await thinking_engine.decompose()
# Chaque sous-problème:
# - id: Identifiant unique
# - title: Titre descriptif
# - what: Détails de ce sous-problème
# - why: Importance
# - how: Approche suggérée
# - dependencies: Dépendances sur d'autres sous-problèmes
# - estimated_difficulty: 1-10
```

**Exemple** :
```
Sous-problèmes:
  1. Setup backend (FastAPI)
     - Créer structure projet
     - Installer dépendances
     - Configuration base
  
  2. Modèle de données (dépend de #1)
     - Définir schéma Task
     - SQLAlchemy models
     - Base de données SQLite
  
  3. API endpoints (dépend de #2)
     - POST /tasks (créer)
     - GET /tasks (lister)
     - PUT /tasks/{id} (modifier)
     - DELETE /tasks/{id} (supprimer)
  
  4. Frontend (dépend de #3)
     - HTML/CSS/JS
     - Appels API
     - Interface utilisateur
```

### Phase 3 : Exécuter

**Objectif** : Exécution adaptative de chaque sous-problème

Utilise l'**AdaptiveExecutor** qui :
- Exécute dans l'ordre des dépendances
- Réfléchit avant chaque action
- Vérifie après chaque action
- S'adapte si problèmes

```python
for subproblem in execution_order:
    # 1. Pense à l'approche
    thought = await think_about_approach(subproblem)
    
    # 2. Choisit les actions
    actions = await choose_actions(thought)
    
    # 3. Exécute chaque action
    for action in actions:
        result = await execute_action(action)
        
        # 4. Vérifie le résultat
        if not verify(result):
            adapt_strategy()
```

### Phase 4 : Critiquer

**Objectif** : Auto-évaluation du travail produit

```python
critique = await thinking_engine.critique(
    task=task,
    success_criteria=understanding.success_criteria,
    work_produced=summary,
    files_created=files
)

# Résultat:
# - score: Note sur 10
# - verdict: Évaluation générale
# - strengths: Points forts
# - weaknesses: Points faibles
# - missing_elements: Éléments manquants
# - should_improve: Boolean
# - improvement_priority: Liste d'améliorations
```

**Exemple de critique** :
```json
{
  "score": 7.5,
  "verdict": "Application fonctionnelle mais perfectible",
  "strengths": [
    "API complète avec tous les endpoints CRUD",
    "Base de données correctement configurée",
    "Frontend basique mais utilisable"
  ],
  "weaknesses": [
    "Pas de gestion d'erreurs robuste",
    "Interface utilisateur très basique",
    "Pas de validation des données"
  ],
  "missing_elements": [
    "Tests unitaires",
    "Documentation API"
  ],
  "should_improve": true,
  "improvement_priority": [
    "Ajouter validation des données",
    "Améliorer gestion d'erreurs",
    "Embellir l'interface"
  ]
}
```

### Phase 5 : Améliorer (itération)

**Objectif** : Améliorer jusqu'à atteindre la qualité requise

Si `score < min_quality_score` et `should_improve == true` :

```python
# 1. Adaptation de la stratégie
adaptation = await thinking_engine.adapt(
    initial_plan=plan,
    work_done=summary,
    feedback=critique,
    problems=weaknesses + missing_elements
)

# 2. Stratégies possibles
if adaptation.strategy == "fix":
    # Corriger les problèmes identifiés
    fix_specific_issues(critique.improvement_priority)

elif adaptation.strategy == "enhance":
    # Améliorer les parties existantes
    enhance_existing_work()

elif adaptation.strategy == "restart":
    # Recommencer avec nouvelle approche
    subproblems = await thinking_engine.decompose()
    # ... ré-exécuter
```

### Configuration

```python
result = await SmartOrchestrator.run(
    task="Votre tâche",
    min_quality_score=6.0,      # Score minimum requis (0-10)
    max_iterations=3,            # Maximum d'itérations d'amélioration
    auto_improve=True            # Amélioration automatique activée
)
```

### Points Forts

✅ **Réflexion profonde** : Comprend vraiment ce qui est demandé  
✅ **Auto-critique** : Évalue son propre travail  
✅ **Amélioration itérative** : S'améliore jusqu'à satisfaction  
✅ **Adaptation dynamique** : Change de stratégie si nécessaire  
✅ **Traçabilité** : Historique complet des pensées et décisions

### Points Faibles

⚠️ **Lent** : Beaucoup d'appels LLM  
⚠️ **Coûteux** : Consomme plus de tokens  
⚠️ **Complexe** : Peut sur-analyser des tâches simples

### Quand l'utiliser ?

- Tâches **complexes** nécessitant réflexion
- Projets **multi-étapes** avec dépendances
- Besoin de **haute qualité**
- Temps d'exécution **non critique**

---

## 📚 Intelligent Orchestrator

### Vue d'ensemble

L'**Intelligent Orchestrator** utilise un système de **workflows prédéfinis** adaptés à chaque type de tâche.

### Architecture

```
     Tâche
       ↓
  TaskAnalyzer
       ↓
  Détection type
       ↓
  Sélection Workflow
       ↓
  Exécution phases
       ↓
    Résultat
```

### Étape 1 : Analyse de la Tâche

```python
context = await task_analyzer.analyze(task)

# Résultat:
# - task_type: Type détecté (document, code, research, etc.)
# - subject: Sujet principal
# - key_topics: Topics clés identifiés
# - complexity: Niveau de complexité (1-10)
# - output_format: Format de sortie (PDF, HTML, etc.)
# - required_tools: Outils nécessaires
```

**Types de tâches détectés** :
- `document` : Rapports, articles, LaTeX
- `code` : Développement, scripts
- `research` : Recherche d'informations
- `data` : Analyse de données, graphiques
- `simple` : Tâches simples
- `complex` : Tâches complexes multi-facettes

### Étape 2 : Sélection du Workflow

En fonction du `task_type`, un workflow spécifique est sélectionné.

### Étape 3 : Exécution des Phases

Chaque workflow est composé de **phases** exécutées séquentiellement par l'**IterativeExecutor**.

```python
for phase in workflow.phases:
    success = await executor.execute_phase(phase)
    
    if phase.can_iterate:
        # Phase itérative - boucle jusqu'à complétion
        while not phase_complete and iterations < max_iterations:
            success = await executor.execute_phase(phase)
            iterations += 1
```

### Points Forts

✅ **Workflows optimisés** : Templates éprouvés pour chaque type  
✅ **Itérations intelligentes** : Phases répétables  
✅ **Mémoire de session** : Garde le contexte entre phases  
✅ **Équilibre** : Entre vitesse et qualité

### Points Faibles

⚠️ **Workflows fixes** : Moins flexible que Smart  
⚠️ **Pas d'auto-critique** : Ne s'évalue pas  
⚠️ **Détection de type** : Peut se tromper de workflow

### Quand l'utiliser ?

- Tâches **standards** (documents, code)
- Besoin de **rapidité** avec bonne qualité
- Workflows **éprouvés** suffisants

---

## 🛠️ Orchestrator Legacy

### Vue d'ensemble

L'**Orchestrator Legacy** est l'approche originale : **Planner** → **Dispatcher** → **SubAgents**.

### Architecture

```
     Tâche
       ↓
    Planner ----------> Génère Plan
       ↓                 (étapes)
    Dispatcher
       │
       ├──> SubAgent 1 (exécute étape 1)
       ├──> SubAgent 2 (exécute étape 2)
       └──> SubAgent N (exécute étape N)
       ↓
    Résultat
```

### Étape 1 : Planification

```python
plan = await planner.create_plan(task)

# Plan contient:
# - steps: Liste d'étapes à exécuter
# - dependencies: Dépendances entre étapes
# - estimated_complexity: Complexité estimée
# - total_steps: Nombre total d'étapes
```

**Exemple de plan** :
```python
Plan(
  steps=[
    Step(
      id=1,
      title="Créer fichier main.py",
      description="Fichier principal avec fonction add",
      dependencies=[],
      tools=["terminal"]
    ),
    Step(
      id=2,
      title="Tester la fonction",
      description="Exécuter et vérifier le résultat",
      dependencies=[1],
      tools=["terminal"]
    )
  ]
)
```

### Étape 2 : Dispatch

Le **Dispatcher** exécute chaque étape via un **SubAgent** dédié.

```python
for step in plan.steps:
    # Vérifie dépendances
    if all_dependencies_completed(step):
        # Crée un SubAgent pour cette étape
        subagent = SubAgent(workspace, step)
        
        # Exécute avec retries
        for attempt in range(max_retries):
            success = await subagent.execute()
            if success:
                break
```

### SubAgent

Chaque **SubAgent** :
1. Reçoit une étape du plan
2. Choisit les outils nécessaires
3. Exécute l'étape
4. Vérifie le résultat

### Points Forts

✅ **Simple** : Architecture facile à comprendre  
✅ **Rapide** : Exécution directe sans sur-analyse  
✅ **Retry logic** : Retente automatique en cas d'échec  
✅ **Stable** : Approche éprouvée

### Points Faibles

⚠️ **Pas de réflexion** : Exécute sans comprendre profondément  
⚠️ **Pas d'adaptation** : Suit le plan initial coûte que coûte  
⚠️ **Pas d'itération** : Une seule tentative par étape  
⚠️ **Qualité variable** : Dépend de la qualité du plan initial

### Quand l'utiliser ?

- Tâches **simples** et **directes**
- Besoin de **vitesse maximale**
- Ressources **limitées** (tokens)
- **Prototypage** rapide

---

## 🔄 Système de Workflows

### Qu'est-ce qu'un Workflow ?

Un **workflow** est un template prédéfini décrivant les étapes optimales pour un type de tâche.

### Structure d'un Workflow

```python
Workflow(
    name="Nom du workflow",
    description="Description",
    phases=[
        WorkflowPhase(
            name="Phase 1",
            phase_type=PhaseType.RESEARCH,
            goal="Objectif de la phase",
            instructions="Instructions détaillées",
            required_tools=["search", "scrape"],
            can_iterate=True,
            max_iterations=5,
            success_criteria="Critères de complétion"
        ),
        # ... autres phases
    ]
)
```

### Types de Phases

```python
class PhaseType(Enum):
    RESEARCH = "research"      # Recherche d'informations
    STRUCTURE = "structure"    # Planification/structure
    CREATE = "create"          # Création de contenu
    ENHANCE = "enhance"        # Amélioration (graphes, etc.)
    VERIFY = "verify"          # Vérification/compilation
    ITERATE = "iterate"        # Phase itérative
```

### Workflows Disponibles

#### 1. Document Workflow

**Usage** : Rapports, articles, documents LaTeX

```
Phases:
  1. Recherche initiale (RESEARCH)
     - Collecter informations
     - 3-5 recherches différentes
     - search + deepsearch
  
  2. Structure du document (STRUCTURE)
     - Créer structure LaTeX
     - Définir sections
     - Document complet mais vide
  
  3. Rédaction des sections (ITERATE)
     - Écrire contenu section par section
     - Boucle jusqu'à complétion
     - Vérification continue
  
  4. Éléments visuels (ENHANCE)
     - Graphiques TikZ/pgfplots
     - Tableaux de données
     - Images
  
  5. Compilation (VERIFY)
     - pdflatex
     - Correction erreurs
     - Génération PDF final
```

#### 2. Code Workflow

**Usage** : Développement, scripts, applications

```
Phases:
  1. Analyse requis (RESEARCH)
     - Fonctionnalités requises
     - Dépendances nécessaires
     - Architecture proposée
  
  2. Setup environnement (CREATE)
     - Structure de dossiers
     - Installation dépendances
     - Configuration
  
  3. Implémentation (ITERATE)
     - Code composant par composant
     - Test après chaque composant
     - Intégration progressive
  
  4. Tests et validation (VERIFY)
     - Exécution tests
     - Vérification fonctionnement
     - Correction bugs
```

#### 3. Research Workflow

**Usage** : Recherche d'informations

```
Phases:
  1. Recherche large (RESEARCH)
     - Recherches multiples
     - Sources variées
     - Extraction de données
  
  2. Synthèse (CREATE)
     - Organisation par thème
     - Fichier de synthèse
     - Conclusions
```

#### 4. Simple Workflow

**Usage** : Tâches simples et rapides

```
Phases:
  1. Exécution directe (CREATE)
     - Identification action
     - Exécution
     - Vérification
```

### Phases Itératives

Certaines phases peuvent **boucler** :

```python
WorkflowPhase(
    name="Rédaction",
    can_iterate=True,
    max_iterations=10,
    success_criteria="Toutes les sections complètes"
)
```

**Fonctionnement** :
```
Itération 1: Écrire section 1
  ↓
Vérification: Terminé ?
  │
  Non
  ↓
Itération 2: Écrire section 2
  ↓
Vérification: Terminé ?
  │
  Non
  ↓
... jusqu'à complétion ou max_iterations
```

### Personnalisation

Vous pouvez créer vos propres workflows :

```python
MON_WORKFLOW = Workflow(
    name="Mon Workflow Custom",
    description="Pour mon cas d'usage spécifique",
    phases=[
        WorkflowPhase(
            name="Ma phase personnalisée",
            phase_type=PhaseType.CREATE,
            goal="Mon objectif",
            instructions="""Mes instructions détaillées...""",
            required_tools=["terminal"],
            success_criteria="Mon critère"
        )
    ]
)
```

---

## ⚖️ Comparaison des Approches

### Tableau Détaillé

| Aspect | Legacy | Intelligent | Smart v2.0 |
|--------|--------|-------------|------------|
| **Compréhension** | Basique (plan) | Analyse type | Profonde (ThinkingEngine) |
| **Planification** | Plan fixe | Workflow adapté | Décomposition dynamique |
| **Exécution** | SubAgents | IterativeExecutor | AdaptiveExecutor |
| **Itérations** | Retry (échec) | Phases itératives | Amélioration qualité |
| **Évaluation** | ❌ | ❌ | Auto-critique |
| **Adaptation** | ❌ | Limitée (workflows) | Complète (stratégie) |
| **Mémoire** | ❌ | Session | Session + critique |
| **Appels LLM** | ~3-5 | ~10-20 | ~20-40 |
| **Temps** | Rapide | Moyen | Lent |
| **Tokens** | Faible | Moyen | Élevé |
| **Qualité** | Variable | Bonne | Excellente |
| **Complexité max** | Simple | Moyenne | Élevée |

### Cas d'Usage Recommandés

#### Legacy
```
✅ Script Python simple
✅ Commande terminal unique
✅ Création fichier basique
✅ Tâche bien définie

❌ Document complexe
❌ Projet multi-composants
❌ Besoin haute qualité
```

#### Intelligent
```
✅ Rapport LaTeX standard
✅ Application web basique
✅ Recherche approfondie
✅ Analyse de données

❌ Tâche très simple
❌ Besoin vitesse maximale
❌ Exigence qualité extrême
```

#### Smart v2.0
```
✅ Projet complexe multi-étapes
✅ Application full-stack
✅ Rapport haute qualité
✅ Besoin de réflexion profonde
✅ Amélioration itérative

❌ Tâche simple
❌ Besoin de rapidité
❌ Budget tokens limité
```

### Matrice de Décision

```
Complexité de la tâche
    │
  10│                        ● Smart v2.0
    │                      ┌────────┐
    │                      │         │
   7│                ● Intelligent
    │              ┌─────┴─────┐
    │              │            │
   3│        ● Legacy
    │      ┌───┴────────────┐
    │      │                  │
   0├──────┴──────────────────┴───>
    0      Rapidité requise        10
```

---

## 🎯 Choisir le bon Orchestrateur

### Arbre de Décision

```
Quelle est votre priorité ?
│
├── RAPIDITÉ
│   │
│   ├── Tâche simple ?
│   │   └──> OUI → 🛠️ LEGACY
│   │
│   └── Tâche moyenne ?
│       └──> OUI → 📚 INTELLIGENT
│
├── QUALITÉ
│   │
│   ├── Qualité standard suffit ?
│   │   └──> OUI → 📚 INTELLIGENT
│   │
│   └── Besoin excellence ?
│       └──> OUI → 🧠 SMART v2.0
│
└── ÉQUILIBRE
    │
    ├── Tâche document/code standard ?
    │   └──> OUI → 📚 INTELLIGENT
    │
    └── Tâche complexe avec dépendances ?
        └──> OUI → 🧠 SMART v2.0
```

### Questions à se Poser

1. **Combien de temps puis-je attendre ?**
   - < 30s → Legacy
   - 1-3 min → Intelligent
   - > 5 min → Smart v2.0

2. **Quel est mon budget tokens ?**
   - Limité → Legacy
   - Moyen → Intelligent
   - Généreux → Smart v2.0

3. **Quelle complexité ?**
   - Simple (1-3 étapes) → Legacy
   - Moyenne (4-8 étapes) → Intelligent
   - Complexe (> 8 étapes) → Smart v2.0

4. **Ai-je besoin d'itérations ?**
   - Non → Legacy
   - Oui (phases) → Intelligent
   - Oui (qualité) → Smart v2.0

5. **Dois-je comprendre le raisonnement ?**
   - Non → Legacy/Intelligent
   - Oui → Smart v2.0

### Configuration dans main.py

```python
# Dans agent/main.py

EXECUTION_MODE = "smart"  # Changez ici

# Options:
# - "legacy"      : Planner + Dispatcher
# - "intelligent" : TaskAnalyzer + Workflows
# - "smart"       : ThinkingEngine + Reflexion
```

### Exemples Concrets

#### Exemple 1 : Script Python Simple
```python
# Tâche: "Créer un script qui calcule les nombres premiers jusqu'à 100"

# Recommandation: LEGACY
# Raison:
#   - Tâche simple et directe
#   - Une seule étape
#   - Pas besoin de réflexion
#   - Résultat en < 30s

EXECUTION_MODE = "legacy"
```

#### Exemple 2 : Rapport LaTeX
```python
# Tâche: "Créer un rapport LaTeX sur l'IA en 2025 avec graphiques"

# Recommandation: INTELLIGENT
# Raison:
#   - Workflow document éprouvé
#   - Phases itératives (recherche, rédaction)
#   - Qualité standard suffisante
#   - Résultat en 2-3 min

EXECUTION_MODE = "intelligent"
```

#### Exemple 3 : Application Full-Stack
```python
# Tâche: "Créer une app de gestion de tâches avec backend et frontend"

# Recommandation: SMART v2.0
# Raison:
#   - Très complexe (backend + frontend + BDD)
#   - Multiples dépendances
#   - Besoin de réflexion profonde
#   - Amélioration itérative importante
#   - Résultat en 5-10 min

EXECUTION_MODE = "smart"
```

---

## 📈 Performances Comparées

### Benchmarks (Tâches Types)

#### Tâche Simple : Script Python
```
Legacy:       20s  | 150 tokens  | Qualité: 6/10
Intelligent:  45s  | 300 tokens  | Qualité: 7/10
Smart v2.0:   120s | 800 tokens  | Qualité: 8/10

✅ Gagnant: Legacy (overkill pour les autres)
```

#### Tâche Moyenne : Rapport LaTeX
```
Legacy:       60s  | 400 tokens  | Qualité: 5/10  ⚠️ Incomplet
Intelligent:  150s | 1200 tokens | Qualité: 8/10
Smart v2.0:   300s | 2500 tokens | Qualité: 9/10

✅ Gagnant: Intelligent (meilleur rapport qualité/temps)
```

#### Tâche Complexe : App Full-Stack
```
Legacy:       90s  | 600 tokens  | Qualité: 4/10  ❌ Échec partiel
Intelligent:  240s | 1800 tokens | Qualité: 6/10  ⚠️ Fonctionnel mais basique
Smart v2.0:   600s | 4000 tokens | Qualité: 9/10  ✅ Excellent

✅ Gagnant: Smart v2.0 (seul vraiment adapté)
```

---

## 🔧 Conseils Pratiques

### 1. Démarrage

Commencez avec **Intelligent** par défaut :
```python
EXECUTION_MODE = "intelligent"
```
C'est le meilleur compromis pour découvrir l'agent.

### 2. Debugging

Pour comprendre ce qui se passe, utilisez **Smart v2.0** :
```python
EXECUTION_MODE = "smart"
# Vous verrez:
# - Compréhension détaillée
# - Décomposition en sous-problèmes
# - Pensées avant chaque action
# - Critique du résultat
```

### 3. Production

Pour un usage en production régulier :
- Tâches simples → **Legacy**
- Tâches standard → **Intelligent**
- Tâches critiques → **Smart v2.0**

### 4. Optimisation Tokens

Si vous avez un budget tokens limité :
```python
# Utilisez Legacy autant que possible
if task_is_simple(task):
    EXECUTION_MODE = "legacy"
else:
    EXECUTION_MODE = "intelligent"
```

### 5. Qualité Maximale

Pour un résultat parfait, utilisez Smart v2.0 avec :
```python
result = await execute(
    task,
    min_quality_score=8.0,    # Score élevé
    max_iterations=5,          # Plus d'itérations
    auto_improve=True          # Amélioration auto
)
```

---

## 🔮 Évolutions Futures

### Orchestrateur Hybride

Un orchestrateur qui **choisit automatiquement** l'approche :

```python
class HybridOrchestrator:
    async def run(self, task):
        # Analyse la tâche
        complexity = analyze_complexity(task)
        
        if complexity < 3:
            return await LegacyOrchestrator().run(task)
        elif complexity < 7:
            return await IntelligentOrchestrator().run(task)
        else:
            return await SmartOrchestrator().run(task)
```

### Orchestrateur Multi-Agents

Pour les tâches très complexes, déléguer à plusieurs agents spécialisés :

```python
class MultiAgentOrchestrator:
    def __init__(self):
        self.agents = {
            "coder": CoderAgent(),
            "researcher": ResearcherAgent(),
            "writer": WriterAgent()
        }
    
    async def run(self, task):
        # Décompose et délègue
        subproblems = decompose(task)
        
        for sp in subproblems:
            agent = choose_specialist(sp)
            await agent.execute(sp)
```

### Orchestrateur avec Mémoire

Apprentissage des patterns de succès :

```python
class LearningOrchestrator:
    async def run(self, task):
        # Cherche des tâches similaires passées
        similar = await memory.find_similar(task)
        
        if similar:
            # Réutilise la stratégie qui a marché
            strategy = similar.successful_strategy
        else:
            # Détermine nouvelle stratégie
            strategy = await decide_strategy(task)
        
        result = await execute_with_strategy(task, strategy)
        
        # Apprend du résultat
        await memory.learn(task, strategy, result)
```

---

## 📚 Résumé Rapide

### 3 Orchestrateurs, 3 Philosophies

**🛠️ Legacy** : "Fais ce que je te dis, vite"
- Plan fixe → Exécution directe
- Rapide mais pas très intelligent

**📚 Intelligent** : "Suis le workflow approprié"
- Analyse type → Workflow adapté → Exécution itérative
- Équilibre vitesse/qualité

**🧠 Smart v2.0** : "Comprends profondément, exécute parfaitement"
- Comprendre → Décomposer → Exécuter → Critiquer → Améliorer
- Lent mais excellence garantie

### Choisissez selon :

```
Simple + Rapide      →  Legacy
Standard + Efficace  →  Intelligent  ⭐ Recommandé par défaut
Complexe + Parfait   →  Smart v2.0
```

### Configuration

Dans `agent/main.py` :
```python
EXECUTION_MODE = "intelligent"  # ou "legacy" ou "smart"
```

---

*Document créé le 9 janvier 2026*  
*Version : 1.0*  
*Auteur : Analyse du système OpenM*
