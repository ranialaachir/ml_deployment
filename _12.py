import os
import logging
import joblib
import numpy as np
import pandas as pd

from sklearn.ensemble import GradientBoostingClassifier
from sklearn.model_selection import RandomizedSearchCV, StratifiedKFold
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    accuracy_score,
    make_scorer
)

# ==========================================================
# Configuration
# ==========================================================

RANDOM_STATE = 42
N_ITER = 20
N_SPLITS = 3
MODEL_PATH = "model_gb_optimise.pkl"
LOG_PATH = "training.log"

# ==========================================================
# Logging setup
# ==========================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s — %(levelname)s — %(message)s",
    handlers=[
        logging.FileHandler(LOG_PATH),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

# ==========================================================
# Custom scorer (±1 accuracy for ordinal targets)
# ==========================================================

def adjacent_accuracy(y_true, y_pred):
    y_true = np.asarray(y_true)
    y_pred = np.asarray(y_pred)
    return np.mean(np.abs(y_pred - y_true) <= 1)

adjacent_scorer = make_scorer(adjacent_accuracy)

# ==========================================================
# Data loading
# ==========================================================

def load_data():
    logger.info("Loading datasets...")

    X_train = pd.read_csv("X_train.csv")
    X_test  = pd.read_csv("X_test.csv")
    y_train = pd.read_csv("y_train.csv").squeeze()
    y_test  = pd.read_csv("y_test.csv").squeeze()

    # Basic validation
    assert len(X_train) == len(y_train), "Mismatch in X_train / y_train sizes"
    assert len(X_test) == len(y_test), "Mismatch in X_test / y_test sizes"

    logger.info(f"Train shape: {X_train.shape}")
    logger.info(f"Test shape: {X_test.shape}")

    return X_train, X_test, y_train, y_test

# ==========================================================
# Model training
# ==========================================================

def train_model(X_train, y_train, optimize_adjacent=False):

    param_dist = {
        "n_estimators":  [100, 200, 300],
        "max_depth":     [3, 4, 5],
        "learning_rate": [0.05, 0.1, 0.2],
        "subsample":     [0.8, 1.0],
    }

    cv = StratifiedKFold(
        n_splits=N_SPLITS,
        shuffle=True,
        random_state=RANDOM_STATE
    )

    scoring = adjacent_scorer if optimize_adjacent else "accuracy"

    logger.info(f"Starting RandomizedSearchCV (scoring={scoring})...")

    rs = RandomizedSearchCV(
        estimator=GradientBoostingClassifier(random_state=RANDOM_STATE),
        param_distributions=param_dist,
        n_iter=N_ITER,
        cv=cv,
        scoring=scoring,
        random_state=RANDOM_STATE,
        verbose=1,
        n_jobs=-1
    )

    rs.fit(X_train, y_train)

    logger.info(f"Best parameters: {rs.best_params_}")
    logger.info(f"Best CV score: {rs.best_score_:.4f}")

    return rs

# ==========================================================
# Evaluation
# ==========================================================

def evaluate_model(model, X_test, y_test):

    logger.info("Evaluating model on test set...")

    y_pred = model.predict(X_test)

    exact_acc = accuracy_score(y_test, y_pred)
    logger.info(f"Exact accuracy: {exact_acc:.4f}")

    # If numeric → compute ±1 accuracy
    if np.issubdtype(np.array(y_test).dtype, np.number):
        adj_acc = adjacent_accuracy(y_test, y_pred)
        logger.info(f"Adjacent accuracy (±1): {adj_acc:.4f}")
    else:
        adj_acc = None

    report = classification_report(y_test, y_pred, zero_division=0)
    cm = confusion_matrix(y_test, y_pred)

    logger.info("\nClassification Report:\n" + report)
    logger.info("\nConfusion Matrix:\n" + str(cm))

    return {
        "exact_accuracy": exact_acc,
        "adjacent_accuracy": adj_acc,
        "classification_report": report,
        "confusion_matrix": cm
    }

# ==========================================================
# Save model + metadata
# ==========================================================

def save_artifacts(search, X_train, metrics):

    logger.info(f"Saving model to {MODEL_PATH}...")

    artifact = {
        "model": search.best_estimator_,
        "best_params": search.best_params_,
        "cv_best_score": search.best_score_,
        "feature_names": X_train.columns.tolist(),
        "metrics": metrics,
        "sklearn_version": __import__("sklearn").__version__
    }

    joblib.dump(artifact, MODEL_PATH)

    logger.info("Model successfully saved.")

# ==========================================================
# Main pipeline
# ==========================================================

def main():

    logger.info("===== TRAINING STARTED =====")

    X_train, X_test, y_train, y_test = load_data()

    # Set to True if your labels are ordinal and ±1 matters
    optimize_adjacent = False

    search = train_model(X_train, y_train, optimize_adjacent)

    metrics = evaluate_model(search.best_estimator_, X_test, y_test)

    save_artifacts(search, X_train, metrics)

    logger.info("===== TRAINING COMPLETED =====")

# ==========================================================

if __name__ == "__main__":
    main()

# 2026-05-06 13:40:51,306 — INFO — ===== TRAINING STARTED =====
# 2026-05-06 13:40:51,307 — INFO — Loading datasets...
# 2026-05-06 13:40:51,397 — INFO — Train shape: (12776, 48)
# 2026-05-06 13:40:51,397 — INFO — Test shape: (3194, 48)
# 2026-05-06 13:40:51,397 — INFO — Starting RandomizedSearchCV (scoring=accuracy)...
# Fitting 3 folds for each of 20 candidates, totalling 60 fits
# 2026-05-06 13:46:44,948 — INFO — Best parameters: {'subsample': 0.8, 'n_estimators': 200, 'max_depth': 4, 'learning_rate': 0.05}
# 2026-05-06 13:46:44,948 — INFO — Best CV score: 0.5625
# 2026-05-06 13:46:44,948 — INFO — Evaluating model on testset...
# 2026-05-06 13:46:45,000 — INFO — Exact accuracy: 0.5955
# 2026-05-06 13:46:45,000 — INFO — Adjacent accuracy (±1): 0.9004
# 2026-05-06 13:46:45,007 — INFO —
# Classification Report:
# precision    recall  f1-score   support

# 1       0.66      0.71      0.68       472
# 2       0.47      0.51      0.48       541
# 3       0.45      0.35      0.40       608
# 4       0.51      0.50      0.50       695
# 5       0.78      0.84      0.80       878

# accuracy                           0.60      3194
# macro avg       0.57      0.58      0.57      3194
# weighted avg       0.59      0.60      0.59      3194

# 2026-05-06 13:46:45,007 — INFO —
# Confusion Matrix:
# [[333  95  28  15   1]
# [100 274  92  59  16]
# [ 48 151 215 148  46]
# [ 16  60 123 346 150]
# [  4   9  16 115 734]]
# 2026-05-06 13:46:45,007 — INFO — Saving model to model_gb_optimise.pkl...
# 2026-05-06 13:46:45,033 — INFO — Model successfully saved.
#2026-05-06 13:46:45,033 — INFO — ===== TRAINING COMPLETED=====