# 🚀 Démarrage Rapide - Agent IA avec Chatbot

## Installation (5 minutes)

### 1. Cloner/télécharger le projet
```bash
cd /Users/hatimbenzahra/Desktop/AGENTSS
```

### 2. Installer les dépendances
```bash
./install.sh
```

Ou manuellement:
```bash
# Créer l'environnement virtuel
python3 -m venv venv
source venv/bin/activate

# Installer les dépendances
pip install -r agent/requirements.txt
```

### 3. Télécharger les modèles Ollama
```bash
ollama pull qwen3:32b
ollama pull qwen3-coder:30b
ollama pull mistral:latest
```

## Lancement (10 secondes)

### Chatbot Interactif
```bash
./chat.sh
```

Vous verrez:
```
╔══════════════════════════════════════════════════════════════════════╗
║              🤖 Agent IA Intelligent - Mode Chat                     ║
║                                                                      ║
║     Discuter, demander des tâches, l'agent s'occupe du reste!       ║
╚══════════════════════════════════════════════════════════════════════╝

Vous:
```

## Premiers Pas

### Discussion Simple
```
Vous: Bonjour! Comment ça va?

🤖 Agent: Bonjour! Je vais très bien, merci! Comment puis-je vous aider?

Vous: Explique-moi le machine learning

🤖 Agent: Le machine learning est...
```

### Tâche Simple
```
Vous: Créer un fichier hello.py qui affiche "Hello World"

💡 Cela semble être une tâche complexe. Je vais l'exécuter!
🚀 Exécution de la tâche...

[Exécution automatique avec qualité]

✅ Tâche terminée! Score: 8.5/10
📁 Fichiers créés: hello.py
```

### Tâche Complexe
```
Vous: /task Créer une API REST complète en FastAPI avec:
- CRUD pour utilisateurs
- Authentication JWT
- Documentation Swagger
- Tests pytest

[L'agent décompose, exécute, critique et améliore automatiquement]

✅ Terminé avec score 9/10 après 2 itérations
```

## Commandes Utiles

| Commande | Description |
|----------|-------------|
| `/task <description>` | Forcer exécution de tâche |
| `/help` | Aide complète |
| `/history` | Voir l'historique |
| `/stats` | Statistiques |
| `/quit` | Quitter |

## Exemples Rapides

### Développement
```bash
Vous: Créer un script Python pour analyser des logs
Vous: Développer une API REST avec FastAPI
Vous: Bot Discord pour modération
```

### Documents
```bash
Vous: Rédiger un rapport LaTeX sur la blockchain
Vous: Créer une présentation sur le DevOps
Vous: Guide d'installation Docker
```

### Recherche
```bash
Vous: Comparer les frameworks JavaScript 2025
Vous: Analyser les tendances de l'IA
Vous: Synthèse sur le calcul quantique
```

## Dépannage

### "ModuleNotFoundError: No module named 'rich'"
```bash
source venv/bin/activate
pip install rich
```

### "Cannot connect to Ollama"
```bash
# Démarrer Ollama
ollama serve
```

### Modèle non trouvé
```bash
ollama pull qwen3:32b
```

## Structure des Fichiers

```
AGENTSS/
├── chat.sh              # Lancement chatbot
├── install.sh           # Installation
├── venv/                # Environnement virtuel
├── agent/
│   ├── chatbot.py       # Chatbot principal
│   ├── main.py          # Mode script
│   └── src/             # Code source
└── README.md            # Documentation
```

## Prochaines Étapes

1. **Lire la doc complète**: [README.md](README.md)
2. **Guide du chatbot**: [CHATBOT_GUIDE.md](CHATBOT_GUIDE.md)
3. **Capacités de l'agent**: [CAPACITES_AGENT.md](CAPACITES_AGENT.md)

## Support Rapide

**Problème?**
- Vérifier que Ollama est démarré: `ollama serve`
- Activer le venv: `source venv/bin/activate`
- Réinstaller: `./install.sh`

**Questions?**
- Tapez `/help` dans le chatbot
- Consultez les fichiers .md de documentation

---

**Prêt?** Lancez maintenant:
```bash
./chat.sh
```

Et commencez à discuter avec votre agent intelligent! 🚀
