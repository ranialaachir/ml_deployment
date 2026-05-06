import pandas as pd
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.metrics import classification_report, confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns

X_train = pd.read_csv('X_train.csv')
X_test  = pd.read_csv('X_test.csv')
y_train = pd.read_csv('y_train.csv').squeeze()
y_test  = pd.read_csv('y_test.csv').squeeze()

# Modèle retenu
model = GradientBoostingClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)
y_pred = model.predict(X_test)

# ============================================================
# Métrique adaptée : Adjacent Accuracy
# "Est-ce qu'on est au moins dans le bon quintile ±1 ?"
# ============================================================
adjacent_correct = np.abs(y_pred - y_test) <= 1
adjacent_accuracy = adjacent_correct.mean()

exact_accuracy = (y_pred == y_test).mean()

print(f"Accuracy exacte    : {exact_accuracy:.3f} ({exact_accuracy*100:.1f}%)")
print(f"Accuracy ±1 quintle: {adjacent_accuracy:.3f} ({adjacent_accuracy*100:.1f}%)")
print(f"\nInterprétation : {adjacent_accuracy*100:.1f}% des ménages sont classés")
print(f"dans le bon quintile ou le quintile adjacent")

# ============================================================
# Feature Importance — ce que le modèle a VRAIMENT utilisé
# ============================================================
feature_names = X_train.columns.tolist()
importances = model.feature_importances_

feat_imp = pd.DataFrame({
    'feature': feature_names,
    'importance': importances
}).sort_values('importance', ascending=False).head(20)

print(f"\n=== Top 20 Features (Gradient Boosting) ===")
print(feat_imp.to_string(index=False))

# Visualisation
fig, ax = plt.subplots(figsize=(10, 8))
colors = ['#2ca02c' if 'CB_' in f or 'indice' in f or 'ratio' in f 
          else '#1f77b4' for f in feat_imp['feature']]
ax.barh(feat_imp['feature'][::-1], feat_imp['importance'][::-1], 
        color=colors[::-1], alpha=0.85)
ax.set_xlabel('Importance (Gradient Boosting)')
ax.set_title('Top 20 Features — ce que le modèle utilise vraiment\n(vert=feature économique, bleu=socio-démographique)')
plt.tight_layout()
plt.savefig('feature_importance.png', dpi=150, bbox_inches='tight')
plt.show()

# Accuracy exacte    : 0.590 (59.0%)
# Accuracy ±1 quintle: 0.894 (89.4%)

# Interprétation : 89.4% des ménages sont classés
# dans le bon quintile ou le quintile adjacent

# === Top 20 Features (Gradient Boosting) ===
# feature  importance
# CB_hotels_voyages    0.244864
# taille_menage    0.228454
# ratio_luxe_existence    0.093059
# CB_cereales    0.065197
# CB_habillement    0.052765
# CB_restaurants    0.044704
# CB_alimentation    0.035705
# milieu_1.0    0.026406
# CB_poissons    0.026391
# CB_hospitalisation    0.025816
# milieu_2.0    0.017808
# CB_sante_priv    0.016870
# niveau_scolaire_cm_5.0    0.013993
# ratio_viande_poisson    0.013885
# CB_textile_maison    0.012235
# CB_enseignement    0.009834
# age_cm    0.008672
# CB_logement_energ    0.008487
# type_activite_cm_8    0.007992
# part_cereales_alim    0.007562
