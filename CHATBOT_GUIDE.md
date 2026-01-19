# 🤖 Guide du Chatbot Agent IA

## 🚀 Démarrage Rapide

### Méthode 1: Script de lancement (Recommandé)
```bash
./chat.sh
```

### Méthode 2: Lancement direct
```bash
cd agent
python3 chatbot.py
```

---

## 💬 Utilisation

### Discussion Normale

Discutez naturellement avec l'agent comme avec ChatGPT:

```
Vous: Explique-moi ce qu'est le machine learning

Vous: Quelle est la différence entre Python et JavaScript?

Vous: Donne-moi des conseils pour apprendre la programmation
```

L'agent vous répondra de manière conversationnelle et intelligente.

---

### Exécution de Tâches Complexes

#### Détection Automatique

L'agent **détecte automatiquement** quand vous demandez une tâche complexe:

```
Vous: Créer une API REST en FastAPI avec CRUD pour utilisateurs

💡 Cela semble être une tâche complexe. Je vais l'exécuter!
🚀 Exécution de la tâche...
```

#### Commande Explicite

Pour forcer l'exécution d'une tâche:

```
/task Créer un script Python qui analyse des logs
/task Rédiger un rapport LaTeX sur l'IA en 2025
/task Développer une page HTML/CSS pour un portfolio
```

---

## 🎮 Commandes Disponibles

| Commande | Description | Exemple |
|----------|-------------|---------|
| `/task <description>` | Exécuter une tâche complexe | `/task Créer une API REST` |
| `/help` | Afficher l'aide complète | `/help` |
| `/history` | Voir l'historique de conversation | `/history` |
| `/stats` | Statistiques de la session | `/stats` |
| `/clear` | Effacer l'écran | `/clear` |
| `/save <fichier>` | Sauvegarder l'historique | `/save mon_historique.json` |
| `/quit` ou `/exit` | Quitter le chatbot | `/quit` |

---

## 📊 Exemples d'Interactions

### Exemple 1: Discussion Simple

```
Vous: Bonjour! Comment ça va?

🤖 Agent: Bonjour! Je vais très bien, merci! Je suis prêt à vous aider
avec n'importe quelle tâche ou question. Comment puis-je vous être utile
aujourd'hui?
```

### Exemple 2: Question Technique

```
Vous: C'est quoi la différence entre asyncio et threading en Python?

🤖 Agent: Excellente question! asyncio et threading sont deux approches
différentes pour la concurrence en Python:

asyncio (Programmation asynchrone):
- Utilise un seul thread avec une boucle d'événements
- Idéal pour les opérations I/O (réseau, fichiers)
- Plus efficace pour gérer beaucoup de connexions simultanées
- Code avec async/await

threading (Multi-threading):
- Utilise plusieurs threads système
- Peut utiliser plusieurs cœurs CPU (limité par le GIL)
- Mieux pour les tâches CPU-intensives courtes
- Plus simple pour du code synchrone existant

En général, préférez asyncio pour des serveurs web ou des apps I/O-bound,
et threading pour des tâches parallèles simples.
```

### Exemple 3: Tâche Simple (Détection Automatique)

```
Vous: Créer un fichier hello.py qui affiche "Hello World"

💡 Cela semble être une tâche complexe. Je vais l'exécuter!
🚀 Exécution de la tâche...

════════════════════════════════════════════════════════════════════════
🧠 SMART ORCHESTRATOR - Agent Intelligent v2.0
════════════════════════════════════════════════════════════════════════
📋 Tâche: Créer un fichier hello.py qui affiche "Hello World"
📁 Workspace: /Users/.../workspace/session_20260110_153045_a3f8d91c
════════════════════════════════════════════════════════════════════════

[Exécution en cours...]

┏━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Métrique           ┃ Valeur                    ┃
┡━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ Status             │ ✅ success                │
│ Qualité            │ 8.5/10                    │
│ Itérations         │ 1                         │
│ Sous-problèmes     │ 1/1                       │
│ Durée              │ 12.3s                     │
└────────────────────┴───────────────────────────┘

📁 Fichiers créés:
  • hello.py

💬 Verdict: Excellent travail, le script fonctionne parfaitement!

🤖 Agent: Tâche terminée avec succès! Score: 8.5/10. J'ai créé 1 fichier(s).
Workspace: /Users/.../workspace/session_20260110_153045_a3f8d91c
```

