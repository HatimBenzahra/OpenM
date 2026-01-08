"""ThinkingEngine - Le cerveau de l'agent intelligent

Ce module implémente un système de réflexion profonde qui permet à l'agent de:
1. COMPRENDRE vraiment ce qu'on lui demande
2. DÉCOMPOSER le problème en sous-problèmes
3. PLANIFIER de manière adaptative
4. RÉFLÉCHIR avant chaque action
5. CRITIQUER son propre travail
6. S'ADAPTER en cours de route

L'idée clé: l'agent ne suit pas un workflow fixe, il RÉFLÉCHIT.
"""

import json
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime

from src.core.llm import OllamaClient
from src.core.config import config


class ThoughtType(Enum):
    """Types de pensées de l'agent"""
    UNDERSTAND = "understand"
    DECOMPOSE = "decompose"
    PLAN = "plan"
    DECIDE = "decide"
    REFLECT = "reflect"
    CRITIQUE = "critique"
    ADAPT = "adapt"


@dataclass
class Thought:
    """Une pensée de l'agent"""
    type: ThoughtType
    content: str
    reasoning: str
    confidence: float
    timestamp: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> dict:
        return {
            "type": self.type.value,
            "content": self.content,
            "reasoning": self.reasoning,
            "confidence": self.confidence,
            "timestamp": self.timestamp.isoformat()
        }


@dataclass
class Understanding:
    """Compréhension profonde de la tâche"""
    original_task: str
    what: str
    why: str
    who: str
    constraints: List[str]
    success_criteria: List[str]
    required_knowledge: List[str]
    required_skills: List[str]
    output_format: str
    quality_level: str
    estimated_complexity: str

    def to_dict(self) -> dict:
        return {
            "original_task": self.original_task,
            "what": self.what,
            "why": self.why,
            "who": self.who,
            "constraints": self.constraints,
            "success_criteria": self.success_criteria,
            "required_knowledge": self.required_knowledge,
            "required_skills": self.required_skills,
            "output_format": self.output_format,
            "quality_level": self.quality_level,
            "estimated_complexity": self.estimated_complexity
        }


@dataclass
class SubProblem:
    """Un sous-problème identifié"""
    id: str
    title: str
    description: str
    type: str
    dependencies: List[str]
    inputs: List[str]
    outputs: List[str]
    approach: str
    estimated_effort: str

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "type": self.type,
            "dependencies": self.dependencies,
            "inputs": self.inputs,
            "outputs": self.outputs,
            "approach": self.approach,
            "estimated_effort": self.estimated_effort
        }


def get_understand_prompt(task: str) -> str:
    """Génère le prompt de compréhension"""
    return f"""Tu es un agent intelligent qui doit COMPRENDRE EN PROFONDEUR ce qu'on lui demande.

## Ta tâche
{task}

## Instructions
Analyse cette demande en profondeur. Pose-toi ces questions:

1. **QUOI** - Qu'est-ce qu'on me demande EXACTEMENT de produire/faire?
2. **POURQUOI** - Quel est l'objectif RÉEL derrière cette demande?
3. **POUR QUI** - Quel est le contexte et l'audience?
4. **CONTRAINTES** - Quelles sont les limitations?
5. **SUCCÈS** - Comment savoir si j'ai réussi?
6. **CONNAISSANCES** - De quoi ai-je besoin comme informations?
7. **COMPÉTENCES** - Quelles capacités utiliser?

## IMPORTANT - Format de réponse
Tu DOIS répondre UNIQUEMENT avec un objet JSON valide, sans texte avant ou après.
Ne mets PAS de balises ```json```, juste le JSON brut.

Le JSON doit avoir exactement ces champs:
- "what": string (ce qui doit être produit)
- "why": string (objectif réel)
- "who": string (audience cible)
- "constraints": array de strings
- "success_criteria": array de strings
- "required_knowledge": array de strings
- "required_skills": array de strings
- "output_format": string (ex: "fichier Python", "document PDF")
- "quality_level": "draft" ou "good" ou "excellent"
- "estimated_complexity": "simple" ou "medium" ou "complex"
- "reasoning": string (ton raisonnement)

Exemple de format attendu:
{{"what": "...", "why": "...", "who": "...", "constraints": [], "success_criteria": [], "required_knowledge": [], "required_skills": [], "output_format": "...", "quality_level": "good", "estimated_complexity": "medium", "reasoning": "..."}}
"""


