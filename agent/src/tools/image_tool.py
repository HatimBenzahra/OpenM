"""ImageTool - Outil de génération d'images et de visualisations

Cet outil permet à l'agent de:
1. Générer des graphiques (matplotlib, plotly)
2. Créer des diagrammes (mermaid, graphviz)
3. Générer des images via API (si disponible)
4. Convertir des données en visualisations
"""

import os
import json
import base64
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import asyncio


class ImageType(Enum):
    """Types d'images supportés"""
    CHART_BAR = "bar_chart"
    CHART_LINE = "line_chart"
    CHART_PIE = "pie_chart"
    CHART_SCATTER = "scatter_chart"
    DIAGRAM_FLOWCHART = "flowchart"
    DIAGRAM_SEQUENCE = "sequence"
    DIAGRAM_CLASS = "class_diagram"
    DIAGRAM_MINDMAP = "mindmap"
    INFOGRAPHIC = "infographic"
    CUSTOM = "custom"


@dataclass
class ImageResult:
    """Résultat de génération d'image"""
    success: bool
    image_path: Optional[str] = None
    image_type: Optional[ImageType] = None
    code_used: Optional[str] = None
    error: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "success": self.success,
            "image_path": self.image_path,
            "image_type": self.image_type.value if self.image_type else None,
            "error": self.error
        }


