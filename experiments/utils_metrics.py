"""
Metrics and evaluation utilities for experiments.
Provides performance metrics computation and bootstrap confidence intervals.
"""
import numpy as np
from typing import Dict, Tuple, Callable, Optional
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, confusion_matrix
)


def compute_metrics(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    y_proba: Optional[np.ndarray] = None
) -> Dict[str, float]:
    """
    Compute standard classification metrics.
    
    Args:
        y_true: True labels (binary)
        y_pred: Predicted labels (binary)
        y_proba: Predicted probabilities for positive class (optional, for ROC-AUC)
    
    Returns:
        Dictionary of metrics: accuracy, precision, recall, f1, roc_auc (if proba provided)
    """
    metrics = {
        'accuracy': accuracy_score(y_true, y_pred),
        'precision': precision_score(y_true, y_pred, zero_division=0),
        'recall': recall_score(y_true, y_pred, zero_division=0),
        'f1': f1_score(y_true, y_pred, zero_division=0),
    }
    
    if y_proba is not None:
        try:
            metrics['roc_auc'] = roc_auc_score(y_true, y_proba)
        except ValueError:
            # If only one class present in y_true
            metrics['roc_auc'] = 0.0
    
    return metrics


def confusion_dict(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, int]:
    """
    Compute confusion matrix components.
    
    Args:
        y_true: True labels (binary)
        y_pred: Predicted labels (binary)
    
    Returns:
        Dictionary with tp, tn, fp, fn counts
    """
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()
    return {
        'tp': int(tp),
        'tn': int(tn),
        'fp': int(fp),
        'fn': int(fn)
    }


def bootstrap_ci(
    metric_fn: Callable,
    y_true: np.ndarray,
    y_pred_or_proba: np.ndarray,
    n: int = 1000,
    alpha: float = 0.05,
    seed: int = 42
) -> Tuple[float, float, float]:
    """
    Calculate bootstrap confidence interval for a metric.
    
    Args:
        metric_fn: Function that takes (y_true, y_pred_or_proba) and returns a scalar metric
        y_true: True labels
        y_pred_or_proba: Predictions or probabilities
        n: Number of bootstrap samples
        alpha: Significance level (default 0.05 for 95% CI)
        seed: Random seed for reproducibility
    
    Returns:
        Tuple of (mean_metric, lower_bound, upper_bound)
    """
    rng = np.random.RandomState(seed)
    n_samples = len(y_true)
    bootstrap_scores = np.zeros(n)
    
    for i in range(n):
        # Resample with replacement
        indices = rng.randint(0, n_samples, n_samples)
        y_true_boot = y_true[indices]
        y_pred_boot = y_pred_or_proba[indices]
        
        try:
            bootstrap_scores[i] = metric_fn(y_true_boot, y_pred_boot)
        except Exception:
            # Handle cases where metric cannot be computed (e.g., only one class)
            bootstrap_scores[i] = np.nan
    
    # Remove NaN values
    bootstrap_scores = bootstrap_scores[~np.isnan(bootstrap_scores)]
    
    if len(bootstrap_scores) == 0:
        return (0.0, 0.0, 0.0)
    
    # Compute percentiles
    lower_percentile = (alpha / 2) * 100
    upper_percentile = (1 - alpha / 2) * 100
    
    mean_val = float(np.mean(bootstrap_scores))
    lower_bound = float(np.percentile(bootstrap_scores, lower_percentile))
    upper_bound = float(np.percentile(bootstrap_scores, upper_percentile))
    
    return (mean_val, lower_bound, upper_bound)


def bootstrap_f1(y_true: np.ndarray, y_pred: np.ndarray, **kwargs) -> Tuple[float, float, float]:
    """Convenience function for F1 bootstrap CI."""
    return bootstrap_ci(f1_score, y_true, y_pred, **kwargs)


def bootstrap_roc_auc(y_true: np.ndarray, y_proba: np.ndarray, **kwargs) -> Tuple[float, float, float]:
    """Convenience function for ROC-AUC bootstrap CI."""
    return bootstrap_ci(roc_auc_score, y_true, y_proba, **kwargs)
