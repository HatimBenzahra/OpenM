#!/usr/bin/env python3
"""Test final avec OpenRouter"""

import os
import sys
import asyncio

# Configure OpenRouter AVANT tout import
os.environ['OLLAMA_URL'] = 'https://openrouter.ai/api/v1'

# Ajoute agent au path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'agent'))

from src.orchestrators.smart_orchestrator import execute


async def main():
    print("="*70)
    print("🧪 TEST FINAL - Agent IA avec OpenRouter")
    print("="*70)
    print("✓ Backend: OpenRouter")
    print("✓ Modèle: deepseek/deepseek-v3.2")
    print("="*70)

    task = "Créer un fichier hello.txt avec le message 'Bonjour depuis OpenRouter!'"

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
        print(f"Status     : {result.status.value}")
        print(f"Score      : {result.quality_score}/10")
        print(f"Itérations : {result.iterations}")
        print(f"Fichiers   : {result.files_created}")
        print(f"Workspace  : {result.workspace}")

        # Vérifie les fichiers créés
        success = False
        if result.files_created:
            print(f"\n📁 Vérification des fichiers:")
            for f in result.files_created:
                full_path = os.path.join(result.workspace, f)
                exists = os.path.exists(full_path)
                print(f"   - {f}: {'✅ Existe' if exists else '❌ Manquant'}")

                if exists:
                    with open(full_path, 'r') as file:
                        content = file.read()
                        print(f"     Contenu: {content[:100]}")
                    success = True

        print("\n" + "="*70)

        if success:
            print("✅ TEST RÉUSSI! L'agent fonctionne avec OpenRouter!")
        else:
            print("⚠️ TEST PARTIEL - Voir détails ci-dessus")

        return success

    except Exception as e:
        print(f"\n❌ ERREUR: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
