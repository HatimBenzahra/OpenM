# 🤖 Agent IA Intelligent v2.0 - Avec Chatbot Interactif

Agent IA autonome qui **réfléchit**, **exécute** et **s'améliore** automatiquement. Maintenant avec interface chatbot conversationnelle!

## 🚀 Démarrage Rapide

### Lancer le Chatbot (Recommandé)

```bash
./chat.sh
```

Vous obtiendrez une interface interactive où vous pouvez:
- 💬 **Discuter** naturellement avec l'agent
- 🛠️ **Exécuter des tâches** complexes automatiquement
- 📊 **Voir les résultats** en temps réel

### Lancer en Mode Script

```bash
cd agent
python3 main.py "Créer une API REST en FastAPI"
```

---

## 💬 Mode Chatbot

Le chatbot détecte automatiquement si vous voulez discuter ou exécuter une tâche:

```
🤖 Agent IA Intelligent - Mode Chat

Vous: Bonjour! Comment ça va?

🤖 Agent: Bonjour! Je vais très bien, merci! Comment puis-je vous aider?

Vous: Créer un script Python qui affiche les nombres premiers jusqu'à 100

💡 Cela semble être une tâche complexe. Je vais l'exécuter!
🚀 Exécution de la tâche...

[... exécution avec qualité automatique ...]

✅ Tâche terminée! Score: 8.5/10
📁 Fichiers créés: prime_numbers.py
```

### Commandes Disponibles

- `/task <description>` - Forcer l'exécution d'une tâche
- `/help` - Aide complète
- `/history` - Historique de conversation
- `/stats` - Statistiques de session
- `/save <fichier>` - Sauvegarder l'historique
- `/quit` - Quitter

**Guide complet:** [CHATBOT_GUIDE.md](CHATBOT_GUIDE.md)

---

## ✨ Capacités

### 1. Compréhension Profonde
- Analyse en profondeur de chaque demande
- Identification des objectifs réels
- Définition de critères de succès

### 2. Décomposition Intelligente
- Division en sous-problèmes atomiques
- Gestion des dépendances
- Ordre d'exécution optimisé

### 3. Exécution Adaptative
- Réflexion avant chaque action
- Détection et correction d'erreurs
- Auto-termination intelligente

### 4. Auto-Critique
- Évaluation du travail (score /10)
- Identification des points forts/faibles
- Suggestions d'amélioration

### 5. Amélioration Itérative
- Amélioration automatique si score < minimum
- Maximum 3 itérations
- Adaptation de stratégie

**Documentation complète:** [CAPACITES_AGENT.md](CAPACITES_AGENT.md)

---

## 🛠️ Outils Disponibles

- ✅ **Terminal** - Exécution de commandes bash complètes
- ✅ **Web Search** - Recherche Google
- ✅ **Deep Search** - Recherche approfondie avec extraction
- ✅ **Web Scraper** - Extraction de contenu web
- ✅ **Docker** - Isolation et sécurité (optionnel)

---

## 📊 Types de Tâches

### Développement
```bash
./chat.sh
> Créer une API REST en FastAPI avec CRUD pour utilisateurs
> Développer un bot Discord pour modération
> Script Python pour scraper des données
```

### Documents
```bash
> Rédiger un rapport LaTeX sur l'IA en 2025
> Créer une présentation Beamer sur le machine learning
> Écrire un guide d'installation Docker
```

### Recherche
```bash
> Comparer GPT-4, Claude et Gemini avec un tableau
> Analyser les tendances tech 2025
> Synthèse sur les dernières avancées en IA générative
```

### Données & Visualisation
```bash
> Créer un graphique matplotlib comparant les LLMs
> Analyser data.csv et générer un rapport
> Dashboard interactif avec Plotly
```

### DevOps
```bash
> Créer un Dockerfile pour app Python
> Pipeline CI/CD avec GitHub Actions
> Script de monitoring système
```

---

## 📈 Exemple Complet

```bash
./chat.sh
```