class ImageTool:
    """Outil de génération d'images et visualisations"""

    def __init__(self, workspace: str):
        self.workspace = workspace
        self.images_dir = os.path.join(workspace, "images")
        os.makedirs(self.images_dir, exist_ok=True)

    def generate_matplotlib_code(
        self,
        chart_type: ImageType,
        data: Dict[str, Any],
        title: str = "",
        xlabel: str = "",
        ylabel: str = "",
        style: str = "seaborn-v0_8-whitegrid"
    ) -> str:
        """Génère le code matplotlib pour un graphique"""

        code_parts = [
            "import matplotlib.pyplot as plt",
            "import numpy as np",
            f"plt.style.use('{style}')" if style else "",
            "plt.figure(figsize=(10, 6))",
        ]

        if chart_type == ImageType.CHART_BAR:
            labels = data.get("labels", [])
            values = data.get("values", [])
            colors = data.get("colors", None)

            code_parts.extend([
                f"labels = {labels}",
                f"values = {values}",
                f"colors = {colors}" if colors else "colors = None",
                "plt.bar(labels, values, color=colors)",
            ])

        elif chart_type == ImageType.CHART_LINE:
            x = data.get("x", [])
            y = data.get("y", [])
            # Support multi-lignes
            if isinstance(y[0], list):
                labels = data.get("line_labels", [f"Ligne {i+1}" for i in range(len(y))])
                for i, y_values in enumerate(y):
                    code_parts.append(f"plt.plot({x}, {y_values}, label='{labels[i]}', marker='o')")
                code_parts.append("plt.legend()")
            else:
                code_parts.append(f"plt.plot({x}, {y}, marker='o')")

        elif chart_type == ImageType.CHART_PIE:
            labels = data.get("labels", [])
            values = data.get("values", [])
            explode = data.get("explode", None)

            code_parts.extend([
                f"labels = {labels}",
                f"values = {values}",
                f"explode = {explode}" if explode else "explode = None",
                "plt.pie(values, labels=labels, explode=explode, autopct='%1.1f%%', startangle=90)",
                "plt.axis('equal')",
            ])

        elif chart_type == ImageType.CHART_SCATTER:
            x = data.get("x", [])
            y = data.get("y", [])
            sizes = data.get("sizes", None)
            colors = data.get("colors", None)

            code_parts.extend([
                f"x = {x}",
                f"y = {y}",
                f"sizes = {sizes}" if sizes else "sizes = None",
                f"colors = {colors}" if colors else "colors = None",
                "plt.scatter(x, y, s=sizes, c=colors, alpha=0.6)",
            ])

        # Ajoute titre et labels
        if title:
            code_parts.append(f"plt.title('{title}', fontsize=14, fontweight='bold')")
        if xlabel:
            code_parts.append(f"plt.xlabel('{xlabel}')")
        if ylabel:
            code_parts.append(f"plt.ylabel('{ylabel}')")

        code_parts.extend([
            "plt.tight_layout()",
            f"plt.savefig('{self.images_dir}/chart.png', dpi=150, bbox_inches='tight')",
            "plt.close()",
            f"print('Image saved to {self.images_dir}/chart.png')"
        ])

        return "\n".join(code_parts)

    def generate_mermaid_code(
        self,
        diagram_type: ImageType,
        data: Dict[str, Any]
    ) -> str:
        """Génère le code Mermaid pour un diagramme"""

        if diagram_type == ImageType.DIAGRAM_FLOWCHART:
            direction = data.get("direction", "TD")  # TB, BT, LR, RL
            nodes = data.get("nodes", [])
            edges = data.get("edges", [])

            mermaid = [f"flowchart {direction}"]
            for node in nodes:
                node_id = node.get("id", "")
                label = node.get("label", node_id)
                shape = node.get("shape", "rect")  # rect, round, diamond, etc.

                if shape == "round":
                    mermaid.append(f"    {node_id}(({label}))")
                elif shape == "diamond":
                    mermaid.append(f"    {node_id}{{{label}}}")
                else:
                    mermaid.append(f"    {node_id}[{label}]")

            for edge in edges:
                from_node = edge.get("from", "")
                to_node = edge.get("to", "")
                label = edge.get("label", "")

                if label:
                    mermaid.append(f"    {from_node} -->|{label}| {to_node}")
                else:
                    mermaid.append(f"    {from_node} --> {to_node}")

            return "\n".join(mermaid)

        elif diagram_type == ImageType.DIAGRAM_SEQUENCE:
            actors = data.get("actors", [])
            messages = data.get("messages", [])

            mermaid = ["sequenceDiagram"]
            for actor in actors:
                mermaid.append(f"    participant {actor}")

            for msg in messages:
                from_actor = msg.get("from", "")
                to_actor = msg.get("to", "")
                text = msg.get("text", "")
                msg_type = msg.get("type", "solid")  # solid, dashed, async

                if msg_type == "dashed":
                    mermaid.append(f"    {from_actor}-->>>{to_actor}: {text}")
                elif msg_type == "async":
                    mermaid.append(f"    {from_actor}->>+{to_actor}: {text}")
                else:
                    mermaid.append(f"    {from_actor}->>{to_actor}: {text}")

            return "\n".join(mermaid)

        elif diagram_type == ImageType.DIAGRAM_MINDMAP:
            root = data.get("root", "Root")
            branches = data.get("branches", [])

            mermaid = ["mindmap", f"  root(({root}))"]

            def add_branch(branch, indent=2):
                lines = []
                name = branch.get("name", "")
                children = branch.get("children", [])

                lines.append("  " * indent + name)
                for child in children:
                    if isinstance(child, str):
                        lines.append("  " * (indent + 1) + child)
                    else:
                        lines.extend(add_branch(child, indent + 1))
                return lines

            for branch in branches:
                mermaid.extend(add_branch(branch))

            return "\n".join(mermaid)

        return ""

    def generate_latex_tikz_chart(
        self,
        chart_type: ImageType,
        data: Dict[str, Any],
        title: str = ""
    ) -> str:
        """Génère le code LaTeX/TikZ pour un graphique (à intégrer dans un document LaTeX)"""

        tikz_parts = [
            "\\begin{tikzpicture}",
            "\\begin{axis}["
        ]

        if chart_type == ImageType.CHART_BAR:
            labels = data.get("labels", [])
            values = data.get("values", [])

            tikz_parts.extend([
                "    ybar,",
                "    enlargelimits=0.15,",
                f"    ylabel={{{data.get('ylabel', 'Valeur')}}}," if data.get('ylabel') else "",
                f"    symbolic x coords={{{','.join(labels)}}},",
                "    xtick=data,",
                "    nodes near coords,",
                "    nodes near coords align={vertical},",
                f"    title={{{title}}}," if title else "",
                "]",
            ])

            coords = " ".join([f"({labels[i]},{values[i]})" for i in range(len(labels))])
            tikz_parts.append(f"\\addplot coordinates {{{coords}}};")

        elif chart_type == ImageType.CHART_LINE:
            x = data.get("x", [])
            y = data.get("y", [])

            tikz_parts.extend([
                "    xlabel={X},",
                "    ylabel={Y},",
                "    grid=major,",
                f"    title={{{title}}}," if title else "",
                "]",
            ])

            coords = " ".join([f"({x[i]},{y[i]})" for i in range(len(x))])
            tikz_parts.append(f"\\addplot[mark=*,blue] coordinates {{{coords}}};")

        tikz_parts.extend([
            "\\end{axis}",
            "\\end{tikzpicture}"
        ])

        return "\n".join([p for p in tikz_parts if p])

    def generate_table_latex(
        self,
        headers: List[str],
        rows: List[List[Any]],
        caption: str = "",
        label: str = ""
    ) -> str:
        """Génère un tableau LaTeX"""

        num_cols = len(headers)
        col_format = "|" + "|".join(["c"] * num_cols) + "|"

        latex_parts = [
            "\\begin{table}[h!]",
            "\\centering",
            f"\\begin{{tabular}}{{{col_format}}}",
            "\\hline",
            " & ".join(headers) + " \\\\",
            "\\hline",
        ]

        for row in rows:
            latex_parts.append(" & ".join([str(cell) for cell in row]) + " \\\\")

        latex_parts.extend([
            "\\hline",
            "\\end{tabular}",
            f"\\caption{{{caption}}}" if caption else "",
            f"\\label{{{label}}}" if label else "",
            "\\end{table}"
        ])

        return "\n".join([p for p in latex_parts if p])

    async def generate_chart(
        self,
        chart_type: ImageType,
        data: Dict[str, Any],
        title: str = "",
        filename: str = "chart.png",
        **kwargs
    ) -> ImageResult:
        """Génère un graphique et le sauvegarde"""

        try:
            # Génère le code matplotlib
            code = self.generate_matplotlib_code(
                chart_type=chart_type,
                data=data,
                title=title,
                xlabel=kwargs.get("xlabel", ""),
                ylabel=kwargs.get("ylabel", ""),
                style=kwargs.get("style", "seaborn-v0_8-whitegrid")
            )

            # Sauvegarde le code dans un fichier Python
            script_path = os.path.join(self.workspace, "generate_chart.py")
            with open(script_path, 'w', encoding='utf-8') as f:
                f.write(code)

            # Retourne le code pour que l'agent l'exécute
            image_path = os.path.join(self.images_dir, filename)

            return ImageResult(
                success=True,
                image_path=image_path,
                image_type=chart_type,
                code_used=code
            )

        except Exception as e:
            return ImageResult(
                success=False,
                error=str(e)
            )

    def get_chart_template(self, chart_type: str) -> Dict[str, Any]:
        """Retourne un template de données pour un type de graphique"""

        templates = {
            "bar": {
                "type": "bar_chart",
                "data": {
                    "labels": ["A", "B", "C", "D"],
                    "values": [10, 25, 15, 30],
                    "colors": ["#3498db", "#e74c3c", "#2ecc71", "#f39c12"]
                },
                "title": "Mon graphique en barres",
                "xlabel": "Catégories",
                "ylabel": "Valeurs"
            },
            "line": {
                "type": "line_chart",
                "data": {
                    "x": [1, 2, 3, 4, 5],
                    "y": [2, 4, 6, 8, 10],
                },
                "title": "Mon graphique linéaire",
                "xlabel": "X",
                "ylabel": "Y"
            },
            "pie": {
                "type": "pie_chart",
                "data": {
                    "labels": ["Part A", "Part B", "Part C"],
                    "values": [45, 30, 25],
                },
                "title": "Mon graphique en camembert"
            },
            "comparison": {
                "type": "bar_chart",
                "data": {
                    "labels": ["Option 1", "Option 2", "Option 3"],
                    "values": [85, 90, 78],
                    "colors": ["#3498db", "#2ecc71", "#e74c3c"]
                },
                "title": "Comparaison",
                "ylabel": "Score"
            }
        }

        return templates.get(chart_type, templates["bar"])


