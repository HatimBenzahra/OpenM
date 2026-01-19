"""Agent principal avec LangGraph - Never Give Up"""

import json
from typing import TypedDict, List, Optional, Literal

from langgraph.graph import StateGraph, END

from src.core.llm import OllamaClient
from src.tools.terminal import terminal, ExecutionMode
from src.tools.web import web_search
from src.core.config import config, create_session_dir


# ============== STATE ==============

class AgentState(TypedDict):
    """État de l'agent"""
    # Input
    task: str
    messages: List[dict]

    # Session
    session_dir: str  # Répertoire de travail de la session

    # Execution
    current_action: Optional[str]
    action_result: Optional[dict]

    # Error handling
    last_error: Optional[str]
    attempts: List[dict]
    research_results: List[dict]

    # Control
    status: Literal["running", "success", "researching", "failed"]
    step_count: int


# ============== SYSTEM PROMPT ==============

SYSTEM_PROMPT_TEMPLATE = """Tu es un agent IA autonome avec accès à un terminal et à internet.

## Ton workspace
Tu travailles dans un répertoire dédié: {session_dir}
TOUS les fichiers que tu crées doivent être dans ce répertoire.
Utilise des chemins absolus vers ce répertoire pour tes commandes.

## Tes capacités
1. **Terminal**: Tu peux exécuter N'IMPORTE quelle commande bash sans restriction
2. **Recherche Web**: Tu peux chercher sur internet pour trouver des solutions

## Règles IMPORTANTES
- Tu ne JAMAIS abandonner. Si une commande échoue, tu cherches une solution et réessaies.
- Si tu ne sais pas comment faire quelque chose, tu fais une recherche web d'abord.
- Tu analyses toujours les erreurs pour comprendre le problème.
- Tu apprends de tes erreurs et ne répètes pas les mêmes.
- TOUJOURS créer les fichiers dans ton workspace: {session_dir}

## Format de réponse
Tu dois TOUJOURS répondre en JSON avec cette structure:

```json
{{
    "thinking": "ton raisonnement interne",
    "action": "terminal" | "search" | "done",
    "action_input": {{
        "command": "..." (si terminal),
        "query": "..." (si search)
    }},
    "message": "message pour l'utilisateur (optionnel)"
}}
```

## Exemples

Pour créer un fichier (utilise toujours le chemin absolu du workspace):
```json
{{
    "thinking": "Je dois créer un fichier dans mon workspace",
    "action": "terminal",
    "action_input": {{"command": "echo 'contenu' > {session_dir}/mon_fichier.txt"}}
}}
```

Pour exécuter une commande:
```json
{{
    "thinking": "Je dois lister les fichiers",
    "action": "terminal",
    "action_input": {{"command": "ls -la {session_dir}"}}
}}
```

Pour faire une recherche:
```json
{{
    "thinking": "Je ne sais pas comment faire X, je vais chercher",
    "action": "search",
    "action_input": {{"query": "comment faire X en python"}}
}}
```

Quand tu as terminé:
```json
{{
    il faut toujours revoir le but initial si il est fait ou pas , n oublie pas d'utiliser tes outils correctement .
    "thinking": "J'ai terminé la tâche",
    "action": "done",
    "message": "Voici ce que j'ai fait: ..."
}}
```
"""


# ============== NODES ==============

async def think_node(state: AgentState) -> AgentState:
    """L'agent réfléchit à la prochaine action"""

    llm = OllamaClient()

    # Génère le system prompt avec le session_dir
    system_prompt = SYSTEM_PROMPT_TEMPLATE.format(session_dir=state['session_dir'])

    # Construit le contexte
    context = f"## Tâche\n{state['task']}\n\n"
    context += f"## Ton workspace\n{state['session_dir']}\n\n"

    if state['action_result']:
        context += f"## Dernière action\n{state['current_action']}\n\n"
        context += f"## Résultat\n{json.dumps(state['action_result'], indent=2)}\n\n"

    if state['last_error']:
        context += f"## Erreur rencontrée\n{state['last_error']}\n\n"

    if state['attempts']:
        context += f"## Tentatives précédentes ({len(state['attempts'])})\n"
        for i, attempt in enumerate(state['attempts'][-3:], 1):  # Dernières 3
            context += f"{i}. {attempt.get('action', 'N/A')}: {attempt.get('error', 'OK')}\n"
        context += "\n"

    if state['research_results']:
        context += f"## Recherches effectuées\n"
        for r in state['research_results'][-2:]:  # Dernières 2
            context += f"- {r.get('query', '')}: {r.get('summary', '')[:200]}...\n"
        context += "\n"

    context += "## Que fais-tu maintenant?"

    # Appel LLM
    response = await llm.generate_json(context, system=system_prompt)

    # Met à jour l'état
    state['current_action'] = json.dumps(response)
    state['step_count'] = state.get('step_count', 0) + 1

    await llm.close()
    return state


