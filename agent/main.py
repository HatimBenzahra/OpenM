#!/usr/bin/env python3
"""Point d'entrée principal de l'Agent IA"""

import asyncio
import sys
from orchestrator import execute, TaskResult


async def main():
    """Point d'entrée principal"""

    print("""
╔══════════════════════════════════════════════════════════════════════╗
║                        🤖 AGENT IA AUTONOME                          ║
║                                                                      ║
║  Un agent intelligent qui planifie et exécute des tâches complexes   ║
║  avec accès terminal illimité et recherche web                       ║
╚══════════════════════════════════════════════════════════════════════╝
    """)

    # Mode interactif ou argument
    if len(sys.argv) > 1:
        task = " ".join(sys.argv[1:])
    else:
        print("Entrez votre tâche (ou 'quit' pour quitter):")
        task = input("\n>>> ").strip()

        if task.lower() in ['quit', 'exit', 'q']:
            print("Au revoir! 👋")
            return

    if not task:
        print("❌ Aucune tâche spécifiée")
        return

    # Exécute la tâche
    result = await execute(task)

    # Affiche le résumé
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


def run():
    """Lance l'agent"""
    asyncio.run(main())


if __name__ == "__main__":
    run()
