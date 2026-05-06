import pandas as pd
import numpy as np

df = pd.read_csv('ENCDM_Menage_2014.csv')

# ============================================================
# BLOC 1 — Features économiques (coefficients budgétaires)
# Basées sur la théorie d'Engel et nos observations EDA
# ============================================================

# --- Niveau EXISTENCE ---
df['CB_alimentation']   = df['DAP_G1']  / df['DAP']  # Loi d'Engel directe
df['CB_cereales']       = df['DAP_G01'] / df['DAP']  # Bien inférieur fort
df['CB_huiles']         = df['DAP_G04'] / df['DAP']  # Subventionné, inélastique
df['CB_poissons']       = df['DAP_G03'] / df['DAP']  # Substitut viande Q1
df['CB_logement_energ'] = df['DAP_G4']  / df['DAP']  # Nécessaire de base

# --- Niveau SOCIAL ---
df['CB_habillement']    = df['DAP_G3']  / df['DAP']  # Signal social universel
df['CB_enseignement']   = df['DAP_G85'] / df['DAP']  # Capital humain
df['CB_transport']      = df['DAP_G7']  / df['DAP']  # Mobilité sociale

# --- Niveau DISTINCTION ---
df['CB_sante_priv']     = df['DAP_G61'] / df['DAP']  # Médicaments privés
df['CB_hospitalisation']= df['DAP_G63'] / df['DAP']  # Soins hospitaliers
df['CB_restaurants']    = df['DAP_G91'] / df['DAP']  # Manger dehors
df['CB_hotels_voyages'] = df['DAP_G92'] / df['DAP']  # Tourisme
df['CB_textile_maison'] = df['DAP_G52'] / df['DAP']  # Décoration intérieure

# ============================================================
# BLOC 2 — Ratios économiques (relations entre catégories)
# ============================================================

# Ratio viande/poisson → proxy qualité protéines
df['ratio_viande_poisson'] = df['DAP_G02'] / (df['DAP_G03'] + 1)

# Part des céréales dans l'alimentation totale
df['part_cereales_alim']   = df['DAP_G01'] / (df['DAP_G1'] + 1)

# Indice d'existence (besoins primaires)
df['indice_existence']     = (df['DAP_G1'] + df['DAP_G4']) / df['DAP']

# Indice de distinction (besoins psychologiques)
df['indice_distinction']   = (df['DAP_G9'] + df['DAP_G6'] + df['DAP_G7']) / df['DAP']

# Ratio luxe/existence
df['ratio_luxe_existence'] = df['indice_distinction'] / (df['indice_existence'] + 0.01)

# ============================================================
# BLOC 3 — Variables socio-démographiques du chef de ménage
# ============================================================

df['taille_menage']        = df['Taille_ménage']
df['milieu']               = df['Milieu']          # 1=Urbain, 2=Rural
df['sexe_cm']              = df['Sexe_CM']
df['age_cm']               = df['Age_CM']
df['niveau_scolaire_cm']   = df['Niveau_scolaire_agreg_CM']
df['type_activite_cm']     = df['Type_activité_dominante_CM']
df['secteur_activite_cm']  = df['Secteur_activité_agreg_CM']

# ============================================================
# BLOC 4 — Variable cible
# ============================================================

df['quintile'] = df['Quintiles'].astype(int)

# ============================================================
# EXPORT — Dataset ML propre
# ============================================================

feature_cols = [
    # Coefficients budgétaires
    'CB_alimentation', 'CB_cereales', 'CB_huiles', 'CB_poissons',
    'CB_logement_energ', 'CB_habillement', 'CB_enseignement',
    'CB_transport', 'CB_sante_priv', 'CB_hospitalisation',
    'CB_restaurants', 'CB_hotels_voyages', 'CB_textile_maison',
    # Ratios économiques
    'ratio_viande_poisson', 'part_cereales_alim',
    'indice_existence', 'indice_distinction', 'ratio_luxe_existence',
    # Socio-démographiques
    'taille_menage', 'milieu', 'sexe_cm', 'age_cm',
    'niveau_scolaire_cm', 'type_activite_cm', 'secteur_activite_cm',
]

df_ml = df[feature_cols + ['quintile']].copy()

# Vérification
print("=== Dataset ML ===")
print(f"Shape : {df_ml.shape}")
print(f"\nValeurs manquantes :")
print(df_ml.isnull().sum()[df_ml.isnull().sum() > 0])
print(f"\nDistribution cible :")
print(df_ml['quintile'].value_counts().sort_index())
print(f"\nAperçu features :")
print(df_ml[feature_cols].describe().round(3))

df_ml.to_csv('encdm_ml_ready.csv', index=False)
print("\n✅ Dataset sauvegardé : encdm_ml_ready.csv")

# === Dataset ML ===
# Shape : (15970, 26)

# Valeurs manquantes :
# secteur_activite_cm    4001
# dtype: int64

# Distribution cible :
# quintile
# 1    2360
# 2    2704
# 3    3039
# 4    3476
# 5    4391
# Name: count, dtype: int64

# Aperçu features :
# CB_alimentation  CB_cereales  CB_huiles  CB_poissons  CB_logement_energ  CB_habillement  ...     milieu    sexe_cm     age_cm  niveau_scolaire_cm  type_activite_cm  secteur_activite_cm
# count        15970.000    15970.000  15970.000    15970.000          15970.000       15970.000  ...  15970.000  15970.000  15970.000           15970.000         15970.000            11969.000
# mean             0.421        0.072      0.097        0.048              0.030           0.255  ...      1.350      1.182     52.631               1.788             2.530                3.121
# std              0.140        0.043      0.057        0.037              0.030           0.120  ...      0.477      0.386     14.107               1.946             2.958                1.658
# min              0.016        0.000      0.000        0.000              0.000           0.027  ...      1.000      1.000     16.000               0.000             1.000                0.000
# 25%              0.323        0.041      0.056        0.022              0.011           0.167  ...      1.000      1.000     42.000               0.000             1.000                1.000
# 50%              0.417        0.064      0.086        0.040              0.023           0.234  ...      1.000      1.000     52.000               2.000             1.000                3.000
# 75%              0.515        0.095      0.126        0.064              0.040           0.322  ...      2.000      1.000     62.000               3.000             4.000                5.000
# max              0.934        0.386      0.568        0.417              0.400           0.880  ...      2.000      2.000     98.000               6.000            99.000                9.000

# [8 rows x 25 columns]

# ✅ Dataset sauvegardé : encdm_ml_ready.csv