"""TaskAnalyzer - Analyse et comprend le contexte d'une tâche utilisateur"""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional
from src.core.llm import OllamaClient
from src.core.config import config
import json


class TaskType(Enum):
    """Types de tâches reconnus par l'agent"""
    DOCUMENT = "document"      # Rapports, articles, LaTeX, markdown
    CODE = "code"              # Programmation, scripts, APIs
    RESEARCH = "research"      # Recherche d'informations, analyse
    DATA = "data"              # Analyse de données, visualisation
    SIMPLE = "simple"          # Tâches simples et rapides
    COMPLEX = "complex"        # Projets multi-phases


@dataclass
class TaskContext:
    """Contexte complet d'une tâche analysée"""
    original_request: str
    task_type: TaskType
    subject: str                          # Sujet principal (ex: "classement IA 2025")
    output_format: Optional[str] = None   # Format attendu (PDF, code, etc.)
    key_topics: List[str] = field(default_factory=list)  # Sujets à rechercher
    required_tools: List[str] = field(default_factory=list)
    complexity: str = "medium"            # simple, medium, complex
    language: str = "fr"                  # Langue de travail
    
    def to_dict(self) -> dict:
        return {
            "original_request": self.original_request,
            "task_type": self.task_type.value,
            "subject": self.subject,
            "output_format": self.output_format,
            "key_topics": self.key_topics,
            "required_tools": self.required_tools,
            "complexity": self.complexity,
            "language": self.language
        }


ANALYZER_SYSTEM_PROMPT = """Tu es un analyseur de tâches. Tu dois comprendre ce que l'utilisateur veut accomplir et extraire des informations structurées.

## Types de tâches
- **document**: Création de rapports, articles, documents LaTeX, markdown, PDF
- **code**: Programmation, scripts, APIs, applications
- **research**: Recherche d'informations pures sans création de document
- **data**: Analyse de données, graphiques, statistiques
- **simple**: Tâches très simples (créer un fichier, faire un calcul)
- **complex**: Projets multi-phases avec plusieurs livrables

## Analyse requise
Tu dois identifier:
1. Le TYPE de tâche (parmi ceux listés)
2. Le SUJET principal (en quelques mots)
3. Le FORMAT de sortie attendu (PDF, fichier Python, JSON, etc.)
4. Les SUJETS CLÉS à rechercher (liste de mots-clés)
5. Les OUTILS requis (terminal, search, scrape, etc.)
6. La COMPLEXITÉ (simple, medium, complex)

## Format de réponse
Réponds TOUJOURS en JSON valide:
```json
{
    "task_type": "document|code|research|data|simple|complex",
    "subject": "description courte du sujet principal",
    "output_format": "PDF|Python|JSON|HTML|etc ou null",
    "key_topics": ["topic1", "topic2", "topic3"],
    "required_tools": ["terminal", "search", "scrape"],
    "complexity": "simple|medium|complex",
    "reasoning": "explication de ton analyse"
}
```
"""


