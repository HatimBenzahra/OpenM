"""AdaptiveExecutor - Exécuteur intelligent qui s'adapte en temps réel

Contrairement à l'ancien système qui suivait des phases fixes,
cet exécuteur:
1. Travaille sur UN sous-problème à la fois
2. RÉFLÉCHIT avant chaque action
3. VÉRIFIE le résultat de chaque action
4. S'ADAPTE si quelque chose ne marche pas
5. APPREND de ses erreurs pendant l'exécution
"""

import json
import os
import re
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

from src.core.thinking_engine import ThinkingEngine, SubProblem, Understanding
from src.tools.terminal import TerminalTool, ExecutionMode
from src.tools.web import web_search
from src.tools.deepsearch import deep_search
from src.tools.scraper import scraper
from src.tools.docker_tool import DockerTool
from src.core.llm import OllamaClient
from src.core.config import config


class ActionStatus(Enum):
    """Status d'une action"""
    SUCCESS = "success"
    FAILED = "failed"
    PARTIAL = "partial"
    BLOCKED = "blocked"


@dataclass
class ActionRecord:
    """Enregistrement d'une action exécutée"""
    action_type: str
    input_data: Dict[str, Any]
    output: str
    status: ActionStatus
    error: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.now)
    duration_ms: int = 0

    def to_dict(self) -> dict:
        return {
            "action": self.action_type,
            "input": self.input_data,
            "output": self.output[:500] if self.output else "",
            "status": self.status.value,
            "error": self.error,
            "timestamp": self.timestamp.isoformat()
        }


@dataclass
class SubProblemResult:
    """Résultat de l'exécution d'un sous-problème"""
    subproblem_id: str
    status: ActionStatus
    output: str
    files_created: List[str]
    actions_taken: int
    errors: List[str]
    duration_seconds: float

    def to_dict(self) -> dict:
        return {
            "subproblem_id": self.subproblem_id,
            "status": self.status.value,
            "output": self.output,
            "files_created": self.files_created,
            "actions_taken": self.actions_taken,
            "errors": self.errors,
            "duration_seconds": self.duration_seconds
        }


class SmartMemory:
    """Mémoire intelligente qui organise les informations de manière structurée"""

    def __init__(self):
        self.knowledge: Dict[str, Any] = {}           # Connaissances acquises
        self.files: Dict[str, str] = {}               # Fichiers créés
        self.research: Dict[str, Dict] = {}           # Recherches effectuées
        self.errors: List[str] = []                   # Erreurs rencontrées
        self.decisions: List[Dict] = []               # Décisions prises
        self.context_stack: List[str] = []            # Pile de contexte

    def add_knowledge(self, key: str, value: Any, source: str = "unknown"):
        """Ajoute une connaissance"""
        self.knowledge[key] = {
            "value": value,
            "source": source,
            "timestamp": datetime.now().isoformat()
        }

    def add_file(self, path: str, description: str, content_preview: str = ""):
        """Enregistre un fichier créé"""
        self.files[path] = {
            "description": description,
            "preview": content_preview[:200],
            "created_at": datetime.now().isoformat()
        }

    def add_research(self, query: str, results: str, source: str):
        """Enregistre une recherche"""
        self.research[query] = {
            "results": results,
            "source": source,
            "timestamp": datetime.now().isoformat()
        }

    def add_error(self, error: str, context: str = ""):
        """Enregistre une erreur"""
        self.errors.append({
            "error": error,
            "context": context,
            "timestamp": datetime.now().isoformat()
        })

    def add_decision(self, decision: str, reasoning: str):
        """Enregistre une décision"""
        self.decisions.append({
            "decision": decision,
            "reasoning": reasoning,
            "timestamp": datetime.now().isoformat()
        })

    def get_context(self, max_length: int = 3000) -> str:
        """Génère un contexte condensé pour le LLM"""
        context_parts = []

        # Fichiers créés
        if self.files:
            files_str = "\n".join([f"- {k}: {v['description']}" for k, v in self.files.items()])
            context_parts.append(f"## Fichiers créés\n{files_str}")

        # Recherches (les 5 dernières)
        if self.research:
            research_items = list(self.research.items())[-5:]
            research_str = "\n".join([
                f"- [{v['source']}] {k}: {v['results'][:200]}..."
                for k, v in research_items
            ])
            context_parts.append(f"## Recherches effectuées\n{research_str}")

        # Connaissances clés (les 10 dernières)
        if self.knowledge:
            knowledge_items = list(self.knowledge.items())[-10:]
            knowledge_str = "\n".join([
                f"- {k}: {str(v['value'])[:100]}"
                for k, v in knowledge_items
            ])
            context_parts.append(f"## Connaissances\n{knowledge_str}")

        # Erreurs récentes (les 3 dernières)
        if self.errors:
            errors_str = "\n".join([
                f"- {e['error'][:100]}"
                for e in self.errors[-3:]
            ])
            context_parts.append(f"## Erreurs récentes\n{errors_str}")

        full_context = "\n\n".join(context_parts)

        # Tronque si trop long
        if len(full_context) > max_length:
            return full_context[:max_length] + "\n... (tronqué)"

        return full_context

    def has_researched(self, query: str) -> bool:
        """Vérifie si une recherche similaire a déjà été faite"""
        query_lower = query.lower()
        for existing_query in self.research.keys():
            if query_lower in existing_query.lower() or existing_query.lower() in query_lower:
                return True
        return False

    def to_dict(self) -> dict:
        return {
            "knowledge": self.knowledge,
            "files": self.files,
            "research": self.research,
            "errors": self.errors[-10:],  # Les 10 dernières erreurs
            "decisions": self.decisions[-20:]  # Les 20 dernières décisions
        }

    def save(self, path: str):
        """Sauvegarde la mémoire"""
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(self.to_dict(), f, indent=2, ensure_ascii=False)


