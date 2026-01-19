#!/usr/bin/env python3
"""
🤖 Chatbot Agent Intelligent
Interface conversationnelle pour interagir avec l'agent
"""

import asyncio
import sys
from datetime import datetime
from typing import Optional, List, Dict
from dataclasses import dataclass
from enum import Enum

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.prompt import Prompt
from rich.table import Table
from rich.live import Live
from rich.spinner import Spinner
from rich import box

from src.orchestrators.smart_orchestrator import execute, ExecutionResult
from src.core.llm import OllamaClient
from src.core.config import config


class MessageType(Enum):
    """Type de message"""
    USER = "user"
    AGENT = "agent"
    SYSTEM = "system"
    TASK = "task"


@dataclass
class Message:
    """Message du chat"""
    type: MessageType
    content: str
    timestamp: datetime
    metadata: Optional[Dict] = None


class ChatSession:
    """Session de chat avec historique"""

    def __init__(self):
        self.messages: List[Message] = []
        self.console = Console()
        self.llm = OllamaClient(model=config.MODEL_GENERAL)

    def add_message(self, msg_type: MessageType, content: str, metadata: Optional[Dict] = None):
        """Ajoute un message à l'historique"""
        msg = Message(
            type=msg_type,
            content=content,
            timestamp=datetime.now(),
            metadata=metadata or {}
        )
        self.messages.append(msg)

    def get_conversation_context(self, max_messages: int = 10) -> str:
        """Génère le contexte de conversation pour le LLM"""
        recent = self.messages[-max_messages:]
        context = []

        for msg in recent:
            if msg.type == MessageType.USER:
                context.append(f"Utilisateur: {msg.content}")
            elif msg.type == MessageType.AGENT:
                context.append(f"Agent: {msg.content}")

        return "\n".join(context)

    def save_history(self, filepath: str):
        """Sauvegarde l'historique"""
        import json
        data = {
            "messages": [
                {
                    "type": m.type.value,
                    "content": m.content,
                    "timestamp": m.timestamp.isoformat(),
                    "metadata": m.metadata
                }
                for m in self.messages
            ]
        }
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)


