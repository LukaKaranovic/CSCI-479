import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.metrics import roc_auc_score, ConfusionMatrixDisplay, confusion_matrix

df = pd.read_excel("GermanCredit_ModelEvaluation.xlsx", sheet_name="Evaluate", skiprows=2, header=None)

df.columns = ["Row_ID", "Credit_Risk", "Model_1_Prob", "Model_2_Prob"]
df["Credit_Risk"] = df["Credit_Risk"].str.strip().str.lower()
df["Model_1_Prob"] = pd.to_numeric(df["Model_1_Prob"])
df["Model_2_Prob"] = pd.to_numeric(df["Model_2_Prob"])

# Positive class ("good") = 1, Negative class ("bad") = 0
y_true = (df["Credit_Risk"] == "good").astype(int)
threshold = 0.50

# ==========================================
# CONFUSION MATRIX RATES
# ==========================================

def print_model_metrics(name, probs, threshold=threshold):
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

    # ==========================================
    # ROC CURVE AND INDEX
    # ==========================================

    roc_index = roc_auc_score(y_true, probs)

    print(f"=== {name} (Threshold = {threshold:.2f}) ===")
    print(f"TP: {tp} | FN: {fn} | FP: {fp} | TN: {tn}")
    print(
        f"Misclassification Rate: {misclassification_rate:.4f} | Accuracy:"
        f" {accuracy:.4f}"
    )
    print(
        f"True Positive Rate: {true_positive_rate:.4f} | True Negative Rate:"
        f" {true_negative_rate:.4f}"
    )
    print(
        f"False Positive Rate: {false_positive_rate:.4f} | False Negative Rate:"
        f" {false_negative_rate:.4f}"
    )
    print(
        f"Precision: {precision:.4f} | Recall: {recall:.4f} | F1 Measure:"
        f" {f1_measure:.4f}"
    )
    print(f"ROC Index (AUC): {roc_index:.4f}\n")


print_model_metrics("Model 1: Naive Bayes (K=5)", df["Model_1_Prob"], threshold)
print_model_metrics("Model 2: Decision Tree", df["Model_2_Prob"], threshold)

# ==========================================
# CONFUSION MATRIX VISUALS
# ==========================================

for name, probs, filename in [
    ("Model 1: Naive Bayes (K=5)", df["Model_1_Prob"], "naive_bayes_cm.png"),
    ("Model 2: Decision Tree", df["Model_2_Prob"], "decision_tree_cm.png"),
]:
    y_pred = (probs >= threshold).astype(int)
    cm = confusion_matrix(y_true, y_pred, labels=[1, 0])

    disp = ConfusionMatrixDisplay(
        confusion_matrix=cm, display_labels=["good", "bad"]
    )
    fig, ax = plt.subplots(figsize=(4.5, 4))
    disp.plot(ax=ax, cmap="Blues", colorbar=False)
    ax.set_title(f"{name}\n(Threshold = {threshold:.2f})")
    plt.tight_layout()
    plt.savefig(filename, dpi=150)
    plt.close(fig)

# ==========================================
# CUSTOM PERFORMANCE METRIC -- THRESHOLD OPTIMIZATION
# ==========================================

# Minimize AvgCost(t) = (5*FP(t) + 1*FN(t)) / N
# such that TPR(t) 0.50 and TNR(t)  0.50, where:
    # t is the threshold value
    # N is the number of applicants (data objects)
    # FP(t) is the number of false positives at threshold t
    # FN(t) is the number of false negatives at threshold t.

def find_optimal_threshold(model_name, probs):
    best_t = None
    lowest_cost = float("inf")
    best_precision = -1.0

    # Test every threshold from 0.00 to 1.00 in steps of 0.01
    for t in np.arange(0.00, 1.01, 0.01):
        y_pred = (probs >= t).astype(int)

        tp = int(((y_true == 1) & (y_pred == 1)).sum())
        fn = int(((y_true == 1) & (y_pred == 0)).sum())
        fp = int(((y_true == 0) & (y_pred == 1)).sum())
        tn = int(((y_true == 0) & (y_pred == 0)).sum())

        tpr = tp / (tp + fn) 
        tnr = tn / (tn + fp)  
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        avg_cost = (5 * fp + 1 * fn) / len(y_true)

        # Check our two constraints
        if tpr >= 0.50 and tnr >= 0.50:
            # Update if we find a strictly lower cost, or a tie with higher precision
            if (avg_cost < lowest_cost) or (avg_cost == lowest_cost and precision > best_precision):
                lowest_cost = avg_cost
                best_precision = precision
                best_t = round(float(t), 2)
                best_rates = (tpr, tnr, precision)

    print(f"{model_name} -> Optimal Threshold: {best_t:.2f}")
    print(
        f"Lowest Average Cost: {lowest_cost:.3f} (Total Cost:"
        f" {int(round(lowest_cost * len(y_true)))})"
    )

    print(
        f"TPR (Sensitivity/Recall): {best_rates[0]:.4f} | TNR (Specificity): {best_rates[1]:.4f} |"
        f" Precision: {best_rates[2]:.4f}\n"
    )

    return best_t

optimal_threshold_1 = find_optimal_threshold("Model 1: Naive Bayes (K=5)", df["Model_1_Prob"])
optimal_threshold_2 = find_optimal_threshold("Model 2: Decision Tree", df["Model_2_Prob"])

# Find model evaluation metrics with new optimal thresholds
print_model_metrics("Model 1: Naive Bayes (K=5)", df["Model_1_Prob"], optimal_threshold_1)
print_model_metrics("Model 2: Decision Tree", df["Model_2_Prob"], optimal_threshold_2)