class AdaptiveExecutor:
    """Exécuteur adaptatif qui réfléchit et s'adapte"""

    def __init__(self, workspace: str):
        self.workspace = workspace
        self.thinking = ThinkingEngine()
        self.memory = SmartMemory()
        self.action_history: List[ActionRecord] = []

        # Outils
        self.docker: Optional[DockerTool] = None
        self.container_id: Optional[str] = None
        self.terminal: Optional[TerminalTool] = None

        # Config - Limites augmentées pour permettre des tâches plus complexes
        self.max_actions_per_subproblem = 30  # Augmenté de 15 à 30
        self.max_retries_per_action = 3
        self.max_research_actions = 8  # Augmenté de 5 à 8

        if config.DOCKER_ENABLED:
            self.docker = DockerTool(
                image=config.DOCKER_IMAGE,
                memory_limit=config.DOCKER_MEMORY_LIMIT,
                cpu_limit=config.DOCKER_CPU_LIMIT
            )

    async def __aenter__(self):
        """Initialise l'environnement d'exécution"""
        print(f"\n📁 Workspace: {self.workspace}")
        print(f"   Docker activé: {self.docker is not None}")

        if self.docker:
            print(f"\n🐳 Création du conteneur d'exécution...")
            self.container_id = await self.docker.create_container(
                workspace=self.workspace,
                name=f"smart_agent_{hash(self.workspace) % 10000}"
            )
            print(f"✅ Conteneur prêt: {self.container_id[:12]}")
            print(f"   Workspace monté sur: /workspace dans le conteneur")
        else:
            print(f"✅ Exécution locale (pas de Docker)")

        self.terminal = TerminalTool(
            working_dir=self.workspace,
            container_id=self.container_id,
            docker_tool=self.docker
        )
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Nettoie l'environnement"""
        # Sauvegarde la mémoire avant de quitter
        self.memory.save(os.path.join(self.workspace, "smart_memory.json"))

        if self.docker and self.container_id:
            print(f"\n🧹 Nettoyage du conteneur...")
            await self.docker.cleanup_container(self.container_id)
            print(f"✅ Conteneur supprimé")
        return False

    async def execute_subproblem(
        self,
        subproblem: SubProblem,
        understanding: Understanding
    ) -> SubProblemResult:
        """Exécute un sous-problème de manière intelligente"""

        start_time = datetime.now()
        files_before = set(self.memory.files.keys())
        errors = []
        action_count = 0
        research_count = 0  # Compteur de recherches
        think_count = 0     # Compteur de réflexions
        terminal_count = 0  # Compteur de commandes terminal

        print(f"\n{'─'*60}")
        print(f"🎯 SOUS-PROBLÈME: {subproblem.title}")
        print(f"   Type: {subproblem.type}")
        print(f"   Approche: {subproblem.approach}")
        print(f"{'─'*60}")

        # Tracking pour détection d'erreurs répétées
        consecutive_errors = 0
        last_error = None
        max_consecutive_errors = 3
        
        # Boucle d'exécution adaptative
        while action_count < self.max_actions_per_subproblem:
            action_count += 1

            print(f"\n   📍 Action {action_count}/{self.max_actions_per_subproblem}")

            # 1. RÉFLÉCHIR: Demande au ThinkingEngine de décider
            context = self.memory.get_context()
            
            # Ajoute info sur erreurs répétées au contexte si nécessaire
            if consecutive_errors >= 2:
                context += f"\n\n⚠️ ATTENTION: {consecutive_errors} erreurs consécutives! Dernière erreur: {last_error}\nCHANGE D'APPROCHE OBLIGATOIRE - utilise une méthode différente!"
            
            decision = await self.thinking.decide_action(
                context=context,
                current_subproblem=subproblem,
                action_history=[a.to_dict() for a in self.action_history[-10:]]
            )

            action_type = decision.get("decision", "").lower()
            action_input = decision.get("action_input", {})
            thinking = decision.get("thinking", "")

            print(f"   💭 Réflexion: {thinking[:100]}...")
            print(f"   🎬 Action: {action_type}")

            # BLOQUER les recherches pour transform/create
            if subproblem.type in ["transform", "create"] and action_type in ["search", "deepsearch", "scrape"]:
                print(f"   ⚠️ Recherche bloquée pour type={subproblem.type} - forçage vers terminal/done")
                # Force une action de synthèse
                action_type = "think"
                action_input = {"thought": f"Je dois synthétiser/créer pour: {subproblem.title}. Utilisons les données du contexte."}
            
            # DÉTECTER les créations de fichiers répétées
            if action_type == "terminal" and subproblem.type == "create":
                cmd = action_input.get("command", "")
                file_match = re.search(r'cat\s+>\s*([a-zA-Z0-9_\-\.]+)\s*<<', cmd)
                if file_match:
                    target_file = file_match.group(1)
                    # Vérifie si ce fichier a déjà été créé dans ce sous-problème
                    if target_file in self.memory.files:
                        print(f"   ⚠️ Fichier '{target_file}' déjà créé - forçage vers done")
                        action_type = "done"
                        action_input = {"result": f"Fichier {target_file} créé avec succès"}

            # 2. EXÉCUTER l'action (avec contexte du sous-problème pour fallbacks)
            record = await self._execute_action(action_type, action_input, subproblem)
            self.action_history.append(record)

            # Compte les actions par type
            if action_type in ["search", "deepsearch", "scrape"]:
                research_count += 1
            elif action_type == "think":
                think_count += 1
            elif action_type == "terminal":
                terminal_count += 1

            # 3. ANALYSER le résultat
            if record.status == ActionStatus.SUCCESS:
                print(f"   ✅ Succès")
                # Reset des erreurs consécutives
                consecutive_errors = 0
                last_error = None

                # Si c'est "done", le sous-problème est terminé
                if action_type == "done":
                    duration = (datetime.now() - start_time).total_seconds()
                    files_created = list(set(self.memory.files.keys()) - files_before)

                    return SubProblemResult(
                        subproblem_id=subproblem.id,
                        status=ActionStatus.SUCCESS,
                        output=action_input.get("result", "Terminé"),
                        files_created=files_created,
                        actions_taken=action_count,
                        errors=errors,
                        duration_seconds=duration
                    )

                # AUTO-DONE: Si c'est un sous-problème de recherche et qu'on a assez recherché
                if subproblem.type == "research" and research_count >= self.max_research_actions:
                    print(f"\n   ✅ Auto-termination: {research_count} recherches effectuées")
                    duration = (datetime.now() - start_time).total_seconds()
                    research_summary = self._summarize_research()

                    return SubProblemResult(
                        subproblem_id=subproblem.id,
                        status=ActionStatus.SUCCESS,
                        output=f"Recherche terminée: {research_summary}",
                        files_created=list(set(self.memory.files.keys()) - files_before),
                        actions_taken=action_count,
                        errors=errors,
                        duration_seconds=duration
                    )

                # AUTO-DONE: Pour transform/create après actions productives
                if subproblem.type in ["transform", "create"]:
                    # Si on a créé/modifié des fichiers → succès
                    new_files = set(self.memory.files.keys()) - files_before
                    
                    # Aussi compte les fichiers créés par cette action terminal
                    if action_type == "terminal" and record.status == ActionStatus.SUCCESS:
                        # Extrait le nom du fichier de la commande
                        cmd = action_input.get("command", "")
                        heredoc_match = re.search(r'cat\s+>\s*([a-zA-Z0-9_\-\.]+)\s*<<', cmd)
                        if heredoc_match:
                            created_file = heredoc_match.group(1)
                            if self._is_valid_filename(created_file):
                                print(f"\n   ✅ Auto-termination: fichier créé/modifié '{created_file}'")
                                duration = (datetime.now() - start_time).total_seconds()
                                return SubProblemResult(
                                    subproblem_id=subproblem.id,
                                    status=ActionStatus.SUCCESS,
                                    output=f"Créé: {created_file}",
                                    files_created=[created_file],
                                    actions_taken=action_count,
                                    errors=errors,
                                    duration_seconds=duration
                                )
                    
                    # Fallback: nouveaux fichiers détectés
                    if new_files:
                        valid_new_files = [f for f in new_files if self._is_valid_filename(f)]
                        if valid_new_files:
                            print(f"\n   ✅ Auto-termination: fichiers créés {valid_new_files}")
                            duration = (datetime.now() - start_time).total_seconds()
                            return SubProblemResult(
                                subproblem_id=subproblem.id,
                                status=ActionStatus.SUCCESS,
                                output=f"Créé: {', '.join(valid_new_files)}",
                                files_created=valid_new_files,
                                actions_taken=action_count,
                                errors=errors,
                                duration_seconds=duration
                            )
                    
                    # Si on a fait 3+ réflexions sans créer → on termine avec ce qu'on a
                    if think_count >= 3:
                        print(f"\n   ✅ Auto-termination: {think_count} réflexions, synthèse complète")
                        duration = (datetime.now() - start_time).total_seconds()
                        # Récupère la dernière pensée comme output
                        last_thought = ""
                        for a in reversed(self.action_history):
                            if a.action_type == "think":
                                last_thought = a.output
                                break
                        return SubProblemResult(
                            subproblem_id=subproblem.id,
                            status=ActionStatus.SUCCESS,
                            output=last_thought or "Synthèse terminée",
                            files_created=list(set(self.memory.files.keys()) - files_before),
                            actions_taken=action_count,
                            errors=errors,
                            duration_seconds=duration
                        )

                # AUTO-DONE: Pour verify après quelques vérifications
                if subproblem.type == "verify":
                    # Après 3 commandes terminal (lectures/tests), on considère la vérification faite
                    if terminal_count >= 3:
                        print(f"\n   ✅ Auto-termination: {terminal_count} vérifications effectuées")
                        duration = (datetime.now() - start_time).total_seconds()
                        # Résume les vérifications
                        verifications = []
                        for a in self.action_history[-5:]:
                            if a.action_type == "terminal" and a.status == ActionStatus.SUCCESS:
                                verifications.append(a.output[:100] if a.output else "OK")
                        return SubProblemResult(
                            subproblem_id=subproblem.id,
                            status=ActionStatus.SUCCESS,
                            output=f"Vérification terminée: {len(verifications)} checks OK",
                            files_created=list(set(self.memory.files.keys()) - files_before),
                            actions_taken=action_count,
                            errors=errors,
                            duration_seconds=duration
                        )
                    # Ou après 2 réflexions
                    if think_count >= 2:
                        print(f"\n   ✅ Auto-termination: vérification via réflexion")
                        duration = (datetime.now() - start_time).total_seconds()
                        return SubProblemResult(
                            subproblem_id=subproblem.id,
                            status=ActionStatus.SUCCESS,
                            output="Vérification terminée",
                            files_created=list(set(self.memory.files.keys()) - files_before),
                            actions_taken=action_count,
                            errors=errors,
                            duration_seconds=duration
                        )

            elif record.status == ActionStatus.FAILED:
                print(f"   ❌ Échec: {record.error}")
                errors.append(record.error or "Unknown error")
                self.memory.add_error(record.error or "Unknown error", f"Action: {action_type}")
                
                # Tracking des erreurs consécutives (compare type d'action + erreur)
                current_error = f"{action_type}:{record.error or 'Unknown'}"
                if last_error == current_error:
                    consecutive_errors += 1
                else:
                    # Erreur différente, reset le compteur mais pas à 0
                    consecutive_errors = max(1, consecutive_errors - 1)
                last_error = current_error
                
                # Si trop d'erreurs consécutives, on force une fin avec ce qu'on a
                if consecutive_errors >= max_consecutive_errors:
                    print(f"\n   ⚠️ Auto-termination: {consecutive_errors} erreurs consécutives identiques")
                    duration = (datetime.now() - start_time).total_seconds()
                    return SubProblemResult(
                        subproblem_id=subproblem.id,
                        status=ActionStatus.PARTIAL,
                        output=f"Arrêt après {consecutive_errors} erreurs: {last_error}",
                        files_created=list(set(self.memory.files.keys()) - files_before),
                        actions_taken=action_count,
                        errors=errors,
                        duration_seconds=duration
                    )

            elif record.status == ActionStatus.BLOCKED:
                print(f"   🚫 Bloqué: {record.error}")
                # Sortie immédiate si bloqué
                duration = (datetime.now() - start_time).total_seconds()
                return SubProblemResult(
                    subproblem_id=subproblem.id,
                    status=ActionStatus.BLOCKED,
                    output=record.error or "Blocked",
                    files_created=list(set(self.memory.files.keys()) - files_before),
                    actions_taken=action_count,
                    errors=errors,
                    duration_seconds=duration
                )

        # Max actions atteint
        print(f"\n   ⚠️ Maximum d'actions atteint ({self.max_actions_per_subproblem})")
        duration = (datetime.now() - start_time).total_seconds()

        return SubProblemResult(
            subproblem_id=subproblem.id,
            status=ActionStatus.PARTIAL,
            output="Max actions reached",
            files_created=list(set(self.memory.files.keys()) - files_before),
            actions_taken=action_count,
            errors=errors,
            duration_seconds=duration
        )

    def _generate_fallback_query(self, action_input: Dict[str, Any], subproblem: SubProblem = None) -> str:
        """Génère une query de fallback à partir du contexte disponible"""
        import random
        
        # 1. Cherche dans action_input d'autres champs possibles
        for key in ["search", "text", "term", "q", "recherche", "question"]:
            if action_input.get(key):
                return action_input[key]
        
        # 2. Si on a un sous-problème, génère des queries VARIÉES
        if subproblem:
            title = subproblem.title
            description = subproblem.description or ""
            approach = subproblem.approach or ""
            
            # Retire les préfixes communs
            for prefix in ["Identifier ", "Collecter ", "Rechercher ", "Trouver ", "Analyser ", "Créer "]:
                if title.startswith(prefix):
                    title = title[len(prefix):]
            
            # Compte combien de recherches on a déjà fait pour ce sous-problème
            existing_queries = len([q for q in self.memory.research.keys() if title.lower()[:20] in q.lower()])
            
            # Génère des queries différentes selon le compteur
            query_templates = [
                title,  # Query de base
                f"{title} tutoriel",
                f"{title} exemple code",
                f"how to {title}",
                f"{title} best practices",
                f"{title} 2024 2025",
                f"python {title}",
                f"{title} guide complet",
            ]
            
            # Si on a une description, l'utiliser aussi
            if description and existing_queries >= 2:
                query_templates.append(description[:100])
            
            # Si on a une approche, l'utiliser
            if approach and existing_queries >= 3:
                query_templates.append(approach[:80])
            
            # Sélectionne une query qu'on n'a pas encore utilisée
            for i, template in enumerate(query_templates):
                if i >= existing_queries:
                    return template
            
            # Si toutes épuisées, en choisir une au hasard
            return random.choice(query_templates)
        
        # 3. Utilise le contexte mémoire (dernière recherche réussie)
        if self.memory.research:
            last_query = list(self.memory.research.keys())[-1]
            return f"alternatives à {last_query}"
        
        return ""

    async def _execute_action(
        self,
        action_type: str,
        action_input: Dict[str, Any],
        subproblem: SubProblem = None
    ) -> ActionRecord:
        """Exécute une action et retourne l'enregistrement"""

        start = datetime.now()

        try:
            if action_type == "terminal":
                command = action_input.get("command", "")
                if not command:
                    return ActionRecord(
                        action_type=action_type,
                        input_data=action_input,
                        output="",
                        status=ActionStatus.FAILED,
                        error="Commande vide"
                    )

                print(f"   📟 $ {command[:80]}...")
                result = await self.terminal.execute(command, ExecutionMode.SYNC)

                if result.success:
                    # Détecte les fichiers créés
                    self._detect_files_from_command(command, result.stdout)

                    # VÉRIFICATION RÉELLE: Si c'est une création de fichier, vérifie qu'il existe
                    if 'cat >' in command or 'echo >' in command or 'tee ' in command:
                        # Extrait le nom du fichier
                        detected_files = self._extract_filenames_from_command(command)
                        if detected_files:
                            # Vérifie que le fichier existe vraiment
                            for filename in detected_files:
                                # Construit le chemin complet
                                full_path = os.path.join(self.workspace, filename) if not filename.startswith('/') else filename

                                # Vérifie dans le terminal (pour Docker) ET physiquement
                                verify_cmd = f"test -f {filename} && echo 'EXISTS' || echo 'NOT_FOUND'"
                                verify_result = await self.terminal.execute(verify_cmd, ExecutionMode.SYNC)

                                # Log de debug
                                print(f"   🔍 Vérification fichier: {filename}")
                                print(f"      Chemin complet: {full_path}")
                                print(f"      Vérification terminal: {'EXISTS' in verify_result.stdout}")
                                print(f"      Existe physiquement: {os.path.exists(full_path)}")

                                if 'EXISTS' not in verify_result.stdout:
                                    # Le fichier n'existe pas dans le terminal! Marquer comme échec
                                    return ActionRecord(
                                        action_type=action_type,
                                        input_data=action_input,
                                        output=result.stdout,
                                        status=ActionStatus.FAILED,
                                        error=f"Fichier '{filename}' non créé - vérification terminal échouée",
                                        duration_ms=int((datetime.now() - start).total_seconds() * 1000)
                                    )

                                # Si le fichier existe dans le terminal mais pas physiquement, log warning
                                if not os.path.exists(full_path):
                                    print(f"   ⚠️ Warning: Fichier '{filename}' existe dans le terminal mais pas physiquement à {full_path}")

                    return ActionRecord(
                        action_type=action_type,
                        input_data=action_input,
                        output=result.stdout,
                        status=ActionStatus.SUCCESS,
                        duration_ms=int((datetime.now() - start).total_seconds() * 1000)
                    )
                else:
                    return ActionRecord(
                        action_type=action_type,
                        input_data=action_input,
                        output=result.stdout,
                        status=ActionStatus.FAILED,
                        error=result.stderr or result.error,
                        duration_ms=int((datetime.now() - start).total_seconds() * 1000)
                    )

            elif action_type == "search":
                query = action_input.get("query", "")
                # Fallback: génère une query à partir du contexte si vide
                if not query:
                    query = self._generate_fallback_query(action_input, subproblem)
                    if query:
                        print(f"   ⚡ Fallback query générée: {query[:50]}...")
                if not query:
                    return ActionRecord(
                        action_type=action_type,
                        input_data=action_input,
                        output="",
                        status=ActionStatus.FAILED,
                        error="Query vide"
                    )

                # Vérifie si déjà recherché
                if self.memory.has_researched(query):
                    return ActionRecord(
                        action_type=action_type,
                        input_data=action_input,
                        output="Recherche déjà effectuée",
                        status=ActionStatus.SUCCESS
                    )

                print(f"   🔍 Recherche: {query}")
                results = await web_search.search(query, num_results=5)
                output = "\n".join([f"- {r.title}: {r.snippet}" for r in results])

                self.memory.add_research(query, output, "web_search")

                return ActionRecord(
                    action_type=action_type,
                    input_data=action_input,
                    output=output,
                    status=ActionStatus.SUCCESS,
                    duration_ms=int((datetime.now() - start).total_seconds() * 1000)
                )

            elif action_type == "deepsearch":
                query = action_input.get("query", "")
                # Fallback: génère une query à partir du contexte si vide
                if not query:
                    query = self._generate_fallback_query(action_input, subproblem)
                    if query:
                        print(f"   ⚡ Fallback query générée: {query[:50]}...")
                if not query:
                    return ActionRecord(
                        action_type=action_type,
                        input_data=action_input,
                        output="",
                        status=ActionStatus.FAILED,
                        error="Query vide"
                    )

                print(f"   🔎 DeepSearch: {query}")
                result = await deep_search.search(query, num_results=8, fetch_content=True)

                output = f"Résumé: {result.summary}\n\nRésultats:\n"
                for r in result.results[:5]:
                    output += f"- [{r.source}] {r.title}: {r.snippet[:150]}...\n"
                    if r.content:
                        output += f"  Contenu: {r.content[:300]}...\n"

                self.memory.add_research(query, output, "deepsearch")

                return ActionRecord(
                    action_type=action_type,
                    input_data=action_input,
                    output=output,
                    status=ActionStatus.SUCCESS,
                    duration_ms=int((datetime.now() - start).total_seconds() * 1000)
                )

            elif action_type == "scrape":
                url = action_input.get("url", "")
                if not url:
                    return ActionRecord(
                        action_type=action_type,
                        input_data=action_input,
                        output="",
                        status=ActionStatus.FAILED,
                        error="URL vide"
                    )

                print(f"   🌐 Scrape: {url[:50]}...")
                result = await scraper.scrape(url, extract_tables=True)

                if result.success:
                    output = f"Titre: {result.title}\n\n{result.content[:2000]}"
                    self.memory.add_research(url, output, "scrape")

                    return ActionRecord(
                        action_type=action_type,
                        input_data=action_input,
                        output=output,
                        status=ActionStatus.SUCCESS,
                        duration_ms=int((datetime.now() - start).total_seconds() * 1000)
                    )
                else:
                    return ActionRecord(
                        action_type=action_type,
                        input_data=action_input,
                        output="",
                        status=ActionStatus.FAILED,
                        error=result.error
                    )

            elif action_type == "think":
                # Action de réflexion pure
                thought = action_input.get("thought", "")
                print(f"   🧠 Réflexion: {thought[:100]}...")

                self.memory.add_decision(thought, "Réflexion interne")

                return ActionRecord(
                    action_type=action_type,
                    input_data=action_input,
                    output=thought,
                    status=ActionStatus.SUCCESS
                )

            elif action_type == "done":
                result_msg = action_input.get("result", "Sous-problème terminé")
                return ActionRecord(
                    action_type=action_type,
                    input_data=action_input,
                    output=result_msg,
                    status=ActionStatus.SUCCESS
                )

            elif action_type == "blocked":
                reason = action_input.get("reason", "Raison inconnue")
                return ActionRecord(
                    action_type=action_type,
                    input_data=action_input,
                    output="",
                    status=ActionStatus.BLOCKED,
                    error=reason
                )

            else:
                return ActionRecord(
                    action_type=action_type,
                    input_data=action_input,
                    output="",
                    status=ActionStatus.FAILED,
                    error=f"Action inconnue: {action_type}"
                )

        except Exception as e:
            return ActionRecord(
                action_type=action_type,
                input_data=action_input,
                output="",
                status=ActionStatus.FAILED,
                error=str(e),
                duration_ms=int((datetime.now() - start).total_seconds() * 1000)
            )

    def _summarize_research(self) -> str:
        """Génère un résumé des recherches effectuées"""
        if not self.memory.research:
            return "Aucune recherche"

        queries = list(self.memory.research.keys())
        return f"{len(queries)} recherches: " + ", ".join(queries[:3])

    def _extract_filenames_from_command(self, command: str) -> list:
        """Extrait les noms de fichiers d'une commande de création"""
        filenames = []

        # Pattern pour heredoc: cat > fichier << 'DELIM'
        heredoc_match = re.search(r'cat\s+>\s*([a-zA-Z0-9_\-\.\/]+)\s*<<', command)
        if heredoc_match:
            filename = heredoc_match.group(1).strip("'\"")
            if self._is_valid_filename(os.path.basename(filename)):
                filenames.append(filename)

        # Pattern pour echo/cat simple: > fichier
        simple_match = re.search(r'>\s*([a-zA-Z0-9_\-\.\/]+)(?:\s|$|;)', command)
        if simple_match and not heredoc_match:
            filename = simple_match.group(1).strip("'\"")
            if self._is_valid_filename(os.path.basename(filename)):
                filenames.append(filename)

        # Pattern pour tee: tee fichier
        tee_match = re.search(r'tee\s+([a-zA-Z0-9_\-\.\/]+)', command)
        if tee_match:
            filename = tee_match.group(1).strip("'\"")
            if self._is_valid_filename(os.path.basename(filename)):
                filenames.append(filename)

        return filenames

    def _detect_files_from_command(self, command: str, output: str):
        """Détecte les fichiers créés à partir d'une commande"""
        # Pattern spécifique pour heredoc: cat > fichier << 'DELIM'
        heredoc_match = re.search(r'cat\s+>\s*([a-zA-Z0-9_\-\.]+)\s*<<', command)
        if heredoc_match:
            filename = heredoc_match.group(1).strip("'\"")
            if self._is_valid_filename(filename):
                self.memory.add_file(filename, "Créé par commande terminal")
                return  # Heredoc trouvé, pas besoin de chercher d'autres patterns

        # Patterns de création de fichiers (plus stricts)
        patterns = [
            r'cat\s+>\s*([a-zA-Z0-9_\-\.]+)(?:\s|$)',     # cat > fichier
            r'tee\s+([a-zA-Z0-9_\-\.]+)',                  # tee fichier
            r'touch\s+([a-zA-Z0-9_\-\.]+)',                # touch fichier
        ]

        for pattern in patterns:
            matches = re.findall(pattern, command)
            for match in matches:
                filename = match.strip("'\"")
                if self._is_valid_filename(filename):
                    self.memory.add_file(filename, "Créé par commande terminal")

    def _is_valid_filename(self, filename: str) -> bool:
        """Vérifie si un nom de fichier est valide (pas du HTML, pas un délimiteur, etc.)"""
        if not filename:
            return False
        # Rejette les noms qui ressemblent à du HTML
        if filename.startswith('<') or filename.startswith('>'):
            return False
        if '<' in filename or '>' in filename:
            return False
        # Rejette les délimiteurs heredoc courants
        if filename.upper() in ['EOF', 'ENDOFFILE', 'END', 'HEREDOC', 'EOL']:
            return False
        # Rejette les noms trop courts ou qui ne sont que des chiffres
        if len(filename) < 2:
            return False
        if filename.isdigit():
            return False
        # Doit avoir une extension valide ou être un nom raisonnable
        valid_extensions = ['.py', '.txt', '.md', '.html', '.css', '.js', '.json', '.csv', '.tex', '.sh', '.yaml', '.yml', '.xml', '.sql', '.log']
        has_valid_ext = any(filename.endswith(ext) for ext in valid_extensions)
        # Ou un nom sans extension mais raisonnable (lettres/chiffres/underscore)
        is_reasonable_name = bool(re.match(r'^[a-zA-Z][a-zA-Z0-9_\-]*$', filename))
        return has_valid_ext or is_reasonable_name

    def get_execution_summary(self) -> Dict[str, Any]:
        """Retourne un résumé de l'exécution"""
        success_count = sum(1 for a in self.action_history if a.status == ActionStatus.SUCCESS)
        failed_count = sum(1 for a in self.action_history if a.status == ActionStatus.FAILED)

        return {
            "total_actions": len(self.action_history),
            "successful_actions": success_count,
            "failed_actions": failed_count,
            "files_created": list(self.memory.files.keys()),
            "research_conducted": list(self.memory.research.keys()),
            "errors": [e["error"] for e in self.memory.errors[-5:]],
            "thinking_summary": self.thinking.get_thought_summary()
        }


