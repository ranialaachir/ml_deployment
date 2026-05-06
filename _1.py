import pandas as pd
import numpy as np

df = pd.read_csv('ENCDM_Menage_2014.csv')  # ou .xlsx

# 1. Distribution de la variable cible existante
print("=== Distribution Quintiles HCP ===")
print(df['Quintiles'].value_counts().sort_index())
print(df['Quintiles'].isna().sum(), "valeurs manquantes")

# 2. Notre variable principale : DAP (dépenses par tête)
print("\n=== DAP (dépenses annuelles par tête) ===")
print(df['DAP'].describe())

# 3. Reproduire les quintiles nous-mêmes (weighted quantiles)
# Le HCP utilise coef_ménage pour pondérer
df_sorted = df.sort_values('DAP')
df_sorted['cum_weight'] = df_sorted['coef_ménage'].cumsum()
total_weight = df_sorted['coef_ménage'].sum()
df_sorted['weight_pct'] = df_sorted['cum_weight'] / total_weight

df_sorted['Quintile_recalc'] = pd.cut(
    df_sorted['weight_pct'],
    bins=[0, 0.2, 0.4, 0.6, 0.8, 1.0],
    labels=[1, 2, 3, 4, 5]
)

# 4. Comparer HCP vs recalculé
print("\n=== Comparaison HCP vs Recalculé ===")
print(pd.crosstab(df_sorted['Quintiles'], df_sorted['Quintile_recalc']))

# 5. Seuils de DAP par quintile
print("\n=== Seuils de dépenses par quintile (DAP annuel/tête) ===")
for q in [1, 2, 3, 4, 5]:
    subset = df[df['Quintiles'] == q]['DAP']
    print(f"Q{q}: [{subset.min():.0f} - {subset.max():.0f}] DH/an | médiane={subset.median():.0f}")

# === Distribution Quintiles HCP ===
# Quintiles
# 1.0    2360
# 2.0    2704
# 3.0    3039
# 4.0    3476
# 5.0    4391
# Name: count, dtype: int64
# 0 valeurs manquantes

# === DAP (dépenses annuelles par tête) ===
# count     15970.000000
# mean      19092.471971
# std       20444.332502
# min        1145.383333
# 25%        8842.820833
# 50%       13450.950000
# 75%       21600.166667
# max      469121.000000
# Name: DAP, dtype: float64

# === Comparaison HCP vs Recalculé ===
# Quintile_recalc     1     2     3     4     5
# Quintiles
# 1.0              2360     0     0     0     0
# 2.0               914  1790     0     0     0
# 3.0                 0  1391  1648     0     0
# 4.0                 0     0  1542  1934     0
# 5.0                 0     0     0  1252  3139

# === Seuils de dépenses par quintile (DAP annuel/tête) ===
# Q1: [1145 - 7150] DH/an | médiane=5634
# Q2: [7152 - 9964] DH/an | médiane=8561
# Q3: [9965 - 13640] DH/an | médiane=11651
# Q4: [13640 - 20394] DH/an | médiane=16421
# Q5: [20395 - 469121] DH/an | médiane=30293
