import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

df = pd.read_csv('ENCDM_Menage_2014.csv')

# Les 9 grands groupes de dépenses (DAP niveau 1)
grands_groupes = {
    'G1_Alimentation':     'DAP_G1',
    'G2_Boissons_tabac':   'DAP_G2',
    'G3_Habillement':      'DAP_G3',
    'G4_Logement_energie': 'DAP_G4',
    'G5_Equipement_maison':'DAP_G5',
    'G6_Sante':            'DAP_G6',
    'G7_Transport':        'DAP_G7',
    'G8_Loisirs_culture':  'DAP_G8',
    'G9_Resto_hotels':     'DAP_G9',
}

# Coefficient budgétaire moyen par quintile
print("=== Coefficients budgétaires (%) par quintile ===\n")
for label, col in grands_groupes.items():
    df[f'CB_{col}'] = df[col] / df['DAP'] * 100

cb_cols = [f'CB_{col}' for col in grands_groupes.values()]
labels   = list(grands_groupes.keys())

result = df.groupby('Quintiles')[cb_cols].mean()
result.columns = labels
print(result.round(1).T.to_string())

# Visualisation
fig, axes = plt.subplots(3, 3, figsize=(15, 12))
fig.suptitle('Coefficients budgétaires par quintile\n(% du budget total)', 
             fontsize=14, fontweight='bold')

for ax, (label, col) in zip(axes.flatten(), grands_groupes.items()):
    cb_col = f'CB_{col}'
    means = df.groupby('Quintiles')[cb_col].mean()
    bars = ax.bar(means.index, means.values, 
                  color=['#d62728','#ff7f0e','#2ca02c','#1f77b4','#9467bd'])
    ax.set_title(label.replace('_', ' '), fontsize=10, fontweight='bold')
    ax.set_xlabel('Quintile')
    ax.set_ylabel('% budget')
    ax.yaxis.set_major_formatter(mticker.FormatStrFormatter('%.1f%%'))

plt.tight_layout()
plt.savefig('coefficients_budgetaires.png', dpi=150, bbox_inches='tight')
plt.show()
print("\nGraphique sauvegardé !")

# === Coefficients budgétaires (%) par quintile ===

# Quintiles              1.0   2.0   3.0   4.0   5.0
# G1_Alimentation       49.3  47.2  44.6  41.7  33.8
# G2_Boissons_tabac      2.4   2.7   3.0   3.1   3.2
# G3_Habillement        28.0  26.0  25.7  25.3  23.8
# G4_Logement_energie    2.7   2.9   2.9   3.1   3.3
# G5_Equipement_maison   6.1   7.5   8.1   8.7   9.6
# G6_Sante               4.2   5.2   5.9   6.7   9.9
# G7_Transport           2.9   3.0   3.2   3.8   5.5
# G8_Loisirs_culture     3.2   4.1   4.8   5.3   6.7
# G9_Resto_hotels        1.3   1.6   1.7   2.4   4.4

# Graphique sauvegardé !
