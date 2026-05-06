import pandas as pd
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import classification_report, confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns
import time

X_train = pd.read_csv('X_train.csv')
X_test  = pd.read_csv('X_test.csv')
y_train = pd.read_csv('y_train.csv').squeeze()
y_test  = pd.read_csv('y_test.csv').squeeze()

# ============================================================
# Les 4 modèles candidats — et pourquoi chacun
# ============================================================
models = {
    'Logistic Regression': LogisticRegression(
        max_iter=1000, 
        class_weight='balanced',  # gère le déséquilibre
        random_state=42
    ),
    'Random Forest': RandomForestClassifier(
        n_estimators=100,
        class_weight='balanced',
        random_state=42,
        n_jobs=-1
    ),
    'Gradient Boosting': GradientBoostingClassifier(
        n_estimators=100,
        random_state=42
    ),
    'KNN': KNeighborsClassifier(
        n_neighbors=5
    ),
}

# ============================================================
# Entraînement et évaluation
# ============================================================
results = {}

for name, model in models.items():
    print(f"\n{'='*50}")
    print(f"🔧 {name}")
    print('='*50)
    
    t0 = time.time()
    model.fit(X_train, y_train)
    train_time = time.time() - t0
    
    y_pred = model.predict(X_test)
    
    # Accuracy globale
    accuracy = (y_pred == y_test).mean()
    results[name] = {
        'accuracy': accuracy,
        'time': train_time,
        'y_pred': y_pred
    }
    
    print(f"⏱️  Temps : {train_time:.1f}s")
    print(f"🎯 Accuracy : {accuracy:.3f} ({accuracy*100:.1f}%)")
    print(f"\n{classification_report(y_test, y_pred)}")

# ============================================================
# Comparaison visuelle
# ============================================================
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle('Matrices de confusion — Comparaison des modèles', 
             fontsize=14, fontweight='bold')

for ax, (name, res) in zip(axes.flatten(), results.items()):
    cm = confusion_matrix(y_test, res['y_pred'])
    sns.heatmap(cm, annot=True, fmt='d', ax=ax, cmap='Blues',
                xticklabels=[f'Q{i}' for i in range(1,6)],
                yticklabels=[f'Q{i}' for i in range(1,6)])
    ax.set_title(f"{name}\nAccuracy: {res['accuracy']:.3f}")
    ax.set_xlabel('Prédit')
    ax.set_ylabel('Réel')

plt.tight_layout()
plt.savefig('comparaison_modeles.png', dpi=150, bbox_inches='tight')
plt.show()

# Résumé
print("\n=== RÉSUMÉ COMPARATIF ===")
print(f"{'Modèle':<25} {'Accuracy':>10} {'Temps':>8}")
print("-" * 45)
for name, res in results.items():
    print(f"{name:<25} {res['accuracy']:>10.3f} {res['time']:>7.1f}s")


# ==================================================
# 🔧 Logistic Regression
# ==================================================
# ⏱  Temps : 0.4s
# 🎯 Accuracy : 0.476 (47.6%)

# precision    recall  f1-score   support

# 1       0.48      0.65      0.56       472
# 2       0.29      0.26      0.28       541
# 3       0.29      0.23      0.26       608
# 4       0.40      0.40      0.40       695
# 5       0.73      0.74      0.73       878

# accuracy                           0.48      3194
# macro avg       0.44      0.46      0.44      3194
# weighted avg       0.46      0.48      0.47      3194


# ==================================================
# 🔧 Random Forest
# ==================================================
# ⏱  Temps : 0.3s
# 🎯 Accuracy : 0.545 (54.5%)

# precision    recall  f1-score   support

# 1       0.59      0.67      0.63       472
# 2       0.43      0.41      0.42       541
# 3       0.40      0.33      0.36       608
# 4       0.46      0.42      0.44       695
# 5       0.70      0.81      0.75       878

# accuracy                           0.55      3194
# macro avg       0.52      0.53      0.52      3194
# weighted avg       0.53      0.55      0.54      3194


# ==================================================
# 🔧 Gradient Boosting
# ==================================================

# ⏱  Temps : 24.0s
# 🎯 Accuracy : 0.590 (59.0%)

# precision    recall  f1-score   support

# 1       0.64      0.71      0.68       472
# 2       0.47      0.49      0.48       541
# 3       0.45      0.36      0.40       608
# 4       0.50      0.46      0.48       695
# 5       0.76      0.85      0.80       878

# accuracy                           0.59      3194
# macro avg       0.56      0.57      0.57      3194
# weighted avg       0.58      0.59      0.58      3194


# ==================================================
# 🔧 KNN
# ==================================================
# ⏱  Temps : 0.0s
# 🎯 Accuracy : 0.409 (40.9%)

# precision    recall  f1-score   support

# 1       0.42      0.49      0.46       472
# 2       0.29      0.33      0.31       541
# 3       0.26      0.28      0.27       608
# 4       0.31      0.28      0.29       695
# 5       0.69      0.60      0.65       878

# accuracy                           0.41      3194
# macro avg       0.40      0.40      0.40      3194
# weighted avg       0.42      0.41      0.41      3194


# === RÉSUMÉ COMPARATIF ===
# Modèle                      Accuracy    Temps
# ---------------------------------------------
# Logistic Regression            0.476     0.4s
# Random Forest                  0.545     0.3s
# Gradient Boosting              0.590    24.0s
# KNN                            0.409     0.0s
# ⏎                                                                