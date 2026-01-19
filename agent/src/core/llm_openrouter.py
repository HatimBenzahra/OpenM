"""Client LLM compatible Ollama et OpenRouter"""

import httpx
import json
import re
import os
from typing import Optional, List, Dict, Any
from src.core.config import config


class UnifiedLLMClient:
    """Client LLM qui peut utiliser Ollama ou OpenRouter"""

    def __init__(self, model: str = None, use_openrouter: bool = None):
        # Détermine quel backend utiliser
        if use_openrouter is None:
            # Auto-detect: essaie OpenRouter si clé API présente
            use_openrouter = bool(config.OPENROUTER_API_KEY)

        self.use_openrouter = use_openrouter

        if self.use_openrouter:
            self.base_url = config.OPENROUTER_URL
            self.model = model or os.getenv('OPENROUTER_MODEL', 'deepseek/deepseek-v3.2')
            self.api_key = config.OPENROUTER_API_KEY
            print(f"   🌐 Utilisation d'OpenRouter (modèle: {self.model})")
        else:
            self.base_url = config.OLLAMA_URL
            self.model = model or config.MODEL
            self.api_key = None
            print(f"   🦙 Utilisation d'Ollama (modèle: {self.model})")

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

        if self.use_openrouter:
            return await self._generate_openrouter(prompt, system, temperature, model)
        else:
            return await self._generate_ollama(prompt, system, temperature, model, images)

    async def _generate_ollama(
        self,
        prompt: str,
        system: str = None,
        temperature: float = 0.7,
        model: str = None,
        images: List[str] = None
    ) -> str:
        """Génère avec Ollama"""
        payload = {
            "model": model or self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature
            }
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

    async def _generate_openrouter(
        self,
        prompt: str,
        system: str = None,
        temperature: float = 0.7,
        model: str = None
    ) -> str:
        """Génère avec OpenRouter (format OpenAI compatible)"""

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

        response = await self.client.post(
            f"{self.base_url}/chat/completions",
            headers=headers,
            json=payload
        )

        response.raise_for_status()
        result = response.json()

        if "error" in result:
            raise Exception(f"OpenRouter error: {result['error']}")

        return result["choices"][0]["message"]["content"]

    async def generate_json(
        self,
        prompt: str,
        system: str = None,
        model: str = None
    ) -> Dict:
        """Génère et parse du JSON"""

        full_prompt = f"{prompt}\n\nRéponds UNIQUEMENT en JSON valide, sans texte avant ou après."

        response = await self.generate(
            prompt=full_prompt,
            system=system,
            temperature=0.3,
            model=model
        )

        return self._parse_json_response(response)

    def _parse_json_response(self, response: str) -> Dict:
        """Parse une réponse JSON de manière robuste"""

        response = response.strip()

        # Enlève les tags <think>...</think>
        response = re.sub(r'<think>.*?</think>', '', response, flags=re.DOTALL)
        response = response.strip()

        # Enlève les ```json si présents
        if response.startswith("```"):
            lines = response.split("\n")
            end_idx = len(lines) - 1
            for i in range(len(lines) - 1, 0, -1):
                if lines[i].strip() == "```":
                    end_idx = i
                    break
            response = "\n".join(lines[1:end_idx])

        # Enlève texte avant le JSON
        json_start = response.find('{')
        if json_start > 0:
            response = response[json_start:]

        # Essai direct
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            pass

        # Essai avec extraction regex
        result = self._try_parse_json(response)
        if result:
            return result

        return {"error": "Invalid JSON", "raw": response[:500]}

    def _try_parse_json(self, text: str) -> Optional[Dict]:
        """Parse JSON de manière robuste"""
        text = text.strip()
        text = re.sub(r'<think>.*?</think>', '', text, flags=re.DOTALL)

        if "```json" in text:
            text = re.sub(r'```json\s*', '', text)
            text = re.sub(r'```\s*$', '', text)
        elif "```" in text:
            text = re.sub(r'```\w*\s*', '', text)
            text = re.sub(r'```\s*', '', text)

        text = text.strip()

        first_brace = text.find('{')
        last_brace = text.rfind('}')

        if first_brace != -1 and last_brace != -1 and last_brace > first_brace:
            json_str = text[first_brace:last_brace + 1]

            try:
                return json.loads(json_str)
            except json.JSONDecodeError:
                pass

            json_str_clean = json_str.replace("\\'", "'")
            json_str_clean = re.sub(r'\\(?!["\\/bfnrtu])', r'\\\\', json_str_clean)
            json_str_clean = re.sub(r'(?<!\\)\n', '\\n', json_str_clean)

            try:
                return json.loads(json_str_clean)
            except json.JSONDecodeError:
                pass

        return None

    async def close(self):
        await self.client.aclose()


# Alias pour compatibilité
OllamaClient = UnifiedLLMClient
LLMClient = UnifiedLLMClient
