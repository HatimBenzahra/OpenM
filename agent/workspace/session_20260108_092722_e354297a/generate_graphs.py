import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# Données fictives pour le classement IA 2025
models = ['GPT-5', 'Claude 4', 'Gemini Ultra', 'Llama 4', 'Mistral Large']
scores = [95, 88, 92, 85, 82]
benchmarks = ['MMLU', 'GSM8K', 'HumanEval', 'MATH', 'AGIEval']
data_matrix = np.array([
    [92, 94, 90, 93, 96],
    [85, 88, 86, 87, 84],
    [90, 92, 91, 89, 88],
    [82, 85, 83, 84, 81],
    [80, 83, 81, 82, 79]
])

# Graphique 1: Barres horizontales
plt.figure(figsize=(8,5))
plt.barh(models, scores, color=['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd'])
plt.xlabel('Score global')
plt.title('Classement des IA en 2025')
plt.tight_layout()
plt.savefig('ranking_bar.png', dpi=300)
plt.close()

# Graphique 2: Heatmap des benchmarks
plt.figure(figsize=(9,6))
plt.imshow(data_matrix, cmap='YlOrRd', aspect='auto')
plt.colorbar(label='Score')
plt.xticks(range(len(benchmarks)), benchmarks, rotation=45)
plt.yticks(range(len(models)), models)
plt.title('Performances par benchmark (2025)')
for i in range(len(models)):
    for j in range(len(benchmarks)):
        plt.text(j, i, f'{data_matrix[i,j]}', ha='center', va='center', color='black', fontsize=9)
plt.tight_layout()
plt.savefig('benchmarks_heatmap.png', dpi=300)
plt.close()

# Graphique 3: Évolution temporelle
plt.figure(figsize=(8,5))
years = [2020, 2021, 2022, 2023, 2024, 2025]
evolution = {
    'GPT': [65, 72, 80, 88, 92, 95],
    'Claude': [60, 68, 75, 82, 86, 88],
    'Gemini': [55, 65, 75, 85, 90, 92]
}
for model, scores in evolution.items():
    plt.plot(years, scores, marker='o', label=model, linewidth=2)
plt.xlabel('Année')
plt.ylabel('Score MMLU')
plt.title('Évolution des performances IA (2020-2025)')
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('evolution_trend.png', dpi=300)
plt.close()

print('Graphiques générés: ranking_bar.png, benchmarks_heatmap.png, evolution_trend.png')
