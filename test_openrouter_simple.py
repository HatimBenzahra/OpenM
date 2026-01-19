#!/usr/bin/env python3
"""Test rapide avec OpenRouter - Création d'un fichier simple"""

import asyncio
import sys
import os

# Configure pour utiliser OpenRouter AVANT d'importer quoi que ce soit
os.environ['OLLAMA_URL'] = 'https://openrouter.ai/api/v1'

# Ajoute le répertoire agent au path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'agent'))

# Import après configuration
from src.orchestrators.smart_orchestrator import execute


async def test_simple():
    """Test ultra-simple : créer un fichier texte"""

    print("="*70)
    print("🧪 TEST RAPIDE - OpenRouter + Création fichier")
    print("="*70)
    print("✓ Backend: OpenRouter (deepseek/deepseek-v3.2)")
    print("="*70)

    task = "Créer un fichier hello.txt avec le texte 'Bonjour monde!'"

    print(f"\n📋 Tâche: {task}\n")

    try:
        result = await execute(
            task=task,
            min_quality_score=5.0,
            max_iterations=2,
            auto_improve=True
        )

        print("\n" + "="*70)
        print("📊 RÉSULTAT")
        print("="*70)
        print(f"Status: {result.status.value}")
        print(f"Score: {result.quality_score}/10")
        print(f"Fichiers: {result.files_created}")
        print(f"Workspace: {result.workspace}")

        # Vérifie si le fichier existe
        if result.files_created:
            for f in result.files_created:
                full_path = os.path.join(result.workspace, f)
                if os.path.exists(full_path):
                    print(f"\n✅ Fichier '{f}' créé avec succès!")
                    with open(full_path, 'r') as file:
                        print(f"   Contenu: {file.read()}")
                    return True
                else:
                    print(f"\n❌ Fichier '{f}' non trouvé à {full_path}")

        print("\n⚠️ Aucun fichier créé physiquement")
        return False

    except Exception as e:
        print(f"\n❌ ERREUR: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = asyncio.run(test_simple())
    sys.exit(0 if success else 1)