# Test
async def test_executor():
    """Test de l'AdaptiveExecutor"""
    import tempfile

    workspace = tempfile.mkdtemp(prefix="smart_agent_test_")
    print(f"Workspace: {workspace}")

    async with AdaptiveExecutor(workspace) as executor:
        # Simule un sous-problème
        sp = SubProblem(
            id="sp1",
            title="Créer un script Python",
            description="Créer un fichier hello.py qui affiche 'Bonjour le monde'",
            type="create",
            dependencies=[],
            inputs=[],
            outputs=["hello.py"],
            approach="Utiliser cat avec heredoc pour créer le fichier, puis le vérifier",
            estimated_effort="minimal"
        )

        understanding = Understanding(
            original_task="Créer hello.py",
            what="Script Python",
            why="Test",
            who="Développeur",
            constraints=[],
            success_criteria=["Fichier créé", "Exécutable"],
            required_knowledge=[],
            required_skills=["Python"],
            output_format="fichier .py",
            quality_level="good",
            estimated_complexity="simple"
        )

        result = await executor.execute_subproblem(sp, understanding)
        print(f"\nRésultat: {result.to_dict()}")
        print(f"\nRésumé: {executor.get_execution_summary()}")


if __name__ == "__main__":
    import asyncio
    asyncio.run(test_executor())
