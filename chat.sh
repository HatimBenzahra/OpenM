#!/bin/bash
# Script de lancement rapide du chatbot

# Active le venv si disponible
if [ -d "venv" ]; then
    source venv/bin/activate
fi

cd "$(dirname "$0")/agent"
python3 chatbot.py