### Exemple 4: Tâche Complexe Explicite

```
Vous: /task Créer une API REST complète en FastAPI avec:
- CRUD pour utilisateurs (nom, email, âge)
- Authentication JWT
- Validation Pydantic
- Documentation Swagger
- Tests unitaires avec pytest

🚀 Exécution de la tâche...

[Phase de compréhension...]
[Phase de décomposition...]
[Phase d'exécution...]
[Phase de critique...]

📊 Résultat de la tâche
┌────────────────────┬───────────────────────────┐
│ Status             │ ✅ success                │
│ Qualité            │ 9.0/10                    │
│ Itérations         │ 2                         │
│ Sous-problèmes     │ 5/5                       │
│ Durée              │ 156.7s                    │
└────────────────────┴───────────────────────────┘

📁 Fichiers créés:
  • main.py
  • models.py
  • auth.py
  • database.py
  • requirements.txt
  • test_api.py
  • README.md

🤖 Agent: Tâche terminée avec succès! J'ai créé une API REST complète
avec tous les éléments demandés. Score: 9.0/10. Tous les fichiers sont
dans le workspace.
```

---

## 🎯 Types de Tâches Supportées

Le chatbot peut exécuter **tous les types de tâches** de l'agent:

### 1. Développement
```
Créer une app web Flask avec authentification
Développer un bot Telegram en Python
Script pour automatiser le backup de fichiers
API GraphQL avec Node.js
```

### 2. Documents
```
Rédiger un rapport LaTeX sur la blockchain
Créer une présentation Beamer sur le DevOps
Écrire un article de blog sur React vs Vue
Guide d'installation pour Docker
```

### 3. Recherche
```
Comparer les frameworks JavaScript en 2025
Analyser les tendances de l'IA générative
Rechercher les meilleures pratiques de sécurité web
Synthèse sur le calcul quantique
```

### 4. Données
```
Créer des graphiques matplotlib pour les ventes Q4
Analyser le fichier data.csv et générer un rapport
Dashboard interactif avec Plotly
Visualisation de données géographiques
```

### 5. DevOps
```
Créer un Dockerfile pour une app Python/FastAPI
Pipeline CI/CD avec GitHub Actions
Script de monitoring avec Prometheus
Configuration Kubernetes pour microservices
```

---

## ⚙️ Configuration

### Personnalisation

Modifiez les paramètres dans `chatbot.py`:

```python
# Modèle LLM pour la conversation
self.session = ChatSession()
self.llm = OllamaClient(model=config.MODEL_GENERAL)  # qwen3:32b

# Paramètres d'exécution des tâches
result = await execute(
    task=task_description,
    min_quality_score=6.0,     # Score minimum (6/10)
    max_iterations=3,          # Max 3 itérations d'amélioration
    auto_improve=True          # Amélioration automatique
)
```

### Modèles disponibles

Selon votre configuration dans `config.py`:
- `MODEL_GENERAL` (qwen3:32b) - Chat général
- `MODEL_FAST` (mistral:latest) - Réponses rapides
- `MODEL_CODE` (qwen3-coder:30b) - Code et technique

---

## 📈 Fonctionnalités Avancées

### Historique de Conversation

L'agent conserve **tout l'historique** de la session:

```
/history
```

Affiche les 20 derniers messages avec:
- Horodatage
- Type de message (utilisateur/agent/tâche)
- Métadonnées (pour les tâches)

### Statistiques

Consultez les statistiques de votre session:

```
/stats
```

Affiche:
- Nombre de messages utilisateur
- Nombre de réponses agent
- Nombre de tâches exécutées
- Total de messages

### Sauvegarde

Sauvegardez l'historique complet en JSON:

```
/save mon_chat.json
```

