#!/bin/bash
# Script de lancement de l'agent avec le bon environnement

cd "$(dirname "$0")"
source venv/bin/activate
python3 main.py "$@"
