import pandas as pd
import numpy as np

df = pd.read_csv('encdm_ml_ready.csv')

print("=== Avant traitement ===")
print(f"NaN secteur : {df['secteur_activite_cm'].isna().sum()}")
print(f"Valeurs type_activite : {sorted(df['type_activite_cm'].unique())}")
print(f"Valeurs secteur : {sorted(df['secteur_activite_cm'].dropna().unique())}")

# 1. Remplacer NaN secteur par 0 = "Sans activité"
df['secteur_activite_cm'] = df['secteur_activite_cm'].fillna(0).astype(int)

# 2. Remplacer 99 dans type_activite par NaN puis mode
print(f"\ntype_activite value_counts :")
print(df['type_activite_cm'].value_counts().sort_index())

df['type_activite_cm'] = df['type_activite_cm'].replace(99, np.nan)
mode_activite = df['type_activite_cm'].mode()[0]
df['type_activite_cm'] = df['type_activite_cm'].fillna(mode_activite).astype(int)

# 3. Vérification finale
print("\n=== Après traitement ===")
print(f"NaN restants :\n{df.isnull().sum()[df.isnull().sum() > 0]}")
print(f"\nDistribution secteur_activite_cm :")
print(df['secteur_activite_cm'].value_counts().sort_index())
print(f"\nDistribution type_activite_cm :")
print(df['type_activite_cm'].value_counts().sort_index())

# 4. Sauvegarder
df.to_csv('encdm_ml_ready.csv', index=False)
print("\n✅ Dataset nettoyé et sauvegardé !")

# === Avant traitement ===
# NaN secteur : 4001
# Valeurs type_activite : [np.float64(1.0), np.float64(2.0), np.float64(3.0), np.float64(4.0), np.float64(5.0), np.float64(7.0), np.float64(8.0), np.float64(9.0), np.float64(10.0), np.float64(11.0), np.float64(99.0)]
# Valeurs secteur : [np.float64(0.0), np.float64(1.0), np.float64(2.0), np.float64(3.0), np.float64(4.0), np.float64(5.0), np.float64(9.0)]

# type_activite value_counts :
# type_activite_cm
# 1.0     11587
# 2.0       306
# 3.0        74
# 4.0      1071
# 5.0        35
# 7.0       899
# 8.0      1423
# 9.0       111
# 10.0      437
# 11.0       25
# 99.0        2
# Name: count, dtype: int64

# === Après traitement ===
# NaN restants :
# Series([], dtype: int64)

# Distribution secteur_activite_cm :
# secteur_activite_cm
# 0    4075
# 1    3225
# 2   1425
# 3    1546
# 4    2022
# 5    3635
# 9      42
# Name: count, dtype: int64

# Distribution type_activite_cm :
# type_activite_cm
# 1     11589
# 2       306
# 3        74
# 4      1071
# 5        35
# 7       899
# 8      1423
# 9       111
# 10      437
# 11       25
# Name: count, dtype: int64

# ✅ Dataset nettoyé et sauvegardé !