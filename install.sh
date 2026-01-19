#!/bin/bash
# Script d'installation de l'Agent IA

echo "🚀 Installation de l'Agent IA Intelligent..."
echo ""

# Vérifier Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 n'est pas installé"
    exit 1
fi

echo "✅ Python $(python3 --version) détecté"

# Vérifier Ollama
if ! command -v ollama &> /dev/null; then
    echo "⚠️  Ollama n'est pas installé"
    echo "   Installez-le depuis: https://ollama.ai"
else
    echo "✅ Ollama détecté"
fi

# Installer les dépendances Python
echo ""
echo "📦 Installation des dépendances Python..."
cd agent
pip install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✅ Dépendances installées avec succès!"
else
    echo "❌ Erreur lors de l'installation des dépendances"
    exit 1
fi

# Vérifier les modèles Ollama
echo ""
echo "🤖 Vérification des modèles Ollama..."

if command -v ollama &> /dev/null; then
    # Liste des modèles requis
    MODELS=("qwen3:32b" "qwen3-coder:30b" "mistral:latest")

    for model in "${MODELS[@]}"; do
        if ollama list | grep -q "$model"; then
            echo "  ✅ $model"
        else
            echo "  ⚠️  $model - Non installé"
            echo "     Installez avec: ollama pull $model"
        fi
    done
fi

# Créer le .env si n'existe pas
cd ..
if [ ! -f .env ]; then
    echo ""
    echo "📝 Création du fichier .env..."
    cat > .env << 'EOF'
# API Keys (optionnel)
SERPER_API_KEY=
OPENROUTER_API_KEY=

# Ollama
OLLAMA_URL=http://localhost:11434
EOF
    echo "✅ Fichier .env créé"
fi

# Rendre les scripts exécutables
chmod +x chat.sh
chmod +x install.sh

echo ""
echo "════════════════════════════════════════════════════════════════"
echo "✅ Installation terminée!"
echo "════════════════════════════════════════════════════════════════"
echo ""
echo "🚀 Pour démarrer le chatbot:"
echo "   ./chat.sh"
echo ""
echo "📖 Documentation:"
echo "   - README.md - Guide général"
echo "   - CHATBOT_GUIDE.md - Guide du chatbot"
echo "   - CAPACITES_AGENT.md - Capacités complètes"
echo ""
echo "⚠️  N'oubliez pas de télécharger les modèles Ollama si nécessaire:"
echo "   ollama pull qwen3:32b"
echo "   ollama pull qwen3-coder:30b"
echo "   ollama pull mistral:latest"
echo ""