def get_decompose_prompt(understanding_dict: dict) -> str:
    """Génère le prompt de décomposition"""
    understanding_json = json.dumps(understanding_dict, ensure_ascii=False, indent=2)

    return f"""Tu es un agent intelligent qui doit DÉCOMPOSER un problème en sous-problèmes.

## Compréhension de la tâche
{understanding_json}

## Principe
Un problème complexe = plusieurs problèmes simples enchaînés.

Chaque sous-problème doit être:
- ATOMIQUE: Une seule chose à faire
- TESTABLE: On peut vérifier si c'est fait
- ORDONNÉ: Dans un ordre logique

## Types de sous-problèmes
- "research": Collecter des informations
- "create": Créer quelque chose de nouveau
- "transform": Transformer une entrée en sortie
- "verify": Vérifier/valider quelque chose

## IMPORTANT - Format de réponse
Tu DOIS répondre UNIQUEMENT avec un objet JSON valide.
Ne mets PAS de balises ```json```, juste le JSON brut.

Le JSON doit avoir:
- "total_subproblems": number
- "execution_order": array de strings (IDs)
- "subproblems": array d'objets avec:
  - "id": string (ex: "sp1")
  - "title": string
  - "description": string
  - "type": "research" ou "create" ou "transform" ou "verify"
  - "dependencies": array de strings (IDs des dépendances)
  - "inputs": array de strings
  - "outputs": array de strings
  - "approach": string
  - "estimated_effort": "minimal" ou "small" ou "medium" ou "large"
- "reasoning": string

Exemple:
{{"total_subproblems": 2, "execution_order": ["sp1", "sp2"], "subproblems": [{{"id": "sp1", "title": "...", "description": "...", "type": "create", "dependencies": [], "inputs": [], "outputs": [], "approach": "...", "estimated_effort": "small"}}], "reasoning": "..."}}
"""


