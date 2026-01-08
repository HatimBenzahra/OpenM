#!/usr/bin/env python3
"""Point d'entrée principal de l'Agent Intelligent v2.0

Nouvelle architecture basée sur la RÉFLEXION:
1. COMPRENDRE - Analyse profonde de la demande
2. DÉCOMPOSER - Division en sous-problèmes
3. EXÉCUTER - Exécution adaptative avec réflexion
4. CRITIQUER - Auto-évaluation du travail
5. ITÉRER - Amélioration jusqu'à satisfaction
"""

import asyncio
import sys

# Mode d'exécution
EXECUTION_MODE = "smart"  # "smart" (nouveau), "intelligent" (ancien itératif), "legacy" (basique)


async def main():
    """Point d'entrée principal"""

    print("""
╔══════════════════════════════════════════════════════════════════════╗
║              🧠 AGENT IA INTELLIGENT v2.0 - SMART MODE               ║
║                                                                      ║
║     Agent qui RÉFLÉCHIT avant d'agir et CRITIQUE son travail         ║
║                                                                      ║
║  Comprendre → Décomposer → Exécuter → Critiquer → Améliorer          ║
╚══════════════════════════════════════════════════════════════════════╝
    """)

    # Mode interactif ou argument
    if len(sys.argv) > 1:
        task = " ".join(sys.argv[1:])
    else:
        print("Entrez votre tâche (ou 'quit' pour quitter):")
        print("Exemples:")
        print("  - Créer une app full-stack de gestion de tâches")
        print("  - Rédiger un rapport LaTeX sur l'IA en 2025")
        print("  - Créer une présentation sur le machine learning")
        print("  - Développer un script Python pour analyser des données")
        print("  - Préparer un guide d'entretien technique")
        print()
        task = input(">>> ").strip()

        if task.lower() in ['quit', 'exit', 'q']:
            print("Au revoir! 👋")
            return

    if not task:
        print("❌ Aucune tâche spécifiée")
        return

    # Exécute la tâche avec le mode approprié
    if EXECUTION_MODE == "smart":
        # ================================================
        # NOUVEAU MODE INTELLIGENT v2.0
        # ================================================
        from src.orchestrators.smart_orchestrator import execute

        print(f"\n🚀 Démarrage en mode SMART...")
        print(f"📋 Tâche: {task}")
        print(f"{'─'*60}")

        result = await execute(
            task,
            min_quality_score=6.0,   # Score minimum pour accepter le résultat
            max_iterations=3,         # Maximum d'itérations d'amélioration
            auto_improve=True         # Amélioration automatique si score < min
        )

        # Affiche le résumé
        print("\n" + "=" * 70)
        print("📊 RÉSUMÉ FINAL")
        print("=" * 70)
        print(f"   Status: {result.status.value}")
        print(f"   Qualité: {result.quality_score}/10")
        print(f"   Itérations: {result.iterations}")
        print(f"   Sous-problèmes: {result.subproblems_completed}/{result.subproblems_total}")
        print(f"   Workspace: {result.workspace}")

        if result.files_created:
            print(f"\n   📁 Fichiers créés:")
            for f in result.files_created:
                print(f"      - {f}")

        if result.understanding:
            print(f"\n   🎯 Ce qui a été compris:")
            print(f"      Quoi: {result.understanding.what[:80]}...")
            print(f"      Pourquoi: {result.understanding.why[:80]}...")

        if result.critique:
            verdict = result.critique.get("verdict", "")
            if verdict:
                print(f"\n   💬 Verdict: {verdict}")

            strengths = result.critique.get("strengths", [])
            if strengths:
                print(f"\n   ✅ Points forts:")
                for s in strengths[:3]:
                    print(f"      - {s}")

            weaknesses = result.critique.get("weaknesses", [])
            if weaknesses:
                print(f"\n   ⚠️ Points à améliorer:")
                for w in weaknesses[:3]:
                    print(f"      - {w}")

        if result.errors:
            print(f"\n   ❌ Erreurs rencontrées:")
            for e in result.errors[:5]:
                print(f"      - {e[:80]}...")

        print("\n" + "=" * 70)
        print(f"📄 Rapport complet: {result.workspace}/execution_report.json")
        print("=" * 70)

    elif EXECUTION_MODE == "intelligent":
        # ================================================
        # ANCIEN MODE INTELLIGENT (workflows)
        # ================================================
        from src.orchestrators.intelligent_orchestrator import execute
        result = await execute(task)

        print("\n" + "=" * 70)
        print("📊 RÉSUMÉ FINAL")
        print("=" * 70)
        print(f"Status: {result.status.value}")
        print(f"Workspace: {result.workspace}")
        print(f"Phases complétées: {result.phases_completed}/{result.phases_total}")

        if result.memory:
            files = list(result.memory.files.keys())
            if files:
                print(f"Fichiers créés: {files}")

        if result.error:
            print(f"Erreur: {result.error}")

        print("=" * 70)

    else:
        # ================================================
        # MODE LEGACY (planifier + dispatcher)
        # ================================================
        from src.orchestrators.orchestrator import execute
        result = await execute(task)

        print("\n" + "=" * 70)
        print("📊 RÉSUMÉ FINAL")
        print("=" * 70)
        print(f"Status: {result.status.value}")
        print(f"Workspace: {result.workspace}")

        if result.plan:
            print(f"Étapes planifiées: {result.plan.total_steps}")

        if result.dispatch_result:
            print(f"Étapes réussies: {len(result.dispatch_result.completed_steps)}")
            print(f"Étapes échouées: {len(result.dispatch_result.failed_steps)}")

        if result.error:
            print(f"Erreur: {result.error}")

        print("=" * 70)


