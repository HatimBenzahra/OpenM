#!/usr/bin/env python3
"""Script de test pour l'agent"""

import asyncio
import sys
import os

# Ajoute le répertoire agent au path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'agent'))

from src.orchestrators.smart_orchestrator import execute


async def test_simple_task():
    """Test avec une tâche simple : créer un fichier Hello World"""

    print("="*70)
    print("🧪 TEST DE L'AGENT - Tâche simple")
    print("="*70)

    task = "Créer un fichier hello.py qui affiche 'Bonjour le monde!' quand on l'exécute"

    print(f"\n📋 Tâche: {task}")
    print("\n" + "-"*70)

    result = await execute(
        task=task,
        min_quality_score=6.0,
        max_iterations=5,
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
                with open(full_path, 'r') as file:
                    content = file.read()
                    print(f"     Contenu ({len(content)} caractères):")
                    print("     " + "-"*40)
                    for line in content.split('\n')[:10]:
                        print(f"     {line}")
                    if len(content.split('\n')) > 10:
                        print("     ...")
    else:
        print("\n⚠️ Aucun fichier créé!")

    if result.errors:
        print(f"\n❌ Erreurs ({len(result.errors)}):")
        for e in result.errors[:5]:
            print(f"   - {e}")

    print("\n" + "="*70)

    # Retourne True si test passé
    return (
        result.status.value in ["success", "partial"] and
        len(result.files_created) > 0 and
        result.quality_score >= 6.0
    )


if __name__ == "__main__":
    try:
        success = asyncio.run(test_simple_task())

        if success:
            print("\n✅ TEST RÉUSSI!")
            sys.exit(0)
        else:
            print("\n❌ TEST ÉCHOUÉ!")
            sys.exit(1)

    except KeyboardInterrupt:
        print("\n\n⚠️ Test interrompu par l'utilisateur")
        sys.exit(2)
    except Exception as e:
        print(f"\n\n❌ ERREUR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