class AgentChatbot:
    """Chatbot intelligent avec capacité d'exécution de tâches"""

    def __init__(self):
        self.console = Console()
        self.session = ChatSession()
        self.is_running = False

        # Mots-clés pour détecter une demande de tâche
        self.task_keywords = [
            "créer", "faire", "développer", "générer", "écrire",
            "construire", "implémenter", "coder", "programmer",
            "rédiger", "analyser", "rechercher", "comparer",
            "installer", "configurer", "déployer"
        ]

    def display_welcome(self):
        """Affiche le message de bienvenue"""
        welcome = """
# 🤖 Agent IA Intelligent - Mode Chat

Bonjour! Je suis votre assistant IA intelligent. Je peux:
- 💬 **Discuter** avec vous de n'importe quel sujet
- 🛠️ **Exécuter des tâches** (développement, recherche, documents, etc.)
- 📊 **Analyser** et **résoudre** des problèmes complexes
- 🔄 **M'améliorer** automatiquement jusqu'à atteindre la qualité demandée

## Commandes spéciales:
- `/task <description>` - Exécuter une tâche complexe
- `/help` - Afficher l'aide
- `/history` - Voir l'historique de conversation
- `/clear` - Effacer l'écran
- `/quit` ou `/exit` - Quitter

Posez-moi n'importe quelle question ou demandez-moi d'exécuter une tâche!
        """

        self.console.print(Panel(
            Markdown(welcome),
            border_style="bright_blue",
            box=box.DOUBLE
        ))

    async def chat_response(self, user_input: str) -> str:
        """Génère une réponse conversationnelle"""

        context = self.session.get_conversation_context()

        system_prompt = """Tu es un assistant IA intelligent, amical et serviable.
Tu peux discuter de n'importe quel sujet et aider l'utilisateur.

Si l'utilisateur te demande de faire une TÂCHE COMPLEXE (créer, développer, analyser, etc.),
réponds brièvement et suggère d'utiliser la commande /task pour une exécution complète.

Sinon, réponds naturellement à la conversation."""

        prompt = f"""Conversation précédente:
{context}

Utilisateur: {user_input}

Réponds de manière naturelle et utile:"""

        response = await self.session.llm.generate(
            prompt,
            system=system_prompt,
            temperature=0.7
        )

        return response

    def is_task_request(self, text: str) -> bool:
        """Détecte si le message est une demande de tâche"""
        text_lower = text.lower()

        # Mots-clés de tâche
        has_keyword = any(kw in text_lower for kw in self.task_keywords)

        # Indicateurs de complexité
        is_complex = (
            len(text.split()) > 8 or  # Plus de 8 mots
            "script" in text_lower or
            "app" in text_lower or
            "api" in text_lower or
            "site" in text_lower or
            "fichier" in text_lower or
            "rapport" in text_lower
        )

        return has_keyword and is_complex

    async def execute_task(self, task_description: str):
        """Exécute une tâche via le SmartOrchestrator"""

        self.console.print("\n" + "─" * 70)
        self.console.print("🚀 [bold cyan]Exécution de la tâche...[/bold cyan]")
        self.console.print("─" * 70)

        try:
            # Exécute avec le SmartOrchestrator
            result = await execute(
                task=task_description,
                min_quality_score=6.0,
                max_iterations=3,
                auto_improve=True
            )

            # Affiche le résumé
            self.display_task_result(result)

            # Sauvegarde dans l'historique
            self.session.add_message(
                MessageType.TASK,
                task_description,
                metadata={
                    "status": result.status.value,
                    "quality_score": result.quality_score,
                    "files_created": result.files_created,
                    "workspace": result.workspace
                }
            )

            # Génère une réponse conversationnelle
            summary = f"Tâche terminée avec succès! Score: {result.quality_score}/10. "
            if result.files_created:
                summary += f"J'ai créé {len(result.files_created)} fichier(s). "
            summary += f"Workspace: {result.workspace}"

            return summary

        except Exception as e:
            error_msg = f"Erreur lors de l'exécution: {e}"
            self.console.print(f"[bold red]❌ {error_msg}[/bold red]")
            return error_msg

    def display_task_result(self, result: ExecutionResult):
        """Affiche le résultat d'une tâche"""

        # Tableau de résumé
        table = Table(title="📊 Résultat de la tâche", box=box.ROUNDED)
        table.add_column("Métrique", style="cyan", width=20)
        table.add_column("Valeur", style="green")

        # Status avec emoji
        status_emoji = {
            "success": "✅",
            "partial": "⚠️",
            "failed": "❌"
        }
        emoji = status_emoji.get(result.status.value, "❓")

        table.add_row("Status", f"{emoji} {result.status.value}")
        table.add_row("Qualité", f"{result.quality_score}/10")
        table.add_row("Itérations", str(result.iterations))
        table.add_row("Sous-problèmes", f"{result.subproblems_completed}/{result.subproblems_total}")
        table.add_row("Durée", f"{result.total_duration_seconds:.1f}s")

        self.console.print(table)

        # Fichiers créés
        if result.files_created:
            self.console.print("\n[bold green]📁 Fichiers créés:[/bold green]")
            for f in result.files_created[:10]:
                self.console.print(f"  • {f}")

        # Critique
        if result.critique:
            verdict = result.critique.get("verdict", "")
            if verdict:
                self.console.print(f"\n[bold yellow]💬 Verdict:[/bold yellow] {verdict}")

        # Workspace
        self.console.print(f"\n[bold blue]📂 Workspace:[/bold blue] {result.workspace}")
        self.console.print("─" * 70 + "\n")

    def display_help(self):
        """Affiche l'aide"""
        help_text = """
# 📚 Aide - Chatbot Agent IA

## Utilisation Normale
Discutez naturellement avec moi! Par exemple:
- "Explique-moi ce qu'est le machine learning"
- "Quelle est la différence entre Python et JavaScript?"
- "Donne-moi des conseils pour apprendre la programmation"

## Exécution de Tâches
Pour les tâches complexes, utilisez `/task`:

```
/task Créer une API REST en FastAPI
/task Rédiger un rapport LaTeX sur l'IA
/task Analyser les tendances tech 2025
```

Je détecte aussi automatiquement les demandes de tâches complexes!

## Commandes Spéciales
- `/help` - Afficher cette aide
- `/history` - Voir l'historique de conversation
- `/stats` - Statistiques de session
- `/clear` - Effacer l'écran
- `/save <fichier>` - Sauvegarder l'historique
- `/quit` ou `/exit` - Quitter

## Types de Tâches
✅ Développement (apps, scripts, APIs)
✅ Documents (LaTeX, Markdown, rapports)
✅ Recherche et analyse
✅ Données et visualisation
✅ DevOps et automatisation
        """
        self.console.print(Panel(Markdown(help_text), border_style="yellow"))

    def display_history(self):
        """Affiche l'historique"""
        if not self.session.messages:
            self.console.print("[yellow]Aucun message dans l'historique[/yellow]")
            return

        self.console.print("\n[bold cyan]📜 Historique de conversation[/bold cyan]\n")

        for msg in self.session.messages[-20:]:  # Les 20 derniers
            time_str = msg.timestamp.strftime("%H:%M:%S")

            if msg.type == MessageType.USER:
                self.console.print(f"[dim]{time_str}[/dim] [bold green]Vous:[/bold green] {msg.content}")
            elif msg.type == MessageType.AGENT:
                self.console.print(f"[dim]{time_str}[/dim] [bold blue]Agent:[/bold blue] {msg.content}")
            elif msg.type == MessageType.TASK:
                metadata = msg.metadata or {}
                status = metadata.get('status', 'unknown')
                score = metadata.get('quality_score', 0)
                self.console.print(
                    f"[dim]{time_str}[/dim] [bold magenta]Tâche:[/bold magenta] {msg.content} "
                    f"[dim]({status}, {score}/10)[/dim]"
                )

        self.console.print()

    def display_stats(self):
        """Affiche les statistiques"""
        user_msgs = sum(1 for m in self.session.messages if m.type == MessageType.USER)
        agent_msgs = sum(1 for m in self.session.messages if m.type == MessageType.AGENT)
        tasks = sum(1 for m in self.session.messages if m.type == MessageType.TASK)

        table = Table(title="📊 Statistiques de session", box=box.ROUNDED)
        table.add_column("Métrique", style="cyan")
        table.add_column("Valeur", style="green")

        table.add_row("Messages utilisateur", str(user_msgs))
        table.add_row("Réponses agent", str(agent_msgs))
        table.add_row("Tâches exécutées", str(tasks))
        table.add_row("Total messages", str(len(self.session.messages)))

        self.console.print(table)

    async def process_input(self, user_input: str) -> bool:
        """Traite l'entrée utilisateur. Retourne False pour quitter."""

        user_input = user_input.strip()

        if not user_input:
            return True

        # Commandes spéciales
        if user_input.startswith('/'):
            cmd_parts = user_input.split(maxsplit=1)
            cmd = cmd_parts[0].lower()
            args = cmd_parts[1] if len(cmd_parts) > 1 else ""

            if cmd in ['/quit', '/exit', '/q']:
                self.console.print("[yellow]👋 Au revoir![/yellow]")
                return False

            elif cmd == '/help':
                self.display_help()

            elif cmd == '/history':
                self.display_history()

            elif cmd == '/stats':
                self.display_stats()

            elif cmd == '/clear':
                self.console.clear()
                self.display_welcome()

            elif cmd == '/task':
                if not args:
                    self.console.print("[red]Usage: /task <description de la tâche>[/red]")
                else:
                    await self.execute_task(args)

            elif cmd == '/save':
                filename = args or f"chat_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                self.session.save_history(filename)
                self.console.print(f"[green]✅ Historique sauvegardé: {filename}[/green]")

            else:
                self.console.print(f"[red]Commande inconnue: {cmd}[/red]")

            return True

        # Sauvegarde le message utilisateur
        self.session.add_message(MessageType.USER, user_input)

        # Détecte si c'est une demande de tâche complexe
        if self.is_task_request(user_input):
            self.console.print("\n[yellow]💡 Cela semble être une tâche complexe. Je vais l'exécuter![/yellow]\n")
            response = await self.execute_task(user_input)
        else:
            # Réponse conversationnelle normale
            with self.console.status("[cyan]Agent réfléchit...[/cyan]", spinner="dots"):
                response = await self.chat_response(user_input)

        # Sauvegarde et affiche la réponse
        self.session.add_message(MessageType.AGENT, response)
        self.console.print(f"\n[bold blue]🤖 Agent:[/bold blue] {response}\n")

        return True

    async def run(self):
        """Boucle principale du chatbot"""
        self.is_running = True

        # Message de bienvenue
        self.display_welcome()

        try:
            while self.is_running:
                # Prompt utilisateur
                user_input = Prompt.ask(
                    "\n[bold green]Vous[/bold green]",
                    default=""
                )

                # Traite l'entrée
                should_continue = await self.process_input(user_input)

                if not should_continue:
                    break

        except KeyboardInterrupt:
            self.console.print("\n\n[yellow]⚠️  Interruption par l'utilisateur[/yellow]")
        except Exception as e:
            self.console.print(f"\n[bold red]❌ Erreur: {e}[/bold red]")
            import traceback
            traceback.print_exc()
        finally:
            # Nettoyage
            await self.session.llm.close()
            self.console.print("\n[dim]Session terminée.[/dim]\n")


async def main():
    """Point d'entrée"""
    chatbot = AgentChatbot()
    await chatbot.run()


if __name__ == "__main__":
    asyncio.run(main())
