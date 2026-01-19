#!/usr/bin/env python3
"""Test direct de l'API OpenRouter"""

import asyncio
import httpx
import json
import os

async def test_api():
    api_key = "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"

    headers = {
        "Authorization": f"Bearer {api_key}",
        "HTTP-Referer": "https://github.com/agent-ia",
        "X-Title": "Agent IA Test"
    }

    payload = {
        "model": "deepseek/deepseek-v3.2",
        "messages": [
            {"role": "user", "content": "Réponds juste 'Bonjour' en un mot"}
        ]
    }

    async with httpx.AsyncClient(timeout=30) as client:
        try:
            response = await client.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers=headers,
                json=payload
            )

            print(f"Status: {response.status_code}")
            print(f"Response:\n{json.dumps(response.json(), indent=2)}")

        except Exception as e:
            print(f"Erreur: {e}")
            import traceback
            traceback.print_exc()

asyncio.run(test_api())