```
🤖 Agent IA Intelligent - Mode Chat

Vous: Créer une todolist web complète avec:
- Backend FastAPI
- Frontend HTML/CSS/JavaScript
- Base de données SQLite
- CRUD complet
- Tests unitaires

💡 Cela semble être une tâche complexe. Je vais l'exécuter!

════════════════════════════════════════════════════════════════════════
🧠 SMART ORCHESTRATOR - Agent Intelligent v2.0
════════════════════════════════════════════════════════════════════════

🔵🔵🔵 PHASE 1: COMPRÉHENSION 🔵🔵🔵
📋 QUOI: Application web de gestion de tâches
🎯 POURQUOI: Créer un système complet et fonctionnel
✅ CRITÈRES DE SUCCÈS:
   - Backend API fonctionnel
   - Frontend interactif
   - Opérations CRUD complètes

🔵🔵🔵 PHASE 2: DÉCOMPOSITION 🔵🔵🔵
📝 5 SOUS-PROBLÈMES IDENTIFIÉS:
   [sp1] Créer la structure backend FastAPI (create)
   [sp2] Implémenter la base de données SQLite (create)
   [sp3] Développer le frontend HTML/CSS/JS (create)
   [sp4] Créer les tests unitaires (create)
   [sp5] Vérifier le fonctionnement complet (verify)

🟢🟢🟢 ITÉRATION 1/3 🟢🟢🟢

🔵🔵🔵 PHASE 3: EXÉCUTION 🔵🔵🔵
────────────────────────────────────────────────────────
▶️  Exécution: [sp1] Créer la structure backend FastAPI
   💭 Réflexion: Je vais créer le fichier main.py avec FastAPI...
   🎬 Action: terminal
   ✅ Succès

▶️  Exécution: [sp2] Implémenter la base de données SQLite
   💭 Réflexion: Je vais créer models.py et database.py...
   🎬 Action: terminal
   ✅ Succès

▶️  Exécution: [sp3] Développer le frontend HTML/CSS/JS
   💭 Réflexion: Je vais créer index.html avec CSS et JavaScript...
   🎬 Action: terminal
   ✅ Succès

▶️  Exécution: [sp4] Créer les tests unitaires
   💭 Réflexion: Je vais créer test_api.py avec pytest...
   🎬 Action: terminal
   ✅ Succès

▶️  Exécution: [sp5] Vérifier le fonctionnement complet
   💭 Réflexion: Je vais vérifier que tous les fichiers sont créés...
   🎬 Action: terminal
   ✅ Succès

🔵🔵🔵 PHASE 4: CRITIQUE 🔵🔵🔵
📊 SCORE: 9.0/10 (EXCELLENT)
💬 VERDICT: Application complète et bien structurée, tous les critères
sont remplis!

════════════════════════════════════════════════════════════════════════
🏁 SMART ORCHESTRATOR - Terminé
════════════════════════════════════════════════════════════════════════

┏━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Métrique           ┃ Valeur                    ┃
┡━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ Status             │ ✅ success                │
│ Qualité            │ 9.0/10                    │
│ Itérations         │ 1                         │
│ Sous-problèmes     │ 5/5                       │
│ Durée              │ 87.3s                     │
└────────────────────┴───────────────────────────┘

📁 Fichiers créés:
  • main.py
  • models.py
  • database.py
  • index.html
  • styles.css
  • app.js
  • test_api.py
  • requirements.txt
  • README.md

🤖 Agent: Tâche terminée avec succès! Score: 9.0/10. J'ai créé 9 fichiers.
Workspace: /Users/.../workspace/session_20260110_160234_f8a9b3c2

Vous: Génial! Maintenant lance les tests

🤖 Agent: Je vais exécuter les tests pour vérifier que tout fonctionne!

[Exécution des tests...]

✅ Tous les tests passent!
```

---

## ⚙️ Installation

### Prérequis

1. **Python 3.11+**
2. **Ollama** avec modèles:
   ```bash
   ollama pull qwen3:32b          # Chat général
   ollama pull qwen3-coder:30b    # Code et raisonnement
   ollama pull mistral:latest     # Planification rapide
   ```

3. **(Optionnel) Docker** pour isolation

### Installation des Dépendances

```bash
cd agent
pip install -r requirements.txt
```

### Configuration

Créez un fichier `.env` à la racine:

```env
# API Keys (optionnel)
SERPER_API_KEY=votre_clé_serper
OPENROUTER_API_KEY=votre_clé_openrouter

# Ollama (si différent)
OLLAMA_URL=http://localhost:11434
```

---

## 🎯 Modes d'Utilisation

### 1. Mode Chatbot (Interactif)
```bash
./chat.sh
```
- Interface conversationnelle
- Détection automatique de tâches
- Historique et statistiques

### 2. Mode Script (CLI)
```bash
python3 agent/main.py "Votre tâche"
```
- Exécution directe
- Parfait pour automatisation

