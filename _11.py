import pandas as pd
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.model_selection import RandomizedSearchCV
from sklearn.metrics import classification_report
import joblib

X_train = pd.read_csv('X_train.csv')
X_test  = pd.read_csv('X_test.csv')
y_train = pd.read_csv('y_train.csv').squeeze()
y_test  = pd.read_csv('y_test.csv').squeeze()

# RandomizedSearch au lieu de GridSearch
# → teste 20 combinaisons aléatoires au lieu de 270
param_dist = {
    'n_estimators':  [100, 200, 300],
    'max_depth':     [3, 4, 5],
    'learning_rate': [0.05, 0.1, 0.2],
    'subsample':     [0.8, 1.0],
}

rs = RandomizedSearchCV(
    GradientBoostingClassifier(random_state=42),
    param_dist,
    n_iter=20,          # ← seulement 20 combinaisons
    cv=3,               # ← 3 folds au lieu de 5
    scoring='accuracy',
    random_state=42,
    verbose=1
)

rs.fit(X_train, y_train)

print(f"✅ Meilleurs paramètres : {rs.best_params_}")
print(f"✅ Meilleur score CV    : {rs.best_score_:.3f}")

best_model = rs.best_estimator_
y_pred = best_model.predict(X_test)

exact_acc    = (y_pred == y_test).mean()
adjacent_acc = (np.abs(y_pred - y_test) <= 1).mean()

print(f"\nAccuracy exacte : {exact_acc:.3f}")
print(f"Accuracy ±1     : {adjacent_acc:.3f}")
print(f"\n{classification_report(y_test, y_pred)}")

# Sauvegarder le modèle
joblib.dump(best_model, 'model_gb_optimise.pkl')
print("\n✅ Modèle sauvegardé : model_gb_optimise.pkl")