async def interactive_mode():
    """Mode interactif avec boucle continue"""

    print("""
╔══════════════════════════════════════════════════════════════════════╗
║              🧠 AGENT IA INTELLIGENT v2.0 - MODE INTERACTIF          ║
╚══════════════════════════════════════════════════════════════════════╝
    """)

    while True:
        print("\nEntrez votre tâche (ou 'quit' pour quitter, 'help' pour l'aide):")
        task = input("\n>>> ").strip()

        if task.lower() in ['quit', 'exit', 'q']:
            print("Au revoir! 👋")
            break
        elif task.lower() == 'help':
            show_help()
            continue
        elif task.lower() == 'examples':
            show_examples()
            continue
        elif not task:
            continue

        from src.orchestrators.smart_orchestrator import execute

        result = await execute(
            task,
            min_quality_score=6.0,
            max_iterations=2,
            auto_improve=True
        )

        print(f"\n✅ Terminé! Workspace: {result.workspace}")
        print(f"   Qualité: {result.quality_score}/10")


def show_help():
    """Affiche l'aide"""
    print("""
📚 AIDE - Agent IA Intelligent v2.0

COMMANDES:
  quit, exit, q    - Quitter l'agent
  help             - Afficher cette aide
  examples         - Voir des exemples de tâches

TYPES DE TÂCHES SUPPORTÉES:
  - Développement  : Apps, scripts, APIs, sites web
  - Documents      : Rapports, articles, présentations
  - Recherche      : Analyse, comparaisons, synthèses
  - Données        : Visualisations, graphiques, tableaux
  - Général        : Tout ce qui peut être fait via terminal

COMMENT ÇA MARCHE:
  1. L'agent COMPREND votre demande en profondeur
  2. Il DÉCOMPOSE le problème en sous-problèmes
  3. Il EXÉCUTE chaque sous-problème en réfléchissant
  4. Il CRITIQUE son propre travail
  5. Il AMÉLIORE si nécessaire

TIPS:
  - Soyez précis dans vos demandes
  - Mentionnez le format souhaité (PDF, HTML, Python, etc.)
  - Indiquez le niveau de qualité attendu
    """)


def show_examples():
    """Affiche des exemples de tâches"""
    print("""
📝 EXEMPLES DE TÂCHES

DÉVELOPPEMENT:
  - "Créer une API REST en FastAPI avec CRUD pour gérer des utilisateurs"
  - "Développer un script Python pour scraper les prix sur Amazon"
  - "Créer une page HTML/CSS/JS pour un portfolio"

DOCUMENTS:
  - "Rédiger un rapport LaTeX sur l'évolution de l'IA en 2025"
  - "Créer une présentation Beamer sur le machine learning"
  - "Écrire un article de blog sur les meilleures pratiques DevOps"

RECHERCHE:
  - "Comparer GPT-4, Claude et Gemini avec un tableau récapitulatif"
  - "Analyser les tendances du marché de la tech en 2025"
  - "Rechercher et synthétiser les dernières avancées en IA générative"

DONNÉES:
  - "Créer un graphique comparant les performances des LLMs"
  - "Générer un dashboard avec matplotlib sur les ventes"
  - "Visualiser les données du fichier data.csv"

AUTRES:
  - "Préparer un guide d'entretien technique pour développeur Python"
  - "Créer un script bash pour automatiser les backups"
  - "Générer un fichier README.md pour mon projet GitHub"
    """)


def run():
    """Lance l'agent"""
    try:
        if len(sys.argv) > 1 and sys.argv[1] == "--interactive":
            asyncio.run(interactive_mode())
        else:
            asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n⚠️  Agent interrompu par l'utilisateur")
        print("🧹 Nettoyage en cours...")
    except asyncio.CancelledError:
        print("\n\n⚠️  Opération annulée")
        print("🧹 Nettoyage en cours...")
    except Exception as e:
        print(f"\n\n❌ Erreur: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    run()