### 3. Mode Programmatique (Python)
```python
from src.orchestrators.smart_orchestrator import execute

result = await execute(
    task="Créer une API REST",
    min_quality_score=7.0,
    max_iterations=2,
    auto_improve=True
)
```

---

## 📚 Documentation

- 📖 [Guide du Chatbot](CHATBOT_GUIDE.md) - Utilisation détaillée du chatbot
- 🧠 [Capacités de l'Agent](CAPACITES_AGENT.md) - Toutes les capacités
- ✅ [Tests Validés](TESTS_VALIDES.md) - Tests et validation
- 🚀 [Autonomie](AUTONOMIE_COMPLETE.md) - Architecture complète

---

## 🔧 Configuration Avancée

### Paramètres de Qualité

```python
# Dans chatbot.py ou main.py
result = await execute(
    task="...",
    min_quality_score=6.0,    # Score minimum (0-10)
    max_iterations=3,         # Max itérations d'amélioration
    auto_improve=True         # Amélioration automatique
)
```

### Choix du Modèle

Modifiez dans `src/core/config.py`:

```python
MODEL_GENERAL = "qwen3:32b"        # Chat général (20GB VRAM)
MODEL_FAST = "mistral:latest"      # Rapide (4GB VRAM)
MODEL_CODE = "qwen3-coder:30b"     # Code (18GB VRAM)
MODEL_REASONING = "qwen3-coder:30b"  # Raisonnement (18GB VRAM)
```

### Docker

Activez/désactivez Docker dans `config.py`:

```python
DOCKER_ENABLED = True  # True pour isolation, False pour exécution directe
```

---

## 🚦 Workflow Typique

```
1. Utilisateur demande une tâche
   ↓
2. Agent COMPREND en profondeur
   ↓
3. Agent DÉCOMPOSE en sous-problèmes
   ↓
4. Agent EXÉCUTE (avec réflexion à chaque action)
   ↓
5. Agent CRITIQUE son travail (score /10)
   ↓
6. Si score < minimum → Agent s'AMÉLIORE (itération)
   ↓
7. Résultat final avec rapport complet
```

---

## 🎓 Philosophie

**"L'agent qui PENSE avant d'agir et CRITIQUE son travail"**

Contrairement aux agents traditionnels qui suivent des workflows fixes:
- ✅ **Réflexion profonde** avant chaque action
- ✅ **Adaptation en temps réel** selon le contexte
- ✅ **Auto-évaluation critique** du travail produit
- ✅ **Amélioration itérative** jusqu'à qualité suffisante

---

## ❓ Support

### Problèmes Courants

**Chatbot ne démarre pas:**
```bash
pip install rich  # Interface terminal
```

**Modèle non trouvé:**
```bash
ollama pull qwen3:32b
```

**Tâche non détectée:**
```
Utilisez: /task <votre tâche>
```

### Debug

Logs disponibles dans:
- `agent/workspace/session_*/execution_report.json`
- `agent/workspace/session_*/smart_memory.json`

---

## 🌟 Exemples Rapides

```bash
./chat.sh
```

**Discussion:**
```
> Explique-moi le machine learning
> Quelle est la différence entre GET et POST?
> Comment apprendre Python?
```

**Tâches:**
```
> Créer un script Python pour analyser des logs
> Rédiger un rapport LaTeX sur la blockchain
> Développer une API REST avec authentification
> Analyser data.csv et créer des graphiques
```

**Commandes:**
```
/help          # Aide
/history       # Historique
/stats         # Statistiques
/save chat.json  # Sauvegarder
/quit          # Quitter
```

---

## 📊 Statistiques

- **Capacités**: 60+ fonctionnalités
- **Outils**: 5 outils majeurs
- **Types de tâches**: 5 catégories principales
- **Modes**: 3 modes d'exécution
- **Score qualité**: Système 0-10 avec amélioration automatique

---

## 🔮 Roadmap

- [ ] Mémoire persistante entre sessions
- [ ] Interface web (GUI)
- [ ] Support multi-agents
- [ ] Plugins personnalisés
- [ ] Apprentissage par renforcement
- [ ] Auto-découverte d'outils
- [ ] API REST pour l'agent

---

**Version:** 2.0 (Smart Mode + Chatbot)
**Licence:** MIT
**Auteur:** Agent IA Autonome

---

**Commencez maintenant:**
```bash
./chat.sh
```

Discutez, demandez, l'agent s'occupe du reste! 🚀
