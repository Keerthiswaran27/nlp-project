import json
from typing import List, Dict, Any, Tuple
import numpy as np

try:
    from sklearn.metrics import f1_score, precision_score, recall_score, confusion_matrix, accuracy_score
    from scipy.stats import spearmanr, wilcoxon
    from statsmodels.stats.contingency_tables import mcnemar
    STAT_LIBS_AVAILABLE = True
except ImportError:
    STAT_LIBS_AVAILABLE = False

class MetricCalculator:
    """
    Evaluation Metric Infrastructure for ConflictLens.
    Calculates detection, classification, severity, and policy metrics.
    """
    
    @staticmethod
    def calculate_binary_detection(y_true: List[bool], y_pred: List[bool]) -> Dict[str, float]:
        if not STAT_LIBS_AVAILABLE:
            return {"error": "scikit-learn is required for metric calculation."}
            
        precision = precision_score(y_true, y_pred, zero_division=0)
        recall = recall_score(y_true, y_pred, zero_division=0)
        f1 = f1_score(y_true, y_pred, zero_division=0)
        acc = accuracy_score(y_true, y_pred)
        
        return {
            "precision": float(precision),
            "recall": float(recall),
            "f1": float(f1),
            "accuracy": float(acc)
        }
        
    @staticmethod
    def calculate_multiclass_classification(y_true: List[str], y_pred: List[str], labels: List[str]) -> Dict[str, Any]:
        if not STAT_LIBS_AVAILABLE:
            return {"error": "scikit-learn is required for metric calculation."}
            
        macro_f1 = f1_score(y_true, y_pred, labels=labels, average='macro', zero_division=0)
        per_class_f1 = f1_score(y_true, y_pred, labels=labels, average=None, zero_division=0)
        conf_matrix = confusion_matrix(y_true, y_pred, labels=labels)
        
        return {
            "macro_f1": float(macro_f1),
            "per_class_f1": {label: float(score) for label, score in zip(labels, per_class_f1)},
            "confusion_matrix": conf_matrix.tolist(),
            "labels": labels
        }
        
    @staticmethod
    def calculate_severity_correlation(y_true_ordinal: List[int], y_pred_continuous: List[float]) -> Dict[str, float]:
        if not STAT_LIBS_AVAILABLE:
            return {"error": "scipy is required for spearman correlation."}
            
        if len(set(y_true_ordinal)) < 2:
            return {"error": "Cannot calculate correlation with constant true values."}
            
        rho, p_value = spearmanr(y_true_ordinal, y_pred_continuous)
        
        return {
            "spearman_rho": float(rho),
            "p_value": float(p_value)
        }
        
    @staticmethod
    def calculate_policy_accuracy(y_true: List[str], y_pred: List[str], labels: List[str]) -> Dict[str, Any]:
        if not STAT_LIBS_AVAILABLE:
            return {"error": "scikit-learn is required for metric calculation."}
            
        acc = accuracy_score(y_true, y_pred)
        macro_f1 = f1_score(y_true, y_pred, labels=labels, average='macro', zero_division=0)
        conf_matrix = confusion_matrix(y_true, y_pred, labels=labels)
        
        return {
            "accuracy": float(acc),
            "macro_f1": float(macro_f1),
            "confusion_matrix": conf_matrix.tolist(),
            "labels": labels
        }
