# Structure du Projet

## 📁 Organisation des dossiers

```
agent/
├── src/                          # Code source principal
│   ├── core/                     # Composants centraux
│   │   ├── config.py            # Configuration globale
│   │   ├── llm.py               # Client LLM (Ollama)
│   │   ├── memory.py            # Système de mémoire
│   │   └── thinking_engine.py   # Moteur de réflexion
│   │
│   ├── orchestrators/           # Orchestrateurs (coordination)
│   │   ├── smart_orchestrator.py      # Orchestrateur intelligent v2.0
│   │   ├── intelligent_orchestrator.py # Orchestrateur itératif
│   │   └── orchestrator.py            # Orchestrateur legacy
│   │
│   ├── executors/               # Exécuteurs (exécution)
│   │   ├── adaptive_executor.py  # Exécuteur adaptatif
│   │   └── iterative_executor.py # Exécuteur itératif
│   │
│   ├── agents/                 # Agents individuels
│   │   ├── agent.py            # Agent principal
│   │   ├── subagent.py        # Sous-agent
│   │   ├── dispatcher.py      # Dispatcher
│   │   ├── planner.py         # Planificateur
│   │   └── task_analyzer.py   # Analyseur de tâches
│   │
│   └── tools/                  # Outils disponibles
│       ├── terminal.py        # Exécution terminal
│       ├── web.py             # Recherche web
│       ├── deepsearch.py      # Recherche approfondie
│       ├── scraper.py         # Web scraping
│       ├── docker_tool.py     # Gestion Docker
│       └── image_tool.py      # Traitement d'images
│
├── workspace/                  # Workspaces de session
├── venv/                       # Environnement virtuel Python
├── main.py                     # Point d'entrée principal
├── run.sh                      # Script de lancement
└── requirements.txt            # Dépendances Python
```

## 🔄 Flux d'exécution

1. **main.py** → Point d'entrée
2. **orchestrators/** → Coordonne la tâche
3. **core/thinking_engine.py** → Comprend et décompose
4. **executors/** → Exécute les sous-problèmes
5. **tools/** → Utilise les outils nécessaires
6. **workspace/** → Stocke les résultats

## 📦 Imports

Tous les imports utilisent maintenant le préfixe `src.`:

```python
from src.core.config import config
from src.core.llm import LLMClient
from src.orchestrators.smart_orchestrator import execute
from src.executors.adaptive_executor import AdaptiveExecutor
from src.tools.terminal import TerminalTool
```

## 🚀 Utilisation

```bash
./run.sh "Votre tâche ici"
```

ou

```bash
python3 main.py "Votre tâche ici"
```

