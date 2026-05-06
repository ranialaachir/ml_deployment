import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import matplotlib.pyplot as plt
import seaborn as sns

df = pd.read_csv('encdm_ml_ready.csv')

# ============================================================
# BLOC 1 — Identifier les types de variables
# ============================================================

# Variables continues → StandardScaler
continuous_features = [
    'CB_alimentation', 'CB_cereales', 'CB_huiles', 'CB_poissons',
    'CB_logement_energ', 'CB_habillement', 'CB_enseignement',
    'CB_transport', 'CB_sante_priv', 'CB_hospitalisation',
    'CB_restaurants', 'CB_hotels_voyages', 'CB_textile_maison',
    'ratio_viande_poisson', 'part_cereales_alim',
    'indice_existence', 'indice_distinction', 'ratio_luxe_existence',
    'age_cm',
]

# Variables catégorielles → One-Hot Encoding
categorical_features = [
    'milieu',             # 1=Urbain, 2=Rural → 2 catégories
    'sexe_cm',            # 1=Homme, 2=Femme
    'niveau_scolaire_cm', # 0→6 niveaux
    'type_activite_cm',   # 1,2,3...11
    'secteur_activite_cm',# 0→9
]

# Variable ordonnée → garder comme entier
ordinal_features = ['taille_menage']  # 1,2,3... personnes, ordre a du sens

# ============================================================
# BLOC 2 — Corrélation features vs quintile (aperçu rapide)
# ============================================================

print("=== Corrélation de Spearman avec le quintile ===\n")
correlations = {}
for col in continuous_features + ordinal_features:
    corr = df[col].corr(df['quintile'], method='spearman')
    correlations[col] = corr

corr_df = pd.DataFrame.from_dict(correlations, orient='index', 
                                   columns=['spearman_r'])
corr_df = corr_df.sort_values('spearman_r', key=abs, ascending=False)
print(corr_df.round(3).to_string())

# Visualisation
fig, ax = plt.subplots(figsize=(10, 8))
colors = ['#2ca02c' if x > 0 else '#d62728' for x in corr_df['spearman_r']]
bars = ax.barh(corr_df.index, corr_df['spearman_r'], color=colors, alpha=0.8)
ax.axvline(x=0, color='black', linewidth=0.8)
ax.set_xlabel('Corrélation de Spearman avec Quintile')
ax.set_title('Force du signal de chaque feature\n(vert=positif, rouge=négatif)')
ax.set_xlim(-1, 1)
for bar, val in zip(bars, corr_df['spearman_r']):
    ax.text(val + (0.02 if val >= 0 else -0.02), bar.get_y() + bar.get_height()/2,
            f'{val:.3f}', va='center', ha='left' if val >= 0 else 'right', fontsize=8)
plt.tight_layout()
plt.savefig('correlations_spearman.png', dpi=150, bbox_inches='tight')
plt.show()

# ============================================================
# BLOC 3 — One-Hot Encoding + Scaling + Split
# ============================================================

# One-hot encoding
df_encoded = pd.get_dummies(df, columns=categorical_features, drop_first=False)

# Séparer X et y
target = 'quintile'
feature_cols = [c for c in df_encoded.columns if c != target]
X = df_encoded[feature_cols]
y = df_encoded[target]

# Train/Test split — STRATIFIÉ (important vu le déséquilibre)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# Scaling des variables continues seulement
scaler = StandardScaler()
cont_cols_encoded = [c for c in X_train.columns 
                     if any(c.startswith(f) for f in continuous_features)]
# En fait on scale toutes les continues présentes dans X
cols_to_scale = [c for c in continuous_features + ordinal_features 
                 if c in X_train.columns]

X_train_scaled = X_train.copy()
X_test_scaled  = X_test.copy()
X_train_scaled[cols_to_scale] = scaler.fit_transform(X_train[cols_to_scale])
X_test_scaled[cols_to_scale]  = scaler.transform(X_test[cols_to_scale])

print(f"\n=== Données prêtes pour le modèle ===")
print(f"X_train : {X_train_scaled.shape}")
print(f"X_test  : {X_test_scaled.shape}")
print(f"Features totales après encoding : {X_train_scaled.shape[1]}")
print(f"\nDistribution train :")
print(y_train.value_counts().sort_index())
print(f"\nDistribution test :")
print(y_test.value_counts().sort_index())

# Sauvegarder
import joblib
joblib.dump(scaler, 'scaler.pkl')
X_train_scaled.to_csv('X_train.csv', index=False)
X_test_scaled.to_csv('X_test.csv', index=False)
y_train.to_csv('y_train.csv', index=False)
y_test.to_csv('y_test.csv', index=False)
print("\n✅ Tout sauvegardé !")

# === Corrélation de Spearman avec le quintile ===

# spearman_r
# taille_menage             -0.476
# CB_alimentation           -0.401
# CB_cereales               -0.391
# indice_existence          -0.377
# ratio_luxe_existence       0.368
# CB_restaurants             0.343
# indice_distinction         0.318
# CB_poissons               -0.297
# ratio_viande_poisson       0.251
# CB_hospitalisation         0.249
# CB_sante_priv              0.229
# part_cereales_alim        -0.207
# CB_huiles                 -0.193
# CB_enseignement            0.172
# CB_textile_maison          0.170
# CB_habillement            -0.137
# age_cm                     0.081
# CB_transport               0.071
# CB_hotels_voyages         -0.048
# CB_logement_energ          0.028

# === Données prêtes pour le modèle ===
# X_train : (12776, 48)
# X_test  : (3194, 48)
# Features totales après encoding : 48

# Distribution train :
# quintile
# 1    1888
# 2    2163
# 3    2431
# 4    2781
# 5    3513
# Name: count, dtype: int64

# Distribution test :
# quintile
# 1    472
# 2    541
# 3    608
# 4    695
# 5    878
# Name: count, dtype: int64

# ✅ Tout sauvegardé !