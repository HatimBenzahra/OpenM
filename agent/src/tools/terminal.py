"""Terminal sans limite - Exécution de commandes bash"""

import subprocess
import asyncio
import os
import signal
from typing import Optional, Dict, Any
from dataclasses import dataclass
from enum import Enum

import pexpect


class ExecutionMode(str, Enum):
    SYNC = "sync"              # Attend la fin
    BACKGROUND = "background"  # Lance et continue
    INTERACTIVE = "interactive"  # Avec PTY complet


@dataclass
class TerminalResult:
    success: bool
    stdout: str
    stderr: str
    return_code: int
    pid: Optional[int] = None
    error: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "success": self.success,
            "stdout": self.stdout,
            "stderr": self.stderr,
            "return_code": self.return_code,
            "pid": self.pid,
            "error": self.error
        }


class TerminalTool:
    """Exécution de commandes terminal sans aucune limite"""

    def __init__(self, working_dir: str = None, timeout: int = 600, container_id: str = None, docker_tool=None):
        self.working_dir = working_dir or os.getcwd()
        self.timeout = timeout
        self.container_id = container_id  # Si défini, exécute dans Docker
        self.docker_tool = docker_tool  # Instance DockerTool à utiliser
        self.background_processes: Dict[int, asyncio.subprocess.Process] = {}

    def execute_sync(
        self,
        command: str,
        timeout: int = None,
        working_dir: str = None
    ) -> TerminalResult:
        """Exécution synchrone standard"""

        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=timeout or self.timeout,
                cwd=working_dir or self.working_dir,
                env=os.environ.copy()
            )

            return TerminalResult(
                success=result.returncode == 0,
                stdout=result.stdout,
                stderr=result.stderr,
                return_code=result.returncode
            )

        except subprocess.TimeoutExpired:
            return TerminalResult(
                success=False,
                stdout="",
                stderr="",
                return_code=-1,
                error=f"Timeout après {timeout or self.timeout}s"
            )
        except Exception as e:
            return TerminalResult(
                success=False,
                stdout="",
                stderr="",
                return_code=-1,
                error=str(e)
            )

    def execute_interactive(
        self,
        command: str,
        timeout: int = None,
        working_dir: str = None
    ) -> TerminalResult:
        """Exécution avec PTY (pour commandes interactives)"""

        try:
            child = pexpect.spawn(
                "/bin/bash",
                ["-c", command],
                timeout=timeout or self.timeout,
                encoding="utf-8",
                cwd=working_dir or self.working_dir,
                env=os.environ.copy()
            )

            # Capture tout l'output
            child.expect(pexpect.EOF)
            output = child.before or ""
            child.close()

            return TerminalResult(
                success=child.exitstatus == 0 if child.exitstatus is not None else False,
                stdout=output,
                stderr="",
                return_code=child.exitstatus or -1
            )

        except pexpect.TIMEOUT:
            return TerminalResult(
                success=False,
                stdout="",
                stderr="",
                return_code=-1,
                error=f"Timeout après {timeout or self.timeout}s"
            )
        except Exception as e:
            return TerminalResult(
                success=False,
                stdout="",
                stderr="",
                return_code=-1,
                error=str(e)
            )

    async def execute_background(
        self,
        command: str,
        working_dir: str = None
    ) -> TerminalResult:
        """Lance en background, retourne immédiatement"""

        try:
            process = await asyncio.create_subprocess_shell(
                command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=working_dir or self.working_dir,
                env=os.environ.copy()
            )

            # Stocke le process pour suivi
            self.background_processes[process.pid] = process

            return TerminalResult(
                success=True,
                stdout=f"Process lancé en background",
                stderr="",
                return_code=0,
                pid=process.pid
            )

        except Exception as e:
            return TerminalResult(
                success=False,
                stdout="",
                stderr="",
                return_code=-1,
                error=str(e)
            )

    async def get_background_output(self, pid: int) -> TerminalResult:
        """Récupère l'output d'un process background"""

        if pid not in self.background_processes:
            return TerminalResult(
                success=False,
                stdout="",
                stderr="",
                return_code=-1,
                error=f"Process {pid} non trouvé"
            )

        process = self.background_processes[pid]

        # Check si terminé
        if process.returncode is not None:
            stdout, stderr = await process.communicate()
            del self.background_processes[pid]

            return TerminalResult(
                success=process.returncode == 0,
                stdout=stdout.decode() if stdout else "",
                stderr=stderr.decode() if stderr else "",
                return_code=process.returncode,
                pid=pid
            )

        # Toujours en cours
        return TerminalResult(
            success=True,
            stdout="Process toujours en cours...",
            stderr="",
            return_code=0,
            pid=pid
        )

    async def kill_background(self, pid: int) -> TerminalResult:
        """Tue un process background"""

        if pid not in self.background_processes:
            # Essaie quand même de tuer via OS
            try:
                os.kill(pid, signal.SIGTERM)
                return TerminalResult(
                    success=True,
                    stdout=f"Process {pid} terminé",
                    stderr="",
                    return_code=0
                )
            except ProcessLookupError:
                return TerminalResult(
                    success=False,
                    stdout="",
                    stderr="",
                    return_code=-1,
                    error=f"Process {pid} non trouvé"
                )

        process = self.background_processes[pid]
        process.terminate()

        try:
            await asyncio.wait_for(process.wait(), timeout=5)
        except asyncio.TimeoutError:
            process.kill()

        del self.background_processes[pid]

        return TerminalResult(
            success=True,
            stdout=f"Process {pid} terminé",
            stderr="",
            return_code=0
        )

    async def execute(
        self,
        command: str,
        mode: ExecutionMode = ExecutionMode.SYNC,
        timeout: int = None,
        working_dir: str = None
    ) -> TerminalResult:
        """Point d'entrée principal"""

        # Si un container_id est défini, route vers Docker
        if self.container_id and self.docker_tool:
            return await self.docker_tool.execute_in_container(
                self.container_id,
                command,
                timeout or self.timeout
            )

        # Sinon, exécution normale sur l'hôte
        if mode == ExecutionMode.SYNC:
            return self.execute_sync(command, timeout, working_dir)
        elif mode == ExecutionMode.INTERACTIVE:
            return self.execute_interactive(command, timeout, working_dir)
        elif mode == ExecutionMode.BACKGROUND:
            return await self.execute_background(command, working_dir)

        return TerminalResult(
            success=False,
            stdout="",
            stderr="",
            return_code=-1,
            error=f"Mode inconnu: {mode}"
        )


# Instance globale
terminal = TerminalTool()


# Fonction simple pour utilisation directe
async def run(
    command: str,
    mode: str = "sync",
    timeout: int = None
) -> Dict[str, Any]:
    """Exécute une commande et retourne le résultat"""

    exec_mode = ExecutionMode(mode)
    result = await terminal.execute(command, exec_mode, timeout)
    return result.to_dict()