def get_decide_prompt(context: str, subproblem_dict: dict, history: str) -> str:
    """Génère le prompt de décision d'action"""
    sp_json = json.dumps(subproblem_dict, ensure_ascii=False, indent=2)
    sp_type = subproblem_dict.get("type", "create")

    # Instructions spécifiques selon le type de sous-problème
    type_instructions = {
        "research": """## INSTRUCTIONS POUR RECHERCHE
Tu dois COLLECTER des informations. Utilise search/deepsearch.
- Fais 2-3 recherches variées puis dis "done"
- Ne répète JAMAIS la même recherche
- Quand tu as assez d'infos → "done" avec un résumé""",

        "transform": """## INSTRUCTIONS POUR TRANSFORMATION
Tu dois UTILISER les informations déjà collectées (voir Contexte).
- NE FAIS PAS de nouvelles recherches - utilise ce qui est dans le contexte
- Utilise "terminal" pour créer des fichiers (tableaux, données structurées)
- Ou utilise "think" pour synthétiser puis "done" avec le résultat
- INTERDIT: search/deepsearch - tu as déjà les données!""",

        "create": """## INSTRUCTIONS POUR CRÉATION
Tu dois PRODUIRE quelque chose de COMPLET et FONCTIONNEL.

⚠️ RÈGLES CRITIQUES:
1. Crée UN SEUL fichier COMPLET qui fonctionne de bout en bout
2. N'écrase PAS un fichier que tu viens de créer - une fois créé, c'est TERMINÉ
3. Inclus TOUT le code nécessaire dans le fichier (imports, fonctions, main, etc.)
4. Après avoir créé le fichier, dis "done" - ne recrée pas le même fichier!

📝 SYNTAXE pour créer un fichier:
cat > nom_fichier.ext << 'ENDOFFILE'
contenu COMPLET ici...
ENDOFFILE

❌ INTERDIT:
- Créer plusieurs fichiers fragmentés
- Recréer le même fichier plusieurs fois
- Faire des recherches (type=create, pas research!)
- Utiliser echo -e avec des guillemets

✅ OBLIGATOIRE:
- Le fichier doit être EXÉCUTABLE/UTILISABLE tel quel
- Inclure toute la logique, pas juste un squelette
- Une fois créé → action "done" immédiatement""",

        "verify": """## INSTRUCTIONS POUR VÉRIFICATION
Tu dois VÉRIFIER le travail fait.
- Utilise "terminal" pour lire/tester les fichiers (cat, head, ls, etc.)
- Fais 2-3 vérifications maximum puis dis "done"
- Vérifie que les critères de succès sont atteints
- Si tout OK → "done" avec "result": "Vérification OK: ..."
- Si problème → "done" avec "result": "Problème détecté: ..."
- NE RÉPÈTE PAS la même vérification!"""
    }

    instruction = type_instructions.get(sp_type, type_instructions["create"])

    return f"""Tu es un agent intelligent qui doit DÉCIDER de la prochaine action.

## Contexte actuel (UTILISE CES INFORMATIONS!)
{context}

## Sous-problème en cours
{sp_json}

{instruction}

## Historique des actions récentes
{history}

## Outils disponibles
- "terminal": Exécuter des commandes bash (POUR CRÉER/MODIFIER)
- "search": Recherche web rapide (SEULEMENT pour type=research)
- "deepsearch": Recherche approfondie (SEULEMENT pour type=research)
- "scrape": Extraire contenu d'URL (SEULEMENT pour type=research)
- "think": Réfléchir/synthétiser
- "done": TERMINER avec résultat/résumé
- "blocked": Signaler blocage impossible

## Règles CRITIQUES pour les commandes TERMINAL
1. Pour créer un fichier avec contenu, utilise TOUJOURS ce format:
   cat > fichier.ext << 'ENDOFFILE'
   contenu COMPLET...
   ENDOFFILE
2. N'utilise JAMAIS echo -e avec des tableaux ou du texte complexe
3. Pour les caractères spéciaux français (é, è, à), utilise le heredoc ci-dessus
4. Évite les guillemets imbriqués - ils causent des erreurs
5. Une fois un fichier créé → NE LE RECRÉE PAS, passe à "done"

## Règles CRITIQUES générales
1. Si type=transform ou create → PAS DE RECHERCHE, utilise terminal ou think
2. Si tu as déjà fait 2+ recherches → dis "done" avec un résumé
3. NE RÉPÈTE JAMAIS une action identique:
   - Si tu as créé fichier.py → NE RECRÉE PAS fichier.py, dis "done"
   - Si une recherche échoue → change la query, pas juste réessayer
4. Quand le travail est fait → "done" immédiatement
5. Si une erreur se répète 2 fois → utilise "think" pour réfléchir à une autre méthode
6. REGARDE L'HISTORIQUE: si tu vois "fichiers créés" dans le contexte, ta tâche est TERMINÉE

## Format de réponse (JSON uniquement)
{{"thinking": "...", "decision": "terminal|search|think|done", "action_input": {{"command": "..."}}, "expected_outcome": "...", "confidence": 0.9}}
"""


def get_critique_prompt(task: str, criteria: List[str], work: str, files: dict) -> str:
    """Génère le prompt de critique"""
    criteria_str = "\n".join([f"- {c}" for c in criteria])
    files_str = "\n".join([f"- {k}: {v}" for k, v in files.items()])

    return f"""Tu es un CRITIQUE exigeant qui évalue le travail d'un agent IA.

## Tâche originale
{task}

## Critères de succès
{criteria_str}

## Travail produit
{work}

## Fichiers créés
{files_str}

## Ta mission
Évalue le travail de manière HONNÊTE et EXIGEANTE.

## Niveaux
- EXCELLENT (9-10): Dépasse les attentes
- GOOD (7-8): Répond aux attentes
- ACCEPTABLE (5-6): Minimum fait
- INSUFFICIENT (3-4): Éléments manquants
- FAILED (0-2): Ne répond pas

## IMPORTANT - Format de réponse
Réponds UNIQUEMENT avec un JSON valide, sans balises ```json```.

Champs requis:
- "score": number (0-10)
- "level": string
- "strengths": array de strings
- "weaknesses": array de strings
- "missing_elements": array de strings
- "suggestions": array de strings
- "verdict": string (résumé en une phrase)
- "should_improve": boolean
- "improvement_priority": array de strings

Exemple:
{{"score": 7, "level": "GOOD", "strengths": ["..."], "weaknesses": ["..."], "missing_elements": [], "suggestions": ["..."], "verdict": "Bon travail", "should_improve": false, "improvement_priority": []}}
"""


