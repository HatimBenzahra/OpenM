#!/usr/bin/env python3
"""Test direct de l'API OpenRouter"""

import asyncio
import httpx
import json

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
            print("🔍 Test de l'API OpenRouter...")
            response = await client.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers=headers,
                json=payload
            )

            print(f"✅ Status: {response.status_code}\n")
            result = response.json()
            print(f"Réponse complète:")
            print(json.dumps(result, indent=2, ensure_ascii=False))

            if "choices" in result:
                print(f"\n✅ Message: {result['choices'][0]['message']['content']}")
            else:
                print(f"\n❌ Pas de 'choices' dans la réponse")

        except Exception as e:
            print(f"❌ Erreur: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_api())
