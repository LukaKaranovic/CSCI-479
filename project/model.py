"""
Wildfire Ignition Prediction Pipeline
-------------------------------------
Author: Luka Karanovic
Course: CSCI 479
Date: December 6, 2026

This file carries out three main processes of my CSCI 479 final project:

1. Data Preprocessing: Load the ABT, drop missing rows, temporal split (2014-2019 / 2020-2021 / 2022-2025)
2. Model Building: Train RandomForestClassifier and tune max_depth on validation ROC Index (AUC)
3. Model Evaluation: Evaluate on unseen 2022-2025 test set using confusion matrix rates,
   ROC Index, ROC curve, and feature importances.
"""

import pandas as pd
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    roc_auc_score,
    ConfusionMatrixDisplay,
    confusion_matrix
)

# Adapted from assignment 5.
def print_model_metrics(name, y_true, probs, threshold=0.50):
    """Print confusion matrix counts, rates, F1 measure, and ROC Index (AUC)."""
    y_pred = (probs >= threshold).astype(int)

    tp = int(((y_true == 1) & (y_pred == 1)).sum())
    fn = int(((y_true == 1) & (y_pred == 0)).sum())
    fp = int(((y_true == 0) & (y_pred == 1)).sum())
    tn = int(((y_true == 0) & (y_pred == 0)).sum())
    total = tp + tn + fp + fn

    misclassification_rate = (fp + fn) / total
    accuracy = 1.0 - misclassification_rate

    true_positive_rate = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    true_negative_rate = tn / (tn + fp) if (tn + fp) > 0 else 0.0
    false_positive_rate = fp / (tn + fp) if (tn + fp) > 0 else 0.0
    false_negative_rate = fn / (tp + fn) if (tp + fn) > 0 else 0.0
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1_measure = (
        (2 * precision * recall / (precision + recall))
        if (precision + recall) > 0
        else 0.0
    )
    roc_index = roc_auc_score(y_true, probs)

    print(f"=== {name} (Threshold = {threshold:.2f}) ===")
    print(f"TP: {tp} | FN: {fn} | FP: {fp} | TN: {tn}")
    print(f"Misclassification Rate: {misclassification_rate:.4f} | Accuracy: {accuracy:.4f}")
    print(f"True Positive Rate: {true_positive_rate:.4f} | True Negative Rate: {true_negative_rate:.4f}")
    print(f"False Positive Rate: {false_positive_rate:.4f} | False Negative Rate: {false_negative_rate:.4f}")
    print(f"Precision: {precision:.4f} | Recall: {recall:.4f} | F1 Measure: {f1_measure:.4f}")
    print(f"ROC Index (AUC): {roc_index:.4f}\n")


if __name__ == "__main__":
    # ============================================================================
    # 1. DATA PRE-PROCESSING
    # ============================================================================
    # Load the ABT
    df = pd.read_csv("us_wildfire_abt.csv")

    # Drop the 343 rows with missing weather values
    df = df.dropna().reset_index(drop=True)

    # Temporal ~70 / 15 / 15 split by year
    df["year"] = pd.to_datetime(df["datetime"]).dt.year
    train_df = df[df["year"] <= 2019]
    val_df   = df[(df["year"] >= 2020) & (df["year"] <= 2021)]
    test_df  = df[df["year"] >= 2022]

    # Drop non-weather columns (sample_id, datetime, year, latitude, longitude) and target
    cols_to_drop = ["sample_id", "datetime", "year", "latitude", "longitude", "Wildfire"]

    # Form training, validation, and testing datasets
    X_train, y_train = train_df.drop(columns=cols_to_drop), train_df["Wildfire"]
    X_val, y_val     = val_df.drop(columns=cols_to_drop),   val_df["Wildfire"]
    X_test, y_test   = test_df.drop(columns=cols_to_drop),  test_df["Wildfire"]

    print(f"Train (2014-2019): {len(X_train):,} rows ({y_train.mean()*100:.2f}% wildfire)")
    print(f"Val   (2020-2021): {len(X_val):,} rows ({y_val.mean()*100:.2f}% wildfire)")
    print(f"Test  (2022-2025): {len(X_test):,} rows ({y_test.mean()*100:.2f}% wildfire)")


    # ============================================================================
    # 2. MODEL BUILDING & TUNING
    # ============================================================================
    best_depth = None
    best_val_auc = 0.0
    best_model = None

    # Check tree depths of 10, 15, 20, and None (unlimited) to find the best validation ROC Index
    for depth in [10, 15, 20, None]:
        rf = RandomForestClassifier(
            n_estimators=200,
            max_depth=depth,
            min_samples_leaf=5,
            class_weight="balanced",
            n_jobs=-1,
            random_state=42,
        )
        rf.fit(X_train, y_train)

        val_probs = rf.predict_proba(X_val)[:, 1]
        val_roc_score = roc_auc_score(y_val, val_probs)
        print(f"max_depth={str(depth):<4} -> Validation ROC Index (AUC): {val_roc_score:.4f}")

        if val_roc_score > best_val_auc:
            best_val_auc = val_roc_score
            best_depth = depth
            best_model = rf

    print(f"\nSelected best model: max_depth={best_depth} (Validation ROC Index: {best_val_auc:.4f})\n")

    # ==========================================
    # 3. MODEL EVALUATION 
    # ==========================================

    test_probs = best_model.predict_proba(X_test)[:, 1]
    # Standard threshold of 0.5 (which is more likely?)
    threshold = 0.50

    # Print confusion matrix counts, rates, F1 measure, and ROC Index for the 2022-2025 test set
    print_model_metrics("Random Forest (2022-2025 Test Set)", y_test, test_probs, threshold)

    # Confusion Matrix Visual
    y_pred = (test_probs >= threshold).astype(int)
    cm = confusion_matrix(y_test, y_pred, labels=[1, 0])
    disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=["Wildfire (1)", "No Fire (0)"])
    fig, ax = plt.subplots(figsize=(4.5, 4))
    disp.plot(ax=ax, cmap="Blues", colorbar=False)
    ax.set_title(f"Random Forest Test Confusion Matrix\n(Threshold = {threshold:.2f})")
    plt.tight_layout()
    plt.savefig("rf_confusion_matrix.png", dpi=150)
    plt.close(fig)


    # Feature Importance Visual
    importances = pd.Series(best_model.feature_importances_, index=X_train.columns).sort_values(ascending=True)
    fig, ax = plt.subplots(figsize=(7, 6))
    importances.plot(kind="barh", ax=ax, color="#d95f02")
    ax.set_xlabel("Feature Importance")
    ax.set_title("Random Forest Feature Importances")
    plt.tight_layout()
    plt.savefig("rf_feature_importance.png", dpi=150)
    plt.close(fig)

    print("Top 10 Most Important Features:")
    print(importances.sort_values(ascending=False).head(10))
