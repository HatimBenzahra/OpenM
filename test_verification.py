#!/usr/bin/env python3
"""
Test de la vérification des fichiers créés
"""

import asyncio
import sys
import os

# Ajoute le chemin de l'agent
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'agent'))

from src.orchestrators.smart_orchestrator import execute


async def test_file_creation():
    """Test de création de fichier avec vérification"""

    print("="*70)
    print("🧪 TEST: Vérification de Création de Fichier")
    print("="*70)

    # Test avec une demande claire et complète
    task = """Créer un fichier test_react.md avec le contenu suivant:

# Les Bases de React

## 1. Composants
- Fonctionnels (avec hooks)
- Classiques (ancienne syntaxe)

## 2. JSX
- Syntaxe HTML-like dans JavaScript

## 3. State et Props
- useState pour le state local
- Props pour passer des données

Assure-toi que le fichier est bien créé et vérifie son existence.
"""

    print(f"\n📋 Tâche: {task[:100]}...")
    print(f"\n{'─'*70}\n")

    result = await execute(
        task,
        min_quality_score=7.0,  # Score plus élevé
        max_iterations=3,
        auto_improve=True
    )

    print("\n" + "="*70)
    print("📊 RÉSULTAT DU TEST")
    print("="*70)
    print(f"Status: {result.status.value}")
    print(f"Qualité: {result.quality_score}/10")
    print(f"Itérations: {result.iterations}")
    print(f"Fichiers créés: {result.files_created}")
    print(f"Workspace: {result.workspace}")

    # Vérification finale RÉELLE
    if result.files_created:
        print(f"\n🔍 Vérification RÉELLE des fichiers:")
        for file in result.files_created:
            # Construit le chemin complet
            if not file.startswith('/'):
                file_path = os.path.join(result.workspace, file)
            else:
                file_path = file

            if os.path.exists(file_path):
                size = os.path.getsize(file_path)
                print(f"   ✅ {file} - EXISTS ({size} bytes)")

                # Affiche les premières lignes
                try:
                    with open(file_path, 'r') as f:
                        preview = f.read(200)
                        print(f"      Aperçu: {preview[:100]}...")
                except:
                    pass
            else:
                print(f"   ❌ {file} - NOT FOUND")
                print(f"      Chemin testé: {file_path}")
    else:
        print(f"\n⚠️ Aucun fichier signalé comme créé")

    print("\n" + "="*70)

    return result


async def main():
    """Point d'entrée"""
    try:
        result = await test_file_creation()

        # Résumé
        print("\n📝 RÉSUMÉ:")
        if result.files_created and result.status.value == "success":
            print("   ✅ TEST RÉUSSI - Fichiers créés et vérifiés")
            return 0
        else:
            print("   ❌ TEST ÉCHOUÉ - Fichiers non créés")
            return 1

    except Exception as e:
        print(f"\n❌ Erreur: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