# Fonctions utilitaires pour générer des visualisations courantes
def generate_comparison_chart_code(
    items: List[str],
    values: List[float],
    title: str,
    ylabel: str = "Score",
    filename: str = "comparison.png"
) -> str:
    """Génère le code Python pour un graphique de comparaison"""

    return f'''import matplotlib.pyplot as plt
import numpy as np

# Données
items = {items}
values = {values}

# Couleurs automatiques
colors = plt.cm.viridis(np.linspace(0.2, 0.8, len(items)))

# Création du graphique
fig, ax = plt.subplots(figsize=(12, 6))
bars = ax.bar(items, values, color=colors, edgecolor='black', linewidth=0.5)

# Ajoute les valeurs sur les barres
for bar, value in zip(bars, values):
    height = bar.get_height()
    ax.annotate(f'{{value:.1f}}',
                xy=(bar.get_x() + bar.get_width() / 2, height),
                xytext=(0, 3),
                textcoords="offset points",
                ha='center', va='bottom', fontsize=10, fontweight='bold')

# Style
ax.set_ylabel('{ylabel}', fontsize=12)
ax.set_title('{title}', fontsize=14, fontweight='bold', pad=20)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
plt.xticks(rotation=45, ha='right')
plt.tight_layout()

# Sauvegarde
plt.savefig('{filename}', dpi=150, bbox_inches='tight', facecolor='white')
plt.close()
print(f"Chart saved to {filename}")
'''