Format du fichier:
```json
{
  "messages": [
    {
      "type": "user",
      "content": "Créer une API...",
      "timestamp": "2026-01-10T15:30:45",
      "metadata": {}
    },
    {
      "type": "task",
      "content": "Créer une API...",
      "timestamp": "2026-01-10T15:31:02",
      "metadata": {
        "status": "success",
        "quality_score": 8.5,
        "files_created": ["main.py", "models.py"],
        "workspace": "/path/to/workspace"
      }
    }
  ]
}
```

---

## 🧠 Intelligence du Chatbot

### Détection Automatique de Tâches

Le chatbot analyse votre message et détecte automatiquement s'il s'agit d'une tâche complexe:

**Critères de détection:**
1. **Mots-clés d'action**: créer, faire, développer, générer, écrire, construire, coder, etc.
2. **Indicateurs de complexité**:
   - Plus de 8 mots
   - Mention de: script, app, api, site, fichier, rapport
   - Structure de projet

**Exemples détectés automatiquement:**
- ✅ "Créer un script Python pour analyser des logs"
- ✅ "Développer une API REST avec FastAPI"
- ✅ "Rédiger un rapport sur le machine learning"

**Exemples NON détectés (discussion normale):**
- ❌ "Comment créer une liste en Python?" (question, pas tâche)
- ❌ "Qu'est-ce qu'une API?" (définition)
- ❌ "Créer moi" (trop court)

### Contexte de Conversation

L'agent utilise les **10 derniers messages** pour comprendre le contexte:

```
Vous: Je veux créer une app web

Agent: Super! Quel type d'application web souhaitez-vous créer?

Vous: Une todolist avec authentification

Agent: [Utilise le contexte] Parfait! Je vais créer une todolist web
avec authentification...
```

---

## 🎨 Interface Rich

Le chatbot utilise **Rich** pour une interface magnifique:

- 🎨 **Couleurs** - Messages colorés par type
- 📦 **Panels** - Encadrement élégant
- 📊 **Tables** - Résultats structurés
- ⏳ **Spinners** - Indicateurs de chargement
- 🔵 **Markdown** - Formatage riche

---

## ❓ FAQ

### Q: Le chatbot peut-il exécuter plusieurs tâches en parallèle?
**R:** Non, le chatbot exécute une tâche à la fois. Attendez la fin d'une tâche avant d'en lancer une autre.

### Q: L'historique est-il sauvegardé automatiquement?
**R:** Non, utilisez `/save <fichier>` pour sauvegarder manuellement.

### Q: Puis-je reprendre une conversation précédente?
**R:** Pas encore, mais vous pouvez consulter les fichiers `.json` sauvegardés.

### Q: Le chatbot a-t-il accès à internet?
**R:** Oui! Lors de l'exécution de tâches, il peut:
- Rechercher sur le web (Google)
- Scraper des pages web
- Télécharger des ressources

### Q: Les tâches sont-elles isolées?
**R:** Oui! Chaque tâche s'exécute dans:
- Un **workspace dédié** (dossier unique)
- Un **conteneur Docker isolé** (si activé)

### Q: Comment annuler une tâche en cours?
**R:** Appuyez sur `Ctrl+C` pour interrompre.

---

## 🔧 Dépannage

### Problème: "Erreur de connexion au LLM"
**Solution:** Vérifiez que le serveur Ollama est démarré:
```bash
ollama serve
```

### Problème: "Module 'rich' not found"
**Solution:** Installez les dépendances:
```bash
pip install -r agent/requirements.txt
```

### Problème: Réponses lentes
**Solutions:**
1. Utilisez un modèle plus rapide: `MODEL_FAST` (mistral)
2. Réduisez `max_tokens` dans le code
3. Vérifiez la charge système (GPU/CPU)

### Problème: Tâche non détectée automatiquement
**Solution:** Utilisez la commande explicite:
```
/task <votre tâche>
```

---

## 📚 Ressources

- [Capacités complètes de l'agent](CAPACITES_AGENT.md)
- [Tests et validation](TESTS_VALIDES.md)
- [Architecture](AUTONOMIE_COMPLETE.md)

---

**Version:** 1.0
**Agent:** Smart Mode v2.0
**Interface:** Rich Terminal UI
