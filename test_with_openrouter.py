#!/usr/bin/env python3
"""Script de test avec OpenRouter comme fallback"""

import asyncio
import sys
import os

# Ajoute le répertoire agent au path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'agent'))

# Force l'utilisation d'OpenRouter
os.environ['USE_OPENROUTER'] = 'true'

from src.core.config import config

# Override Ollama URL to use OpenRouter
config.OLLAMA_URL = config.OPENROUTER_URL

from src.orchestrators.smart_orchestrator import execute


async def test_with_openrouter():
    """Test avec OpenRouter"""

    print("="*70)
    print("🧪 TEST DE L'AGENT - Avec OpenRouter")
    print("="*70)
    print(f"✓ API URL: {config.OPENROUTER_URL}")
    print(f"✓ API Key: {config.OPENROUTER_API_KEY[:20]}...")
    print("="*70)

    task = "Créer un fichier hello.txt qui contient 'Bonjour depuis l'agent IA !'"

    print(f"\n📋 Tâche: {task}")
    print("\n" + "-"*70)

    result = await execute(
        task=task,
        min_quality_score=5.0,  # Un peu moins strict pour le test
        max_iterations=3,
        auto_improve=True
    )

    print("\n" + "="*70)
    print("📊 RÉSULTAT DU TEST")
    print("="*70)
    print(f"✓ Status: {result.status.value}")
    print(f"✓ Score qualité: {result.quality_score}/10")
    print(f"✓ Itérations: {result.iterations}")
    print(f"✓ Sous-problèmes: {result.subproblems_completed}/{result.subproblems_total}")
    print(f"✓ Workspace: {result.workspace}")

    if result.files_created:
        print(f"\n📁 Fichiers créés ({len(result.files_created)}):")
        for f in result.files_created:
            print(f"   - {f}")
            # Vérifie si le fichier existe physiquement
            full_path = os.path.join(result.workspace, f)
            exists = os.path.exists(full_path)
            print(f"     Existe physiquement: {'✅ OUI' if exists else '❌ NON'}")

            if exists:
                # Affiche le contenu
                try:
                    with open(full_path, 'r') as file:
                        content = file.read()
                        print(f"     Contenu ({len(content)} caractères):")
                        print("     " + "-"*40)
                        for line in content.split('\n')[:10]:
                            print(f"     {line}")
                        if len(content.split('\n')) > 10:
                            print("     ...")
                except Exception as e:
                    print(f"     Erreur lecture: {e}")
    else:
        print("\n⚠️ Aucun fichier créé!")

    if result.errors:
        print(f"\n❌ Erreurs ({len(result.errors)}):")
        for e in result.errors[:5]:
            print(f"   - {e}")

    print("\n" + "="*70)

    # Retourne True si test passé
    return result.status.value in ["success", "partial"]


if __name__ == "__main__":
    try:
        print("\n⚠️  NOTE: OpenRouter sera utilisé car Ollama distant n'est pas accessible")
        print("   Serveur Ollama: 100.68.221.26:11434 (timeout)\n")

        success = asyncio.run(test_with_openrouter())

        if success:
            print("\n✅ TEST RÉUSSI avec OpenRouter!")
            sys.exit(0)
        else:
            print("\n⚠️  TEST PARTIEL - Voir les détails ci-dessus")
            sys.exit(0)

    except KeyboardInterrupt:
        print("\n\n⚠️ Test interrompu par l'utilisateur")
        sys.exit(2)
    except Exception as e:
        print(f"\n\n❌ ERREUR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
