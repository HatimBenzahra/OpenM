#!/usr/bin/env python3
"""Test complet de TOUS les outils de l'agent"""

import os
import sys
import asyncio

# Configure OpenRouter
os.environ['OLLAMA_URL'] = 'https://openrouter.ai/api/v1'

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'agent'))

from src.orchestrators.smart_orchestrator import execute


async def main():
    print("="*70)
    print("🧪 TEST COMPLET - Tous les Outils de l'Agent")
    print("="*70)

    # Prompt qui force l'utilisation de TOUS les outils
    task = """
Crée un rapport complet sur Python en utilisant TOUS mes outils disponibles:

1. RECHERCHE WEB (search): Trouve les dernières nouveautés Python 2024-2025
2. RECHERCHE APPROFONDIE (deepsearch): Cherche des tutoriels Python avancés
3. SCRAPING (scraper): Récupère le contenu d'une page Python (ex: docs.python.org)
4. TERMINAL (terminal):
   - Créer un fichier rapport_python.md
   - Créer un script test.py avec un Hello World
   - Lister les fichiers créés
   - Afficher le contenu du script

Le rapport final doit contenir:
- Les infos des recherches web
- Les tutoriels trouvés
- Le contenu scrapé
- La liste des fichiers créés
- Le contenu du script Python

Utilise TOUS les outils au moins une fois pour me prouver qu'ils fonctionnent !
"""

    print(f"📋 Tâche:\n{task}\n")
    print("="*70)

    try:
        result = await execute(
            task=task,
            min_quality_score=6.0,
            max_iterations=3,
            auto_improve=True
        )

        print("\n" + "="*70)
        print("📊 RÉSULTAT DU TEST")
        print("="*70)
        print(f"Status       : {result.status.value}")
        print(f"Score        : {result.quality_score}/10")
        print(f"Itérations   : {result.iterations}")
        print(f"Sous-problèmes: {result.subproblems_completed}/{result.subproblems_total}")
        print(f"Fichiers     : {len(result.files_created)}")

        # Affiche les fichiers créés
        if result.files_created:
            print(f"\n📁 Fichiers créés:")
            for f in result.files_created:
                full_path = os.path.join(result.workspace, f)
                if os.path.exists(full_path):
                    size = os.path.getsize(full_path)
                    print(f"   ✅ {f} ({size} bytes)")

                    # Affiche un aperçu
                    with open(full_path, 'r') as file:
                        preview = file.read()[:200]
                        print(f"      Aperçu: {preview}...")
                else:
                    print(f"   ❌ {f} (non trouvé)")

        # Vérifie l'utilisation des outils
        print(f"\n🔧 VÉRIFICATION DES OUTILS:")

        # Parse le rapport d'exécution pour voir quels outils ont été utilisés
        report_path = os.path.join(result.workspace, "execution_report.json")
        if os.path.exists(report_path):
            import json
            with open(report_path) as f:
                report = json.load(f)

            outils_utilises = set()
            if "subproblem_results" in report:
                for sp_result in report["subproblem_results"]:
                    # Analyse les actions pour détecter les outils
                    actions = str(sp_result)
                    if "search" in actions.lower():
                        outils_utilises.add("🔍 Web Search")
                    if "deepsearch" in actions.lower():
                        outils_utilises.add("🔎 Deep Search")
                    if "scrape" in actions.lower() or "scraper" in actions.lower():
                        outils_utilises.add("🌐 Web Scraper")
                    if "terminal" in actions.lower() or "command" in actions.lower():
                        outils_utilises.add("💻 Terminal")

            if outils_utilises:
                print("   Outils détectés:")
                for outil in sorted(outils_utilises):
                    print(f"      ✅ {outil}")
            else:
                print("   ⚠️ Impossible de détecter les outils utilisés")

        # Erreurs
        if result.errors:
            print(f"\n❌ Erreurs ({len(result.errors)}):")
            for e in result.errors[:3]:
                print(f"   - {e}")

        print("\n" + "="*70)

        # Verdict
        success = (
            result.status.value in ["success", "partial"] and
            len(result.files_created) >= 2 and  # Au moins 2 fichiers
            result.quality_score >= 6.0
        )

        if success:
            print("✅ TEST RÉUSSI! Tous les outils semblent fonctionnels!")
            print(f"\n📂 Workspace: {result.workspace}")
            print("   Tu peux explorer les fichiers créés pour voir le détail.")
        else:
            print("⚠️ TEST PARTIEL - Vérifier les détails")

        return success

    except Exception as e:
        print(f"\n❌ ERREUR: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print("\n🎯 Ce test va utiliser TOUS les outils disponibles:")
    print("   1. Web Search (recherche rapide)")
    print("   2. Deep Search (recherche approfondie)")
    print("   3. Web Scraper (extraction de contenu)")
    print("   4. Terminal (création fichiers, commandes)")
    print("\n⏱️ Durée estimée: 3-5 minutes\n")

    success = asyncio.run(main())
    sys.exit(0 if success else 1)
