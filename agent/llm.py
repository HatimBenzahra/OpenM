"""Client LLM - OpenRouter (compatible OpenAI API)"""

import httpx
import json
import re
from typing import Optional, List, Dict, Any
from config import config


class LLMClient:
    """Client async pour OpenRouter (API compatible OpenAI)"""

    def __init__(self, model: str = None):
        self.base_url = config.OPENROUTER_URL
        self.api_key = config.OPENROUTER_API_KEY
        self.model = model or config.MODEL
        self.client = httpx.AsyncClient(timeout=config.LLM_TIMEOUT)

    async def generate(
        self,
        prompt: str,
        system: str = None,
        temperature: float = 0.7,
        model: str = None
    ) -> str:
        """Génère une réponse"""

        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        payload = {
            "model": model or self.model,
            "messages": messages,
            "temperature": temperature
        }

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/agent-ia",
            "X-Title": "Agent IA"
        }

        response = await self.client.post(
            f"{self.base_url}/chat/completions",
            json=payload,
            headers=headers
        )

        result = response.json()

        if "error" in result:
            raise Exception(f"OpenRouter error: {result['error']}")

        return result["choices"][0]["message"]["content"]

    async def chat(
        self,
        messages: List[Dict[str, str]],
        system: str = None,
        temperature: float = 0.7,
        model: str = None
    ) -> Dict[str, Any]:
        """Chat avec historique"""

        all_messages = []
        if system:
            all_messages.append({"role": "system", "content": system})
        all_messages.extend(messages)

        payload = {
            "model": model or self.model,
            "messages": all_messages,
            "temperature": temperature
        }

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/agent-ia",
            "X-Title": "Agent IA"
        }

        response = await self.client.post(
            f"{self.base_url}/chat/completions",
            json=payload,
            headers=headers
        )

        return response.json()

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
            temperature=0.3,  # Plus déterministe pour JSON
            model=model
        )

        return self._parse_json_response(response)

    def _parse_json_response(self, response: str) -> Dict:
        """Parse une réponse JSON de manière robuste"""

        # Nettoie la réponse
        response = response.strip()

        # Enlève les ```json si présents
        if response.startswith("```"):
            lines = response.split("\n")
            # Trouve la fin du bloc
            end_idx = len(lines) - 1
            for i in range(len(lines) - 1, 0, -1):
                if lines[i].strip() == "```":
                    end_idx = i
                    break
            response = "\n".join(lines[1:end_idx])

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
        """Parse JSON de manière robuste avec fallbacks"""

        # Nettoie le texte
        text = text.strip()

        # Enlève les blocs de code markdown
        if "```json" in text:
            text = re.sub(r'```json\s*', '', text)
            text = re.sub(r'```\s*$', '', text)
        elif "```" in text:
            text = re.sub(r'```\w*\s*', '', text)
            text = re.sub(r'```\s*', '', text)

        # Essaie de trouver le JSON
        json_match = re.search(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', text, re.DOTALL)
        if not json_match:
            json_match = re.search(r'\{.*\}', text, re.DOTALL)

        if json_match:
            json_str = json_match.group()

            try:
                return json.loads(json_str)
            except json.JSONDecodeError:
                # Essaie de corriger les échappements
                json_str = json_str.replace("\\'", "'")
                json_str = re.sub(r'\\(?!["\\/bfnrtu])', r'\\\\', json_str)

                try:
                    return json.loads(json_str)
                except json.JSONDecodeError:
                    # Dernier recours: extraire les champs manuellement
                    result = {}

                    # Extraire thinking
                    thinking_match = re.search(r'"thinking"\s*:\s*"([^"]*(?:\\"[^"]*)*)"', text)
                    if thinking_match:
                        result["thinking"] = thinking_match.group(1).replace('\\"', '"')

                    # Extraire action
                    action_match = re.search(r'"action"\s*:\s*"(\w+)"', text)
                    if action_match:
                        result["action"] = action_match.group(1)

                    # Extraire command
                    command_match = re.search(r'"command"\s*:\s*"([^"]*(?:\\"[^"]*)*)"', text)
                    if command_match:
                        result["action_input"] = {"command": command_match.group(1).replace('\\"', '"')}

                    # Extraire query
                    query_match = re.search(r'"query"\s*:\s*"([^"]*(?:\\"[^"]*)*)"', text)
                    if query_match:
                        result["action_input"] = {"query": query_match.group(1).replace('\\"', '"')}

                    # Extraire message
                    message_match = re.search(r'"message"\s*:\s*"([^"]*(?:\\"[^"]*)*)"', text)
                    if message_match:
                        result["message"] = message_match.group(1).replace('\\"', '"')

                    if result.get("action"):
                        return result

        return None

    async def close(self):
        await self.client.aclose()


# Alias pour compatibilité
OllamaClient = LLMClient

# Instance globale
llm = LLMClient()
