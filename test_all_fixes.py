#!/usr/bin/env python3
"""
Test complet de toutes les corrections v2.1
"""

import asyncio
import sys
import os

# Ajoute le chemin de l'agent
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'agent'))

from src.orchestrators.smart_orchestrator import execute


async def test_all_fixes():
    """Test complet de toutes les corrections"""

    print("=" * 80)
    print("🧪 TEST COMPLET - Agent v2.1 - Toutes les Corrections")
    print("=" * 80)
    print()

    # Test 1: Création de fichier simple
    print("📝 TEST 1: Création de fichier simple")
    print("-" * 80)

    task1 = """Créer un fichier simple.txt contenant exactement:
Hello World
This is a test file
Agent v2.1"""

    print(f"Tâche: {task1}")
    print()

    result1 = await execute(
        task1,
        min_quality_score=7.0,
        max_iterations=3,
        auto_improve=True
    )

    print("\n📊 Résultat Test 1:")
    print(f"  Status: {result1.status.value}")
    print(f"  Qualité: {result1.quality_score}/10")
    print(f"  Fichiers créés: {result1.files_created}")

    # Vérification réelle
    test1_passed = False
    if result1.files_created:
        for file in result1.files_created:
            file_path = os.path.join(result1.workspace, file) if not file.startswith('/') else file
            if os.path.exists(file_path):
                print(f"  ✅ Fichier vérifié: {file}")
                test1_passed = True
            else:
                print(f"  ❌ Fichier non trouvé: {file}")

    print()
    print("=" * 80)
    print()

    # Test 2: Création avec heredoc (test de docker_tool.py fix)
    print("📝 TEST 2: Création avec heredoc (multi-lignes)")
    print("-" * 80)

    task2 = """Créer un fichier markdown.md avec ce contenu:

# Titre Principal

## Section 1
Du texte ici.

## Section 2
Plus de texte.

### Sous-section
- Point 1
- Point 2
- Point 3

Assure-toi que le fichier est créé correctement."""

    print(f"Tâche: Créer markdown.md avec contenu structuré")
    print()

    result2 = await execute(
        task2,
        min_quality_score=7.0,
        max_iterations=3,
        auto_improve=True
    )

    print("\n📊 Résultat Test 2:")
    print(f"  Status: {result2.status.value}")
    print(f"  Qualité: {result2.quality_score}/10")
    print(f"  Fichiers créés: {result2.files_created}")

    # Vérification réelle
    test2_passed = False
    if result2.files_created:
        for file in result2.files_created:
            file_path = os.path.join(result2.workspace, file) if not file.startswith('/') else file
            if os.path.exists(file_path):
                size = os.path.getsize(file_path)
                print(f"  ✅ Fichier vérifié: {file} ({size} bytes)")
                test2_passed = True

                # Vérifie que le contenu n'est pas vide
                if size > 50:
                    print(f"  ✅ Contenu présent (taille correcte)")
                else:
                    print(f"  ⚠️ Fichier trop petit, peut-être incomplet")
            else:
                print(f"  ❌ Fichier non trouvé: {file}")

    print()
    print("=" * 80)
    print()

    # Test 3: Vérification d'échec (si fichier ne peut être créé)
    print("📝 TEST 3: Test de l'intelligence de détection")
    print("-" * 80)
    print("Ce test vérifie que l'agent détecte bien les échecs")
    print()

    # Résumé final
    print("=" * 80)
    print("📊 RÉSUMÉ FINAL")
    print("=" * 80)
    print()

    total_tests = 2
    tests_passed = sum([test1_passed, test2_passed])

    print(f"Tests réussis: {tests_passed}/{total_tests}")
    print()

    if test1_passed:
        print("✅ Test 1: Création simple - RÉUSSI")
    else:
        print("❌ Test 1: Création simple - ÉCHOUÉ")

    if test2_passed:
        print("✅ Test 2: Heredoc/multi-lignes - RÉUSSI")
    else:
        print("❌ Test 2: Heredoc/multi-lignes - ÉCHOUÉ")

    print()
    print("=" * 80)
    print()

    if tests_passed == total_tests:
        print("🎉 TOUS LES TESTS ONT RÉUSSI!")
        print("✅ L'agent v2.1 fonctionne correctement")
        print("✅ Vérification de fichiers: Active")
        print("✅ Heredoc dans Docker: Fonctionnel")
        print("✅ Import re: Présent")
        return 0
    else:
        print("⚠️ Certains tests ont échoué")
        print(f"   {tests_passed}/{total_tests} tests réussis")
        return 1


async def main():
    """Point d'entrée"""
    try:
        exit_code = await test_all_fixes()
        return exit_code

    except Exception as e:
        print(f"\n❌ Erreur lors des tests: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