def get_adapt_prompt(plan: str, done: str, feedback: dict, problems: List[str]) -> str:
    """Génère le prompt d'adaptation"""
    feedback_json = json.dumps(feedback, ensure_ascii=False, indent=2)
    problems_str = "\n".join([f"- {p}" for p in problems])

    return f"""Tu es un agent intelligent qui doit S'ADAPTER suite à un feedback.

## Plan initial
{plan}

## Ce qui a été fait
{done}

## Feedback reçu
{feedback_json}

## Problèmes identifiés
{problems_str}

## Questions à te poser
1. Qu'est-ce qui n'a pas marché et POURQUOI?
2. Dois-je RECOMMENCER ou juste CORRIGER?
3. Quelle nouvelle approche?

## IMPORTANT - Format de réponse
Réponds UNIQUEMENT avec un JSON valide.

Champs requis:
- "analysis": string
- "root_cause": string
- "strategy": "restart" ou "fix" ou "enhance" ou "pivot"
- "new_approach": string
- "specific_fixes": array de strings
- "lessons_learned": array de strings
- "confidence_in_new_approach": number (0-1)

Exemple:
{{"analysis": "...", "root_cause": "...", "strategy": "fix", "new_approach": "...", "specific_fixes": [], "lessons_learned": [], "confidence_in_new_approach": 0.8}}
"""


