"""Client LLM unifié - supporte Ollama ET OpenRouter"""

import httpx
import json
import re
import os
from typing import Optional, List, Dict, Any
from src.core.config import config


class UnifiedLLMClient:
    """Client qui peut utiliser Ollama OU OpenRouter selon la configuration"""

    def __init__(self, model: str = None):
        # Détecte quel backend utiliser
        self.base_url = os.getenv('OLLAMA_URL', config.OLLAMA_URL)

        # Si URL contient "openrouter", on utilise OpenRouter
        self.is_openrouter = 'openrouter' in self.base_url.lower()

        if self.is_openrouter:
            self.api_key = config.OPENROUTER_API_KEY
            self.model = model or os.getenv('OPENROUTER_MODEL', 'deepseek/deepseek-v3.2')
        else:
            self.api_key = None
            self.model = model or config.MODEL

        self.client = httpx.AsyncClient(timeout=config.LLM_TIMEOUT)

    async def generate(
        self,
        prompt: str,
        system: str = None,
        temperature: float = 0.7,
        model: str = None,
        images: List[str] = None
    ) -> str:
        """Génère une réponse"""

        if self.is_openrouter:
            return await self._openrouter_generate(prompt, system, temperature, model)
        else:
            return await self._ollama_generate(prompt, system, temperature, model, images)

    async def _ollama_generate(self, prompt: str, system: str, temperature: float, model: str, images: List[str] = None) -> str:
        """Génération avec Ollama API"""
        payload = {
            "model": model or self.model,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": temperature}
        }

        if system:
            payload["system"] = system
        if images:
            payload["images"] = images

        response = await self.client.post(
            f"{self.base_url}/api/generate",
            json=payload
        )
        result = response.json()

        if "error" in result:
            raise Exception(f"Ollama error: {result['error']}")

        return result.get("response", "")

    async def _openrouter_generate(self, prompt: str, system: str, temperature: float, model: str) -> str:
        """Génération avec OpenRouter API (compatible OpenAI)"""
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "HTTP-Referer": "https://github.com/agent-ia",
            "X-Title": "Agent IA Smart"
        }

        payload = {
            "model": model or self.model,
            "messages": messages,
            "temperature": temperature
        }

        print(f"   🌐 OpenRouter Request: {model or self.model}")

        response = await self.client.post(
            f"{self.base_url}/chat/completions",
            headers=headers,
            json=payload
        )

        response.raise_for_status()
        result = response.json()

        content = result["choices"][0]["message"]["content"]
        print(f"   ✅ OpenRouter Response ({len(content)} chars)")

        return content

    async def generate_json(self, prompt: str, system: str = None, model: str = None) -> Dict:
        """Génère et parse du JSON"""
        full_prompt = f"{prompt}\n\nRéponds UNIQUEMENT en JSON valide."

        response = await self.generate(
            prompt=full_prompt,
            system=system,
            temperature=0.3,
            model=model
        )

        return self._parse_json(response)

    def _parse_json(self, response: str) -> Dict:
        """Parse JSON robuste"""
        response = response.strip()

        # Nettoie les balises
        response = re.sub(r'<think>.*?</think>', '', response, flags=re.DOTALL).strip()

        # Nettoie les ```
        if '```' in response:
            response = re.sub(r'```json\s*', '', response)
            response = re.sub(r'```\s*', '', response).strip()

        # Trouve le JSON
        start = response.find('{')
        end = response.rfind('}')

        if start != -1 and end != -1:
            json_str = response[start:end+1]
            try:
                return json.loads(json_str)
            except:
                pass

        return {"error": "Invalid JSON", "raw": response[:200]}

    async def close(self):
        await self.client.aclose()


# Remplace l'ancien client
OllamaClient = UnifiedLLMClient
