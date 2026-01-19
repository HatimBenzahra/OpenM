"""Client LLM - Ollama avec sélection intelligente de modèle"""

import httpx
import json
import re
import os
from typing import Optional, List, Dict, Any
from enum import Enum
from src.core.config import config


class TaskType(Enum):
    """Types de tâches pour sélection du modèle"""
    GENERAL = "general"      # Chat, raisonnement général
    CODE = "code"            # Génération/analyse de code
    FAST = "fast"            # Tâches rapides, planification
    REASONING = "reasoning"  # Raisonnement complexe
    VISION = "vision"        # Analyse d'images


def get_model_for_task(task_type: TaskType) -> str:
    """Retourne le modèle optimal pour un type de tâche"""
    mapping = {
        TaskType.GENERAL: config.MODEL_GENERAL,
        TaskType.CODE: config.MODEL_CODE,
        TaskType.FAST: config.MODEL_FAST,
        TaskType.REASONING: config.MODEL_REASONING,
        TaskType.VISION: config.MODEL_VISION,
    }
    return mapping.get(task_type, config.MODEL)


def detect_task_type(prompt: str, tools: List[str] = None) -> TaskType:
    """Détecte automatiquement le type de tâche"""
    prompt_lower = prompt.lower()
    tools = tools or []

    # Mots-clés pour la détection
    code_keywords = ["code", "script", "python", "fonction", "class", "def ", "import ",
                     "programme", "api", "endpoint", "debug", "fix", "bug", "compile"]
    reasoning_keywords = ["analyse", "compare", "explique", "pourquoi", "stratégie",
                          "plan", "optimise", "architecture", "design"]

    # Détection par mots-clés
    if any(kw in prompt_lower for kw in code_keywords):
        return TaskType.CODE

    if any(kw in prompt_lower for kw in reasoning_keywords):
        return TaskType.REASONING

    # Détection par outils requis
    if "code" in tools or "file" in tools:
        return TaskType.CODE

    return TaskType.GENERAL


