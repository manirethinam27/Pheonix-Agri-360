import numpy as np
from typing import List, Dict, Tuple, Optional
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, roc_curve, auc,
)
from sklearn.preprocessing import LabelBinarizer


class MetricsCalculator:
    @staticmethod
    def classification_metrics(
        y_true: List[str],
        y_pred: List[str],
        y_proba: Optional[List[List[float]]] = None,
        classes: Optional[List[str]] = None,
    ) -> Dict:
        labels = sorted(set(y_true + y_pred))
        if classes is None:
            classes = labels

        y_true_idx = [labels.index(v) if v in labels else 0 for v in y_true]
        y_pred_idx = [labels.index(v) if v in labels else 0 for v in y_pred]

        cm = confusion_matrix(y_true_idx, y_pred_idx, labels=range(len(labels)))
        accuracy = accuracy_score(y_true_idx, y_pred_idx)

        precision = precision_score(y_true_idx, y_pred_idx, average="weighted", zero_division=0)
        recall = recall_score(y_true_idx, y_pred_idx, average="weighted", zero_division=0)
        f1 = f1_score(y_true_idx, y_pred_idx, average="weighted", zero_division=0)

        precision_per_class = precision_score(y_true_idx, y_pred_idx, average=None, zero_division=0, labels=range(len(labels)))
        recall_per_class = recall_score(y_true_idx, y_pred_idx, average=None, zero_division=0, labels=range(len(labels)))
        f1_per_class = f1_score(y_true_idx, y_pred_idx, average=None, zero_division=0, labels=range(len(labels)))

        roc_data = None
        if y_proba is not None and len(y_proba) > 0 and len(y_proba[0]) > 1:
            try:
                lb = LabelBinarizer()
                y_true_bin = lb.fit_transform(y_true_idx)
                if y_true_bin.ndim == 1:
                    y_true_bin = np.eye(len(labels))[y_true_idx]
                n_classes = min(len(labels), y_true_bin.shape[1])
                y_proba_arr = np.array(y_proba)

                fpr_list = []
                tpr_list = []
                roc_auc_list = []
                for i in range(n_classes):
                    if y_true_bin.shape[1] > i and y_proba_arr.shape[1] > i:
                        fpr, tpr, _ = roc_curve(y_true_bin[:, i], y_proba_arr[:, i])
                        fpr_list.append(fpr.tolist())
                        tpr_list.append(tpr.tolist())
                        roc_auc_list.append(float(auc(fpr, tpr)))

                roc_data = {
                    "fpr": fpr_list,
                    "tpr": tpr_list,
                    "auc": roc_auc_list,
                }
            except Exception:
                roc_data = None

        return {
            "confusion_matrix": cm.tolist(),
            "labels": labels,
            "accuracy": float(accuracy),
            "precision": float(precision),
            "recall": float(recall),
            "f1": float(f1),
            "precision_per_class": [float(v) for v in precision_per_class],
            "recall_per_class": [float(v) for v in recall_per_class],
            "f1_per_class": [float(v) for v in f1_per_class],
            "roc": roc_data,
        }

    @staticmethod
    def advisory_metrics(
        advisory_alerts: List[bool],
        stress_truth: List[bool],
    ) -> Dict:
        if len(advisory_alerts) != len(stress_truth):
            raise ValueError("Length mismatch between advisory and truth")

        tp = sum(1 for a, s in zip(advisory_alerts, stress_truth) if a and s)
        fp = sum(1 for a, s in zip(advisory_alerts, stress_truth) if a and not s)
        fn = sum(1 for a, s in zip(advisory_alerts, stress_truth) if not a and s)
        tn = sum(1 for a, s in zip(advisory_alerts, stress_truth) if not a and not s)

        precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0.0
        accuracy = (tp + tn) / len(advisory_alerts) if len(advisory_alerts) > 0 else 0.0

        return {
            "true_positives": tp,
            "false_positives": fp,
            "false_negatives": fn,
            "true_negatives": tn,
            "false_alarms": fp,
            "miss_rate": fn / (fn + tp) if (fn + tp) > 0 else 0.0,
            "precision": float(precision),
            "recall": float(recall),
            "f1": float(f1),
            "accuracy": float(accuracy),
        }