class ThinkingEngine:
    """Moteur de réflexion de l'agent intelligent"""

    def __init__(self):
        self.thoughts: List[Thought] = []
        self.understanding: Optional[Understanding] = None
        self.subproblems: List[SubProblem] = []

    async def understand(self, task: str) -> Understanding:
        """Phase 1: Comprendre profondément la tâche"""
        print("\n" + "="*60)
        print("🧠 PHASE 1: COMPRÉHENSION PROFONDE")
        print("="*60)

        llm = OllamaClient(model=config.MODEL_REASONING)

        try:
            prompt = get_understand_prompt(task)
            response = await llm.generate_json(
                prompt,
                system="Tu es un assistant qui analyse les tâches. Réponds UNIQUEMENT en JSON valide."
            )

            # Vérifie si erreur de parsing
            if "error" in response:
                print(f"⚠️ Parsing JSON échoué, utilisation des valeurs par défaut")
                response = {
                    "what": task,
                    "why": "Accomplir la tâche demandée",
                    "who": "Utilisateur",
                    "constraints": [],
                    "success_criteria": ["Tâche complétée avec succès"],
                    "required_knowledge": [],
                    "required_skills": ["terminal"],
                    "output_format": "fichier",
                    "quality_level": "good",
                    "estimated_complexity": "medium",
                    "reasoning": "Analyse par défaut"
                }

            self.understanding = Understanding(
                original_task=task,
                what=response.get("what", task),
                why=response.get("why", "Non spécifié"),
                who=response.get("who", "Utilisateur"),
                constraints=response.get("constraints", []),
                success_criteria=response.get("success_criteria", ["Tâche complétée"]),
                required_knowledge=response.get("required_knowledge", []),
                required_skills=response.get("required_skills", []),
                output_format=response.get("output_format", "fichier"),
                quality_level=response.get("quality_level", "good"),
                estimated_complexity=response.get("estimated_complexity", "medium")
            )

            self.thoughts.append(Thought(
                type=ThoughtType.UNDERSTAND,
                content=self.understanding.what,
                reasoning=response.get("reasoning", ""),
                confidence=0.9
            ))

            print(f"\n📋 QUOI: {self.understanding.what}")
            print(f"🎯 POURQUOI: {self.understanding.why}")
            print(f"👤 POUR QUI: {self.understanding.who}")
            print(f"📊 COMPLEXITÉ: {self.understanding.estimated_complexity}")
            print(f"✅ CRITÈRES DE SUCCÈS:")
            for c in self.understanding.success_criteria[:3]:
                print(f"   - {c}")

            return self.understanding

        finally:
            await llm.close()

    async def decompose(self) -> List[SubProblem]:
        """Phase 2: Décomposer en sous-problèmes"""
        if not self.understanding:
            raise ValueError("Doit d'abord comprendre la tâche")

        print("\n" + "="*60)
        print("🔧 PHASE 2: DÉCOMPOSITION EN SOUS-PROBLÈMES")
        print("="*60)

        llm = OllamaClient(model=config.MODEL_REASONING)

        try:
            prompt = get_decompose_prompt(self.understanding.to_dict())
            response = await llm.generate_json(
                prompt,
                system="Tu es un assistant qui décompose les tâches. Réponds UNIQUEMENT en JSON valide."
            )

            # Vérifie si erreur de parsing
            if "error" in response or "subproblems" not in response:
                print(f"⚠️ Parsing JSON échoué, création d'un sous-problème par défaut")
                response = {
                    "total_subproblems": 1,
                    "execution_order": ["sp1"],
                    "subproblems": [{
                        "id": "sp1",
                        "title": "Exécuter la tâche",
                        "description": self.understanding.what,
                        "type": "create",
                        "dependencies": [],
                        "inputs": [],
                        "outputs": [self.understanding.output_format],
                        "approach": "Exécution directe via terminal",
                        "estimated_effort": "medium"
                    }],
                    "reasoning": "Tâche simple exécutée en une étape"
                }

            self.subproblems = []
            for sp_data in response.get("subproblems", []):
                sp = SubProblem(
                    id=sp_data.get("id", f"sp{len(self.subproblems)+1}"),
                    title=sp_data.get("title", "Sous-tâche"),
                    description=sp_data.get("description", ""),
                    type=sp_data.get("type", "create"),
                    dependencies=sp_data.get("dependencies", []),
                    inputs=sp_data.get("inputs", []),
                    outputs=sp_data.get("outputs", []),
                    approach=sp_data.get("approach", ""),
                    estimated_effort=sp_data.get("estimated_effort", "medium")
                )
                self.subproblems.append(sp)

            self.thoughts.append(Thought(
                type=ThoughtType.DECOMPOSE,
                content=f"{len(self.subproblems)} sous-problèmes identifiés",
                reasoning=response.get("reasoning", ""),
                confidence=0.85
            ))

            print(f"\n📝 {len(self.subproblems)} SOUS-PROBLÈMES IDENTIFIÉS:")
            for sp in self.subproblems:
                deps = f" (après: {', '.join(sp.dependencies)})" if sp.dependencies else ""
                print(f"   [{sp.id}] {sp.title} ({sp.type}){deps}")

            return self.subproblems

        finally:
            await llm.close()

    async def decide_action(
        self,
        context: str,
        current_subproblem: SubProblem,
        action_history: List[Dict]
    ) -> Dict[str, Any]:
        """Phase 3: Décider de la prochaine action"""

        llm = OllamaClient(model=config.MODEL_REASONING)

        try:
            history_str = "\n".join([
                f"- {a.get('action', 'unknown')}: {str(a.get('result', 'no result'))[:100]}"
                for a in action_history[-10:]
            ]) if action_history else "Aucune action précédente"

            prompt = get_decide_prompt(context, current_subproblem.to_dict(), history_str)
            response = await llm.generate_json(
                prompt,
                system="Tu es un assistant qui décide des actions. Réponds UNIQUEMENT en JSON valide."
            )

            # Vérifie si erreur de parsing
            if "error" in response or "decision" not in response:
                print(f"⚠️ Parsing JSON échoué, action par défaut")
                response = {
                    "thinking": "Exécution directe",
                    "decision": "terminal",
                    "action_input": {"command": "echo 'Action par défaut'"},
                    "expected_outcome": "Résultat",
                    "confidence": 0.5
                }

            self.thoughts.append(Thought(
                type=ThoughtType.DECIDE,
                content=f"Décision: {response.get('decision', 'unknown')}",
                reasoning=response.get("thinking", ""),
                confidence=response.get("confidence", 0.7)
            ))

            return response

        finally:
            await llm.close()

    async def critique(
        self,
        task: str,
        success_criteria: List[str],
        work_produced: str,
        files_created: Dict[str, str]
    ) -> Dict[str, Any]:
        """Phase 4: Critiquer le travail produit"""

        print("\n" + "="*60)
        print("🔍 PHASE: CRITIQUE ET ÉVALUATION")
        print("="*60)

        llm = OllamaClient(model=config.MODEL_REASONING)

        try:
            prompt = get_critique_prompt(task, success_criteria, work_produced, files_created)
            response = await llm.generate_json(
                prompt,
                system="Tu es un critique exigeant. Réponds UNIQUEMENT en JSON valide."
            )

            # Vérifie si erreur de parsing
            if "error" in response or "score" not in response:
                print(f"⚠️ Parsing JSON échoué, score par défaut")
                response = {
                    "score": 5.0,
                    "level": "ACCEPTABLE",
                    "strengths": ["Tâche tentée"],
                    "weaknesses": ["Évaluation non disponible"],
                    "missing_elements": [],
                    "suggestions": [],
                    "verdict": "Évaluation incomplète",
                    "should_improve": False,
                    "improvement_priority": []
                }

            self.thoughts.append(Thought(
                type=ThoughtType.CRITIQUE,
                content=response.get("verdict", ""),
                reasoning=f"Score: {response.get('score', 0)}/10",
                confidence=0.9
            ))

            score = response.get("score", 0)
            level = response.get("level", "UNKNOWN")
            print(f"\n📊 SCORE: {score}/10 ({level})")
            print(f"💬 VERDICT: {response.get('verdict', '')}")

            return response

        finally:
            await llm.close()

    async def adapt(
        self,
        initial_plan: str,
        work_done: str,
        feedback: Dict[str, Any],
        problems: List[str]
    ) -> Dict[str, Any]:
        """Phase 5: S'adapter suite au feedback"""

        print("\n" + "="*60)
        print("🔄 PHASE: ADAPTATION")
        print("="*60)

        llm = OllamaClient(model=config.MODEL_REASONING)

        try:
            prompt = get_adapt_prompt(initial_plan, work_done, feedback, problems)
            response = await llm.generate_json(
                prompt,
                system="Tu es un assistant qui s'adapte. Réponds UNIQUEMENT en JSON valide."
            )

            # Vérifie si erreur de parsing
            if "error" in response or "strategy" not in response:
                response = {
                    "analysis": "Analyse non disponible",
                    "root_cause": "Inconnu",
                    "strategy": "fix",
                    "new_approach": "Continuer avec l'approche actuelle",
                    "specific_fixes": [],
                    "lessons_learned": [],
                    "confidence_in_new_approach": 0.5
                }

            self.thoughts.append(Thought(
                type=ThoughtType.ADAPT,
                content=response.get("new_approach", ""),
                reasoning=response.get("analysis", ""),
                confidence=response.get("confidence_in_new_approach", 0.7)
            ))

            print(f"\n📋 STRATÉGIE: {response.get('strategy', 'unknown')}")
            print(f"💡 NOUVELLE APPROCHE: {response.get('new_approach', '')[:150]}...")

            return response

        finally:
            await llm.close()

    def get_thought_summary(self) -> str:
        """Retourne un résumé des pensées"""
        if not self.thoughts:
            return "Aucune pensée enregistrée"

        summary = []
        for t in self.thoughts:
            summary.append(f"[{t.type.value}] {t.content} (confiance: {t.confidence:.0%})")

        return "\n".join(summary)

    def export_thoughts(self) -> List[Dict]:
        """Exporte toutes les pensées"""
        return [t.to_dict() for t in self.thoughts]


# Test
async def test_thinking():
    """Test du ThinkingEngine"""
    engine = ThinkingEngine()

    task = "Créer un script Python qui affiche Hello World"

    understanding = await engine.understand(task)
    print(f"\n\nCompréhension: {understanding.to_dict()}")

    subproblems = await engine.decompose()
    print(f"\n\nSous-problèmes: {[sp.to_dict() for sp in subproblems]}")

    print(f"\n\n{'='*60}")
    print("RÉSUMÉ DES PENSÉES")
    print("="*60)
    print(engine.get_thought_summary())


if __name__ == "__main__":
    import asyncio
    asyncio.run(test_thinking())