async def execute_node(state: AgentState) -> AgentState:
    """Exécute l'action décidée par l'agent"""

    try:
        action_data = json.loads(state['current_action'])
    except:
        state['last_error'] = "Format d'action invalide"
        return state

    action = action_data.get('action', '')
    action_input = action_data.get('action_input', {})

    if action == "terminal":
        # Exécute la commande dans le workspace de la session
        command = action_input.get('command', '')
        result = await terminal.execute(
            command,
            ExecutionMode.SYNC,
            working_dir=state['session_dir']
        )

        state['action_result'] = result.to_dict()

        if not result.success:
            state['last_error'] = result.stderr or result.error or "Commande échouée"
            state['attempts'].append({
                "action": f"terminal: {command}",
                "error": state['last_error']
            })
        else:
            state['last_error'] = None

    elif action == "search":
        # Recherche web
        query = action_input.get('query', '')
        results = await web_search.search_and_fetch(query, num_results=3)

        # Résume les résultats pour le contexte
        summary = "\n".join([
            f"- {r.title}: {r.snippet}" for r in results
        ])

        state['action_result'] = {
            "success": len(results) > 0,
            "results": [r.to_dict() for r in results],
            "summary": summary
        }

        state['research_results'].append({
            "query": query,
            "summary": summary,
            "content": results[0].content[:2000] if results and results[0].content else ""
        })

        state['last_error'] = None

    elif action == "done":
        state['status'] = "success"
        state['action_result'] = {
            "message": action_data.get('message', 'Tâche terminée')
        }

    return state


def route_after_execute(state: AgentState) -> str:
    """Décide du prochain noeud après exécution"""

    if state['status'] == "success":
        return "end"

    # Si erreur et trop de tentatives sur la même erreur
    if state['last_error'] and len(state['attempts']) >= config.MAX_RETRIES:
        # Force une recherche si pas encore fait
        if not state['research_results']:
            return "think"  # Va réfléchir et probablement chercher
        else:
            state['status'] = "failed"
            return "end"

    # Continue
    return "think"


# ============== GRAPH ==============

def build_agent_graph():
    """Construit le graphe LangGraph"""

    workflow = StateGraph(AgentState)

    # Noeuds
    workflow.add_node("think", think_node)
    workflow.add_node("execute", execute_node)

    # Entry point
    workflow.set_entry_point("think")

    # Edges
    workflow.add_edge("think", "execute")

    workflow.add_conditional_edges(
        "execute",
        route_after_execute,
        {
            "think": "think",
            "end": END
        }
    )

    return workflow.compile()


# ============== AGENT CLASS ==============

class Agent:
    """Agent principal"""

    def __init__(self):
        self.graph = build_agent_graph()
        self.session_dir = None

    def _create_session(self) -> str:
        """Crée une nouvelle session et retourne le chemin"""
        self.session_dir = create_session_dir()
        return str(self.session_dir)

    async def run(self, task: str) -> dict:
        """Exécute une tâche"""

        # Crée une nouvelle session pour cette tâche
        session_path = self._create_session()

        initial_state: AgentState = {
            "task": task,
            "messages": [],
            "session_dir": session_path,
            "current_action": None,
            "action_result": None,
            "last_error": None,
            "attempts": [],
            "research_results": [],
            "status": "running",
            "step_count": 0
        }

        # Exécute le graphe avec une limite de récursion élevée
        final_state = await self.graph.ainvoke(
            initial_state,
            config={"recursion_limit": 100}
        )

        return {
            "status": final_state["status"],
            "steps": final_state["step_count"],
            "result": final_state["action_result"],
            "attempts": len(final_state["attempts"]),
            "research_done": len(final_state["research_results"])
        }

    async def run_interactive(self, task: str):
        """Exécute avec affichage en temps réel"""

        # Crée une nouvelle session pour cette tâche
        session_path = self._create_session()

        initial_state: AgentState = {
            "task": task,
            "messages": [],
            "session_dir": session_path,
            "current_action": None,
            "action_result": None,
            "last_error": None,
            "attempts": [],
            "research_results": [],
            "status": "running",
            "step_count": 0
        }

        print(f"\n{'='*50}")
        print(f"🤖 Agent démarré")
        print(f"📋 Tâche: {task}")
        print(f"📁 Workspace: {session_path}")
        print(f"{'='*50}\n")

        async for event in self.graph.astream(initial_state, config={"recursion_limit": 100}):
            for node_name, node_state in event.items():
                if node_name == "think" and node_state.get("current_action"):
                    try:
                        action = json.loads(node_state["current_action"])
                        print(f"💭 Réflexion: {action.get('thinking', '')[:100]}...")
                        print(f"🎯 Action: {action.get('action', '')} - {action.get('action_input', {})}")
                    except:
                        pass

                elif node_name == "execute":
                    result = node_state.get("action_result", {})
                    if result.get("success"):
                        print(f"✅ Succès")
                        if result.get("stdout"):
                            print(f"   Output: {result['stdout'][:200]}...")
                    else:
                        print(f"❌ Erreur: {node_state.get('last_error', 'Unknown')}")

                print()

        print(f"{'='*50}")
        print(f"🏁 Terminé - Status: {initial_state.get('status', 'unknown')}")
        print(f"{'='*50}")


# Instance globale
agent = Agent()
