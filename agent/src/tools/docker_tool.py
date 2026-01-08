"""Docker Tool - Gestion des conteneurs pour isolation des commandes"""

import docker
import asyncio
import os
from typing import Optional, Dict
from dataclasses import dataclass
from docker.models.containers import Container

try:
    from .terminal import TerminalResult
except ImportError:
    # Pour les tests standalone
    from terminal import TerminalResult


@dataclass
class ContainerInfo:
    """Information sur un conteneur Docker"""
    container_id: str
    name: str
    status: str
    workspace: str


class DockerTool:
    """Gestion de conteneurs Docker pour isolation des SubAgents"""

    def __init__(
        self,
        image: str = "python:3.11-slim",
        memory_limit: str = "2g",
        cpu_limit: float = 2.0
    ):
        self.image = image
        self.memory_limit = memory_limit
        self.cpu_limit = cpu_limit
        self.client = docker.from_env()
        self.containers: Dict[str, Container] = {}

    async def create_container(self, workspace: str, name: str = None) -> str:
        """
        Crée un nouveau conteneur pour exécuter des commandes
        
        Args:
            workspace: Chemin du workspace à monter dans le conteneur
            name: Nom optionnel du conteneur
            
        Returns:
            ID du conteneur créé
        """
        # Vérifie que le workspace existe
        if not os.path.exists(workspace):
            os.makedirs(workspace, exist_ok=True)

        # Pull l'image si nécessaire (en async)
        await asyncio.to_thread(self._ensure_image)

        # Crée le conteneur
        container = await asyncio.to_thread(
            self.client.containers.run,
            self.image,
            command="sleep infinity",  # Garde le conteneur vivant
            detach=True,
            name=name,
            volumes={
                workspace: {
                    'bind': '/workspace',
                    'mode': 'rw'
                }
            },
            working_dir='/workspace',
            mem_limit=self.memory_limit,
            nano_cpus=int(self.cpu_limit * 1e9),  # Convert to nanocpus
            remove=False,  # On le supprime manuellement
            stdin_open=True,
            tty=True
        )

        container_id = container.id
        self.containers[container_id] = container

        # Installe les outils de base
        await self._setup_container(container_id)

        return container_id

    def _ensure_image(self):
        """S'assure que l'image Docker est disponible"""
        try:
            self.client.images.get(self.image)
        except docker.errors.ImageNotFound:
            print(f"📦 Pulling image {self.image}...")
            self.client.images.pull(self.image)

    async def _setup_container(self, container_id: str):
        """Configure le conteneur avec les outils de base"""
        container = self.containers[container_id]
        print(f"    📦 Setup container: Installation des outils de base...")

        # Combinaison des commandes pour réduire l'overhead et ajout d'options pour robustesse
        setup_cmd = (
            "apt-get update -qq && "
            "apt-get install -y -qq --no-install-recommends curl wget git build-essential && "
            "pip3 install --upgrade pip setuptools wheel"
        )

        try:
            # Exécute en une seule fois
            exec_result = await asyncio.to_thread(
                container.exec_run,
                f"/bin/bash -c '{setup_cmd}'",
                workdir='/workspace'
            )
            
            if exec_result.exit_code != 0:
                print(f"    ⚠️ Warning: Container setup had issues: {exec_result.output.decode('utf-8') if exec_result.output else ''}")
            else:
                print(f"    ✅ Setup terminé")
                
        except Exception as e:
            print(f"    ⚠️ Erreur lors du setup container: {e}")


    def _sanitize_command(self, command: str) -> str:
        """
        Prépare une commande pour exécution sécurisée dans bash.
        Utilise un heredoc pour éviter les problèmes d'échappement.
        """
        import base64
        # Encode la commande en base64 pour éviter tout problème d'échappement
        encoded = base64.b64encode(command.encode('utf-8')).decode('utf-8')
        # Décode et exécute via bash
        return f'echo "{encoded}" | base64 -d | /bin/bash'

    async def execute_in_container(
        self,
        container_id: str,
        command: str,
        timeout: int = 600
    ) -> TerminalResult:
        """
        Exécute une commande dans le conteneur
        
        Args:
            container_id: ID du conteneur
            command: Commande à exécuter
            timeout: Timeout en secondes
            
        Returns:
            Résultat de l'exécution
        """
        if container_id not in self.containers:
            return TerminalResult(
                success=False,
                stdout="",
                stderr="",
                return_code=-1,
                error=f"Container {container_id} not found"
            )

        container = self.containers[container_id]

        try:
            # Prépare la commande de manière sécurisée
            safe_command = self._sanitize_command(command)
            
            # Exécute la commande avec timeout
            exec_result = await asyncio.wait_for(
                asyncio.to_thread(
                    container.exec_run,
                    safe_command,
                    workdir='/workspace',
                    demux=True  # Sépare stdout et stderr
                ),
                timeout=timeout
            )

            exit_code = exec_result.exit_code
            stdout_bytes, stderr_bytes = exec_result.output

            stdout = stdout_bytes.decode('utf-8') if stdout_bytes else ""
            stderr = stderr_bytes.decode('utf-8') if stderr_bytes else ""

            return TerminalResult(
                success=exit_code == 0,
                stdout=stdout,
                stderr=stderr,
                return_code=exit_code
            )

        except asyncio.TimeoutError:
            return TerminalResult(
                success=False,
                stdout="",
                stderr="",
                return_code=-1,
                error=f"Command timed out after {timeout}s"
            )
        except Exception as e:
            return TerminalResult(
                success=False,
                stdout="",
                stderr="",
                return_code=-1,
                error=str(e)
            )

    async def cleanup_container(self, container_id: str):
        """
        Arrête et supprime un conteneur
        
        Args:
            container_id: ID du conteneur à nettoyer
        """
        if container_id not in self.containers:
            return

        container = self.containers[container_id]

        try:
            # Arrête le conteneur
            await asyncio.to_thread(container.stop, timeout=10)
        except Exception:
            # Force kill si stop échoue
            try:
                await asyncio.to_thread(container.kill)
            except Exception:
                pass

        try:
            # Supprime le conteneur
            await asyncio.to_thread(container.remove, force=True)
        except Exception as e:
            print(f"⚠️ Warning: Could not remove container {container_id}: {e}")

        # Retire de la liste
        del self.containers[container_id]

    async def get_container_info(self, container_id: str) -> Optional[ContainerInfo]:
        """Récupère les informations d'un conteneur"""
        if container_id not in self.containers:
            return None

        container = self.containers[container_id]
        await asyncio.to_thread(container.reload)

        return ContainerInfo(
            container_id=container.id,
            name=container.name,
            status=container.status,
            workspace=container.attrs['Mounts'][0]['Source'] if container.attrs.get('Mounts') else None
        )

    async def cleanup_all(self):
        """Nettoie tous les conteneurs gérés"""
        container_ids = list(self.containers.keys())
        for container_id in container_ids:
            await self.cleanup_container(container_id)

    async def test(self):
        """Test rapide du DockerTool"""
        import tempfile
        
        print("🧪 Test DockerTool...")
        
        # Crée un workspace temporaire
        workspace = tempfile.mkdtemp(prefix="docker_test_")
        print(f"📁 Workspace: {workspace}")
        
        try:
            # Crée un conteneur
            print("📦 Creating container...")
            container_id = await self.create_container(workspace, name="test_agent")
            print(f"✅ Container created: {container_id[:12]}")
            
            # Test une commande simple
            print("🔧 Testing command execution...")
            result = await self.execute_in_container(container_id, "echo 'Hello from Docker!'")
            print(f"📤 Output: {result.stdout.strip()}")
            print(f"✅ Success: {result.success}")
            
            # Test installation de package
            print("📦 Testing package installation...")
            result = await self.execute_in_container(container_id, "pip3 install requests && python3 -c 'import requests; print(requests.__version__)'")
            print(f"📤 Output: {result.stdout.strip()}")
            print(f"✅ Success: {result.success}")
            
            # Info conteneur
            info = await self.get_container_info(container_id)
            print(f"ℹ️  Container info: {info}")
            
        finally:
            # Cleanup
            print("🧹 Cleaning up...")
            await self.cleanup_container(container_id)
            print("✅ Test complete!")


# Instance globale
docker_tool = DockerTool()


async def test():
    """Lance le test"""
    await docker_tool.test()


if __name__ == "__main__":
    asyncio.run(test())
