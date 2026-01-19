#!/usr/bin/env python3
"""Patch le système pour utiliser OpenRouter"""

import sys

# Patch avant tout import
import os
os.environ['OLLAMA_URL'] = 'https://openrouter.ai/api/v1'

# Remplace le module llm
import src.core.llm_unified as llm_module
sys.modules['src.core.llm'] = llm_module

# Maintenant on peut importer normalement
from src.orchestrators.smart_orchestrator import execute
import asyncio


async def test():
    """Test avec OpenRouter"""
    print("🧪 TEST AVEC OPENROUTER\n")

    result = await execute(
        task="Créer un fichier test.txt avec 'Hello OpenRouter!'",
        min_quality_score=5.0,
        max_iterations=2
    )

    print(f"\n✅ Résultat: {result.status.value}")
    print(f"📁 Fichiers: {result.files_created}")
    print(f"📂 Workspace: {result.workspace}")

    # Vérifie les fichiers
    for f in result.files_created:
        path = os.path.join(result.workspace, f)
        if os.path.exists(path):
            print(f"\n✅ {f} créé!")
            with open(path) as file:
                print(f"   {file.read()}")


if __name__ == "__main__":
    asyncio.run(test())
