# 🚀 Comment démarrer le serveur Ollama

## Problème actuel
Le serveur Ollama configuré (`100.68.221.26:11434`) n'est pas accessible.

## Solution

### Option 1 : Démarrer le serveur distant via SSH

```bash
# Se connecter au serveur
ssh user@100.68.221.26

# Démarrer Ollama
ollama serve

# Ou en arrière-plan avec nohup
nohup ollama serve > ollama.log 2>&1 &
```

### Option 2 : Vérifier que le serveur est bien sur ce réseau

L'adresse `100.68.221.26` ressemble à une adresse Tailscale (réseau VPN privé).

Si c'est le cas :
1. Démarrer Tailscale sur ce Mac : `brew services start tailscale`
2. Vérifier la connexion : `tailscale status`
3. Vérifier que le serveur est accessible : `curl http://100.68.221.26:11434/api/tags`

### Option 3 : Utiliser l'IP locale du serveur

Si le serveur est sur le même réseau local, utilise son IP locale :

```bash
# Trouver l'IP du serveur sur le réseau local
# Sur le serveur : hostname -I ou ifconfig

# Puis modifier .env ou config.py :
OLLAMA_URL=http://192.168.X.X:11434
```

### Option 4 : Installer Ollama localement (pour tests)

```bash
# Installation
brew install ollama

# Démarrer le serveur
ollama serve

# Dans un autre terminal, télécharger les modèles
ollama pull qwen3:32b
ollama pull qwen3-coder:30b
ollama pull mistral

# Modifier config.py
OLLAMA_URL = "http://localhost:11434"
```

## Vérification

Une fois Ollama démarré, teste la connexion :

```bash
curl http://100.68.221.26:11434/api/tags
# ou
curl http://localhost:11434/api/tags  # si local
```

Tu devrais voir la liste des modèles en JSON.

## Tester l'agent

Une fois Ollama accessible :

```bash
# Test simple
source venv/bin/activate
python test_agent.py

# Ou avec le chatbot
./chat.sh
```

## Aide

Quelle est la situation ?
- [ ] Le serveur est sur un autre Mac via Tailscale
- [ ] Le serveur est sur le réseau local
- [ ] Le serveur est éteint
- [ ] Tu veux installer Ollama en local pour tester