def generate_timeline_chart_code(
    events: List[Dict[str, Any]],
    title: str,
    filename: str = "timeline.png"
) -> str:
    """Génère le code Python pour une timeline"""

    dates = [e.get("date", "") for e in events]
    labels = [e.get("label", "") for e in events]

    return f'''import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime

# Données
dates_str = {dates}
labels = {labels}

# Parse les dates
dates = [datetime.strptime(d, "%Y-%m-%d") for d in dates_str]

# Création du graphique
fig, ax = plt.subplots(figsize=(14, 6))

# Ligne de temps
ax.axhline(0, color='black', linewidth=0.5)

# Points et labels
for i, (date, label) in enumerate(zip(dates, labels)):
    y = 0.5 if i % 2 == 0 else -0.5
    ax.plot(date, 0, 'o', markersize=10, color='#3498db')
    ax.annotate(label, (date, y), ha='center', fontsize=9,
                arrowprops=dict(arrowstyle='->', color='gray'))

# Style
ax.set_title('{title}', fontsize=14, fontweight='bold')
ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
ax.xaxis.set_major_locator(mdates.MonthLocator())
plt.xticks(rotation=45)
ax.set_ylim(-2, 2)
ax.set_yticks([])
ax.spines['left'].set_visible(False)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
plt.tight_layout()

# Sauvegarde
plt.savefig('{filename}', dpi=150, bbox_inches='tight', facecolor='white')
plt.close()
print(f"Timeline saved to {filename}")
'''


def generate_dashboard_code(
    metrics: Dict[str, float],
    title: str,
    filename: str = "dashboard.png"
) -> str:
    """Génère le code Python pour un dashboard simple"""

    labels = list(metrics.keys())
    values = list(metrics.values())

    return f'''import matplotlib.pyplot as plt
import numpy as np

# Données
labels = {labels}
values = {values}

# Création du dashboard
fig, axes = plt.subplots(1, len(labels), figsize=(4*len(labels), 4))
if len(labels) == 1:
    axes = [axes]

colors = ['#3498db', '#2ecc71', '#e74c3c', '#f39c12', '#9b59b6']

for i, (ax, label, value) in enumerate(zip(axes, labels, values)):
    color = colors[i % len(colors)]

    # Cercle de progression (style gauge)
    theta = np.linspace(0, 2*np.pi*value/100, 100)
    r = 1
    ax.plot(r*np.cos(theta), r*np.sin(theta), linewidth=10, color=color)
    ax.plot(np.cos(np.linspace(0, 2*np.pi, 100)), np.sin(np.linspace(0, 2*np.pi, 100)),
            linewidth=2, color='lightgray', alpha=0.5)

    # Valeur au centre
    ax.text(0, 0, f'{{value:.0f}}%', ha='center', va='center', fontsize=20, fontweight='bold')
    ax.text(0, -0.3, label, ha='center', va='center', fontsize=10)

    ax.set_xlim(-1.5, 1.5)
    ax.set_ylim(-1.5, 1.5)
    ax.set_aspect('equal')
    ax.axis('off')

fig.suptitle('{title}', fontsize=14, fontweight='bold')
plt.tight_layout()

# Sauvegarde
plt.savefig('{filename}', dpi=150, bbox_inches='tight', facecolor='white')
plt.close()
print(f"Dashboard saved to {filename}")
'''


# Instance globale
image_tool: Optional[ImageTool] = None


def get_image_tool(workspace: str) -> ImageTool:
    """Récupère ou crée l'instance de l'outil image"""
    global image_tool
    if image_tool is None or image_tool.workspace != workspace:
        image_tool = ImageTool(workspace)
    return image_tool


# Test
async def test_image_tool():
    """Test de l'ImageTool"""
    import tempfile

    workspace = tempfile.mkdtemp(prefix="image_test_")
    tool = ImageTool(workspace)

    # Test génération de code matplotlib
    data = {
        "labels": ["GPT-4", "Claude", "Gemini", "LLaMA"],
        "values": [95, 92, 88, 85],
        "colors": ["#3498db", "#e74c3c", "#2ecc71", "#f39c12"]
    }

    result = await tool.generate_chart(
        chart_type=ImageType.CHART_BAR,
        data=data,
        title="Comparaison des modèles IA",
        ylabel="Score de performance"
    )

    print(f"Résultat: {result.to_dict()}")
    print(f"\nCode généré:\n{result.code_used}")


if __name__ == "__main__":
    asyncio.run(test_image_tool())
