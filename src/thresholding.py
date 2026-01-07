"""
Threshold optimization for phishing detection.
Selects optimal decision threshold based on validation metrics.
"""
import logging
from typing import Dict, Optional, Tuple
import numpy as np
from sklearn.metrics import precision_recall_curve, f1_score, recall_score, precision_score

logger = logging.getLogger(__name__)


class ThresholdOptimizer:
    """
    Optimize decision threshold for binary classification.
    Supports multiple optimization strategies.
    """
    
    def __init__(self, strategy: str = 'max_f1'):
        """
        Initialize threshold optimizer.
        
        Args:
            strategy: Optimization strategy
                - 'max_f1': Maximize F1 score
                - 'min_fn_recall': Minimize false negatives with recall constraint
        """
        if strategy not in ['max_f1', 'min_fn_recall']:
            raise ValueError("Strategy must be 'max_f1' or 'min_fn_recall'")
        
        self.strategy = strategy
        self.optimal_threshold = 0.5
        self.threshold_metrics = {}
    
    def optimize_threshold(
        self,
        y_true: np.ndarray,
        y_pred_proba: np.ndarray,
        min_recall: float = 0.95
    ) -> Tuple[float, Dict]:
        """
        Find optimal threshold based on strategy.
        
        Args:
            y_true: True labels
            y_pred_proba: Predicted probabilities
            min_recall: Minimum recall constraint (for min_fn_recall strategy)
            
        Returns:
            Tuple of (optimal_threshold, metrics_dict)
        """
        logger.info(f"Optimizing threshold using {self.strategy} strategy...")
        
        if self.strategy == 'max_f1':
            threshold, metrics = self._optimize_max_f1(y_true, y_pred_proba)
        else:  # min_fn_recall
            threshold, metrics = self._optimize_min_fn_recall(
                y_true, y_pred_proba, min_recall
            )
        
        self.optimal_threshold = threshold
        self.threshold_metrics = metrics
        
        logger.info(f"Optimal threshold: {threshold:.4f}")
        logger.info(f"Metrics at optimal threshold:")
        logger.info(f"  Precision: {metrics['precision']:.4f}")
        logger.info(f"  Recall: {metrics['recall']:.4f}")
        logger.info(f"  F1: {metrics['f1']:.4f}")
        
        return threshold, metrics
    
    def _optimize_max_f1(
        self,
        y_true: np.ndarray,
        y_pred_proba: np.ndarray
    ) -> Tuple[float, Dict]:
        """
        Find threshold that maximizes F1 score.
        
        Args:
            y_true: True labels
            y_pred_proba: Predicted probabilities
            
        Returns:
            Tuple of (best_threshold, metrics)
        """
        # Get precision-recall curve
        precision, recall, thresholds = precision_recall_curve(y_true, y_pred_proba)
        
        # Compute F1 for each threshold
        f1_scores = 2 * (precision * recall) / (precision + recall + 1e-10)
        
        # Find best threshold
        best_idx = np.argmax(f1_scores)
        best_threshold = thresholds[best_idx] if best_idx < len(thresholds) else thresholds[-1]
        
        # Compute metrics at best threshold
        y_pred = (y_pred_proba >= best_threshold).astype(int)
        
        metrics = {
            'strategy': 'max_f1',
            'threshold': float(best_threshold),
            'precision': float(precision_score(y_true, y_pred, zero_division=0)),
            'recall': float(recall_score(y_true, y_pred, zero_division=0)),
            'f1': float(f1_score(y_true, y_pred, zero_division=0)),
            'num_samples': len(y_true)
        }
        
        return best_threshold, metrics
    
    def _optimize_min_fn_recall(
        self,
        y_true: np.ndarray,
        y_pred_proba: np.ndarray,
        min_recall: float
    ) -> Tuple[float, Dict]:
        """
        Find threshold that minimizes false negatives while maintaining recall constraint.
        
        Args:
            y_true: True labels
            y_pred_proba: Predicted probabilities
            min_recall: Minimum required recall
            
        Returns:
            Tuple of (best_threshold, metrics)
        """
        # Get precision-recall curve
        precision, recall, thresholds = precision_recall_curve(y_true, y_pred_proba)
        
        # Find thresholds that meet recall constraint
        valid_indices = np.where(recall >= min_recall)[0]
        
        if len(valid_indices) == 0:
            logger.warning(f"No threshold achieves recall >= {min_recall}, using lowest threshold")
            best_threshold = thresholds[0] if len(thresholds) > 0 else 0.0
        else:
            # Among valid thresholds, pick one with best precision (minimize FP)
            best_valid_idx = valid_indices[np.argmax(precision[valid_indices])]
            best_threshold = thresholds[best_valid_idx] if best_valid_idx < len(thresholds) else thresholds[-1]
        
        # Compute metrics at best threshold
        y_pred = (y_pred_proba >= best_threshold).astype(int)
        
        metrics = {
            'strategy': 'min_fn_recall',
            'threshold': float(best_threshold),
            'min_recall_constraint': float(min_recall),
            'precision': float(precision_score(y_true, y_pred, zero_division=0)),
            'recall': float(recall_score(y_true, y_pred, zero_division=0)),
            'f1': float(f1_score(y_true, y_pred, zero_division=0)),
            'num_samples': len(y_true),
            'constraint_met': float(recall_score(y_true, y_pred, zero_division=0)) >= min_recall
        }
        
        return best_threshold, metrics
    
    def evaluate_threshold(
        self,
        y_true: np.ndarray,
        y_pred_proba: np.ndarray,
        threshold: float
    ) -> Dict:
        """
        Evaluate metrics at a specific threshold.
        
        Args:
            y_true: True labels
            y_pred_proba: Predicted probabilities
            threshold: Threshold to evaluate
            
        Returns:
            Dictionary of metrics
        """
        y_pred = (y_pred_proba >= threshold).astype(int)
        
        return {
            'threshold': float(threshold),
            'precision': float(precision_score(y_true, y_pred, zero_division=0)),
            'recall': float(recall_score(y_true, y_pred, zero_division=0)),
            'f1': float(f1_score(y_true, y_pred, zero_division=0)),
            'num_samples': len(y_true)
        }