class LLMClient:
    """Client async pour Ollama avec sélection intelligente de modèle"""

    def __init__(self, model: str = None, task_type: TaskType = None):
        self.base_url = config.OLLAMA_URL

        # Sélection du modèle
        if model:
            self.model = model
        elif task_type:
            self.model = get_model_for_task(task_type)
        else:
            self.model = config.MODEL

        self.client = httpx.AsyncClient(timeout=config.LLM_TIMEOUT)

    async def generate(
        self,
        prompt: str,
        system: str = None,
        temperature: float = 0.7,
        model: str = None,
        images: List[str] = None  # Pour le modèle vision (base64)
    ) -> str:
        """Génère une réponse"""

        # Détecte si on utilise OpenRouter
        is_openrouter = 'openrouter' in self.base_url.lower()

        if is_openrouter:
            # Format OpenAI/OpenRouter
            messages = []
            if system:
                messages.append({"role": "system", "content": system})
            messages.append({"role": "user", "content": prompt})

            headers = {
                "Authorization": f"Bearer {config.OPENROUTER_API_KEY}",
                "HTTP-Referer": "https://github.com/agent-ia",
                "X-Title": "Agent IA Smart"
            }

            payload = {
                "model": model or os.getenv('OPENROUTER_MODEL', 'deepseek/deepseek-v3.2'),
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
            return result["choices"][0]["message"]["content"]

        else:
            # Format Ollama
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

    async def chat(
        self,
        messages: List[Dict[str, str]],
        system: str = None,
        temperature: float = 0.7,
        model: str = None
    ) -> Dict[str, Any]:
        """Chat avec historique"""

        all_messages = messages.copy()
        if system:
            all_messages = [{"role": "system", "content": system}] + all_messages

        payload = {
            "model": model or self.model,
            "messages": all_messages,
            "stream": False,
            "options": {
                "temperature": temperature
            }
        }

        response = await self.client.post(
            f"{self.base_url}/api/chat",
            json=payload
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

        # Enlève les tags <think>...</think> (certains modèles comme qwen3)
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

        # Enlève texte avant le JSON (certains modèles ajoutent du blabla)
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
        """Parse JSON de manière robuste avec fallbacks"""

        text = text.strip()

        # Enlève les tags <think>
        text = re.sub(r'<think>.*?</think>', '', text, flags=re.DOTALL)

        # Enlève les blocs de code markdown
        if "```json" in text:
            text = re.sub(r'```json\s*', '', text)
            text = re.sub(r'```\s*$', '', text)
        elif "```" in text:
            text = re.sub(r'```\w*\s*', '', text)
            text = re.sub(r'```\s*', '', text)

        text = text.strip()

        # Trouve le premier { et le dernier }
        first_brace = text.find('{')
        last_brace = text.rfind('}')

        if first_brace != -1 and last_brace != -1 and last_brace > first_brace:
            json_str = text[first_brace:last_brace + 1]

            # Essai 1: Parse direct
            try:
                return json.loads(json_str)
            except json.JSONDecodeError:
                pass

            # Essai 2: Nettoie les caractères problématiques
            json_str_clean = json_str.replace("\\'", "'")
            json_str_clean = re.sub(r'\\(?!["\\/bfnrtu])', r'\\\\', json_str_clean)
            # Remplace les sauts de ligne dans les strings
            json_str_clean = re.sub(r'(?<!\\)\n', '\\n', json_str_clean)

            try:
                return json.loads(json_str_clean)
            except json.JSONDecodeError:
                pass

            # Essai 3: Extraction manuelle des champs
            result = self._extract_fields_manually(text)
            if result:
                return result

        return None

    def _extract_fields_manually(self, text: str) -> Optional[Dict]:
        """Extrait les champs manuellement quand le JSON est malformé"""
        result = {}

        # Champs pour thinking_engine (compréhension)
        what_match = re.search(r'"what"\s*:\s*"([^"]*(?:\\"[^"]*)*)"', text)
        if what_match:
            result["what"] = what_match.group(1).replace('\\"', '"')

        why_match = re.search(r'"why"\s*:\s*"([^"]*(?:\\"[^"]*)*)"', text)
        if why_match:
            result["why"] = why_match.group(1).replace('\\"', '"')

        who_match = re.search(r'"who"\s*:\s*"([^"]*(?:\\"[^"]*)*)"', text)
        if who_match:
            result["who"] = who_match.group(1).replace('\\"', '"')

        output_format_match = re.search(r'"output_format"\s*:\s*"([^"]*(?:\\"[^"]*)*)"', text)
        if output_format_match:
            result["output_format"] = output_format_match.group(1).replace('\\"', '"')

        quality_match = re.search(r'"quality_level"\s*:\s*"(\w+)"', text)
        if quality_match:
            result["quality_level"] = quality_match.group(1)

        complexity_match = re.search(r'"estimated_complexity"\s*:\s*"(\w+)"', text)
        if complexity_match:
            result["estimated_complexity"] = complexity_match.group(1)

        reasoning_match = re.search(r'"reasoning"\s*:\s*"([^"]*(?:\\"[^"]*)*)"', text)
        if reasoning_match:
            result["reasoning"] = reasoning_match.group(1).replace('\\"', '"')

        # Champs pour action (subagent)
        thinking_match = re.search(r'"thinking"\s*:\s*"([^"]*(?:\\"[^"]*)*)"', text)
        if thinking_match:
            result["thinking"] = thinking_match.group(1).replace('\\"', '"')

        action_match = re.search(r'"action"\s*:\s*"(\w+)"', text)
        if action_match:
            result["action"] = action_match.group(1)

        decision_match = re.search(r'"decision"\s*:\s*"(\w+)"', text)
        if decision_match:
            result["decision"] = decision_match.group(1)

        command_match = re.search(r'"command"\s*:\s*"([^"]*(?:\\"[^"]*)*)"', text)
        if command_match:
            result["action_input"] = {"command": command_match.group(1).replace('\\"', '"')}

        query_match = re.search(r'"query"\s*:\s*"([^"]*(?:\\"[^"]*)*)"', text)
        if query_match:
            result["action_input"] = {"query": query_match.group(1).replace('\\"', '"')}

        url_match = re.search(r'"url"\s*:\s*"([^"]*(?:\\"[^"]*)*)"', text)
        if url_match:
            result["action_input"] = {"url": url_match.group(1).replace('\\"', '"')}

        message_match = re.search(r'"message"\s*:\s*"([^"]*(?:\\"[^"]*)*)"', text)
        if message_match:
            result["message"] = message_match.group(1).replace('\\"', '"')

        # Extraction des listes (arrays)
        for list_field in ["constraints", "success_criteria", "required_knowledge", "required_skills"]:
            list_match = re.search(rf'"{list_field}"\s*:\s*\[(.*?)\]', text, re.DOTALL)
            if list_match:
                items_str = list_match.group(1)
                items = re.findall(r'"([^"]*)"', items_str)
                result[list_field] = items

        # Si on a extrait quelque chose d'utile
        if result.get("what") or result.get("action") or result.get("decision"):
            # Ajoute des valeurs par défaut pour les champs manquants
            if "what" in result:
                result.setdefault("why", "Non spécifié")
                result.setdefault("who", "Utilisateur")
                result.setdefault("constraints", [])
                result.setdefault("success_criteria", ["Tâche complétée"])
                result.setdefault("required_knowledge", [])
                result.setdefault("required_skills", [])
                result.setdefault("output_format", "fichier")
                result.setdefault("quality_level", "good")
                result.setdefault("estimated_complexity", "medium")
            return result

        return None

    async def close(self):
        await self.client.aclose()


# Alias pour compatibilité
OllamaClient = LLMClient

# Instance globale
llm = LLMClient()
