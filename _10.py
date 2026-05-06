import pandas as pd
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.model_selection import GridSearchCV
from sklearn.metrics import classification_report
import matplotlib.pyplot as plt
import seaborn as sns

X_train = pd.read_csv('X_train.csv')
X_test  = pd.read_csv('X_test.csv')
y_train = pd.read_csv('y_train.csv').squeeze()
y_test  = pd.read_csv('y_test.csv').squeeze()

# ============================================================
# GridSearch sur les hyperparamètres clés
# ============================================================
param_grid = {
    'n_estimators':    [100, 200, 300],
    'max_depth':       [3, 4, 5],
    'learning_rate':   [0.05, 0.1, 0.2],
    'subsample':       [0.8, 1.0],
}

print("🔍 GridSearch en cours... (patience, ~2-3 min)")
gs = GridSearchCV(
    GradientBoostingClassifier(random_state=42),
    param_grid,
    cv=5,                    # 5-fold cross validation
    scoring='accuracy',
    n_jobs=-1,
    verbose=1
)
gs.fit(X_train, y_train)

print(f"\n✅ Meilleurs paramètres : {gs.best_params_}")
print(f"✅ Meilleur score CV   : {gs.best_score_:.3f}")

# Évaluation sur le test set
best_model = gs.best_estimator_
y_pred = best_model.predict(X_test)

exact_acc    = (y_pred == y_test).mean()
adjacent_acc = (np.abs(y_pred - y_test) <= 1).mean()

print(f"\n=== Résultats modèle optimisé ===")
print(f"Accuracy exacte    : {exact_acc:.3f} ({exact_acc*100:.1f}%)")
print(f"Accuracy ±1        : {adjacent_acc:.3f} ({adjacent_acc*100:.1f}%)")
print(f"\n{classification_report(y_test, y_pred)}")

# Comparaison avant/après tuning
print(f"\n=== Gain du tuning ===")
print(f"Avant : 59.0% exact | 89.4% adjacent")
print(f"Après : {exact_acc*100:.1f}% exact | {adjacent_acc*100:.1f}% adjacent")
print(f"Gain  : +{(exact_acc-0.590)*100:.1f}% exact")