class TaskAnalyzer:
    """Analyseur intelligent de tâches"""
    
    def __init__(self):
        self.llm = None
    
    async def analyze(self, request: str) -> TaskContext:
        """Analyse une requête utilisateur et retourne le contexte"""
        
        # Détection rapide par mots-clés (fallback)
        quick_type = self._quick_detect(request)
        
        # Analyse LLM pour une compréhension profonde
        try:
            self.llm = OllamaClient(model=config.MODEL_FAST)
            
            response = await self.llm.generate_json(
                f"Analyse cette requête utilisateur:\n\n{request}",
                system=ANALYZER_SYSTEM_PROMPT
            )
            
            # Parse la réponse
            task_type = TaskType(response.get("task_type", quick_type.value))
            
            context = TaskContext(
                original_request=request,
                task_type=task_type,
                subject=response.get("subject", "Tâche non spécifiée"),
                output_format=response.get("output_format"),
                key_topics=response.get("key_topics", []),
                required_tools=response.get("required_tools", ["terminal"]),
                complexity=response.get("complexity", "medium"),
                language=self._detect_language(request)
            )
            
            return context
            
        except Exception as e:
            print(f"⚠️ Erreur d'analyse LLM, utilisation du fallback: {e}")
            return self._fallback_analyze(request, quick_type)
        
        finally:
            if self.llm:
                await self.llm.close()
    
    def _quick_detect(self, request: str) -> TaskType:
        """Détection rapide par mots-clés"""
        request_lower = request.lower()
        
        # Document
        doc_keywords = ["rapport", "document", "latex", "pdf", "article", 
                       "rédiger", "écrire", "report", "paper"]
        if any(kw in request_lower for kw in doc_keywords):
            return TaskType.DOCUMENT
        
        # Code
        code_keywords = ["code", "script", "python", "javascript", "api",
                        "fonction", "programme", "application", "développer"]
        if any(kw in request_lower for kw in code_keywords):
            return TaskType.CODE
        
        # Data
        data_keywords = ["graphe", "graphique", "données", "analyse", "csv",
                        "statistiques", "visualisation", "chart", "plot"]
        if any(kw in request_lower for kw in data_keywords):
            return TaskType.DATA
        
        # Research
        research_keywords = ["recherche", "trouve", "cherche", "information",
                           "wiki", "documentation"]
        if any(kw in request_lower for kw in research_keywords):
            return TaskType.RESEARCH
        
        # Simple
        if len(request.split()) < 10:
            return TaskType.SIMPLE
        
        return TaskType.COMPLEX
    
    def _detect_language(self, request: str) -> str:
        """Détecte la langue de la requête"""
        # Mots français courants
        french_words = ["le", "la", "les", "un", "une", "de", "du", "des", 
                       "et", "est", "sont", "pour", "avec", "sur", "dans"]
        words = request.lower().split()
        french_count = sum(1 for w in words if w in french_words)
        
        return "fr" if french_count >= 2 else "en"
    
    def _fallback_analyze(self, request: str, task_type: TaskType) -> TaskContext:
        """Analyse de fallback sans LLM"""
        
        # Extrait les mots-clés significatifs
        stopwords = {"le", "la", "les", "un", "une", "de", "du", "des", 
                    "et", "est", "sont", "pour", "avec", "sur", "dans",
                    "moi", "me", "créer", "faire", "the", "a", "an", "is", "are"}
        words = request.lower().split()
        keywords = [w for w in words if len(w) > 3 and w not in stopwords][:5]
        
        # Détermine le format de sortie
        output_format = None
        if "latex" in request.lower() or "pdf" in request.lower():
            output_format = "PDF"
        elif "python" in request.lower() or ".py" in request.lower():
            output_format = "Python"
        elif "json" in request.lower():
            output_format = "JSON"
        
        return TaskContext(
            original_request=request,
            task_type=task_type,
            subject=" ".join(keywords[:3]) if keywords else "Tâche",
            output_format=output_format,
            key_topics=keywords,
            required_tools=["terminal", "search"],
            complexity="medium",
            language=self._detect_language(request)
        )


# Instance globale
task_analyzer = TaskAnalyzer()


async def test_analyzer():
    """Test de l'analyseur"""
    test_cases = [
        "Créer moi un rapport en latex avec des graphes sur le classement des IA en 2025",
        "Écris un script Python qui télécharge des images depuis une URL",
        "Recherche les dernières actualités sur OpenAI",
        "Créer un fichier hello.py qui affiche Bonjour"
    ]
    
    for request in test_cases:
        print(f"\n{'='*60}")
        print(f"Request: {request}")
        context = await task_analyzer.analyze(request)
        print(f"Type: {context.task_type.value}")
        print(f"Subject: {context.subject}")
        print(f"Topics: {context.key_topics}")
        print(f"Output: {context.output_format}")


if __name__ == "__main__":
    import asyncio
    asyncio.run(test_analyzer())
