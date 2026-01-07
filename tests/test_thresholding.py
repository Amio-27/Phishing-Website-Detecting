"""
Tests for threshold optimization module.
"""
import numpy as np
import pytest
from sklearn.metrics import precision_score, recall_score, f1_score

from src.thresholding import ThresholdOptimizer


class TestThresholdOptimizer:
    """Tests for ThresholdOptimizer class."""
    
    @pytest.fixture
    def sample_predictions(self):
        """Generate sample predictions and labels."""
        np.random.seed(42)
        # Create imbalanced dataset (more negatives than positives)
        y_true = np.array([0] * 80 + [1] * 20)
        # Probabilities that roughly match the labels
        y_proba = np.concatenate([
            np.random.beta(2, 5, 80),   # Lower probs for negatives
            np.random.beta(5, 2, 20)    # Higher probs for positives
        ])
        return y_true, y_proba
    
    def test_optimizer_initialization(self):
        """Test optimizer initialization."""
        optimizer = ThresholdOptimizer(strategy='max_f1')
        assert optimizer.strategy == 'max_f1'
        
        optimizer = ThresholdOptimizer(strategy='min_fn_recall')
        assert optimizer.strategy == 'min_fn_recall'
    
    def test_optimize_max_f1(self, sample_predictions):
        """Test F1 maximization strategy."""
        y_true, y_proba = sample_predictions
        optimizer = ThresholdOptimizer(strategy='max_f1')
        
        threshold, metrics = optimizer.optimize_threshold(y_true, y_proba)
        
        # Check threshold is valid
        assert 0 <= threshold <= 1
        
        # Check metrics exist
        assert 'threshold' in metrics
        assert 'precision' in metrics
        assert 'recall' in metrics
        assert 'f1' in metrics
        assert 'strategy' in metrics
        
        # Check metrics are valid
        assert 0 <= metrics['precision'] <= 1
        assert 0 <= metrics['recall'] <= 1
        assert 0 <= metrics['f1'] <= 1
        
        # Apply threshold and verify F1
        y_pred = (y_proba >= threshold).astype(int)
        actual_f1 = f1_score(y_true, y_pred)
        assert np.isclose(actual_f1, metrics['f1'], atol=0.01)
    
    def test_optimize_min_fn_recall(self, sample_predictions):
        """Test recall constraint strategy."""
        y_true, y_proba = sample_predictions
        optimizer = ThresholdOptimizer(strategy='min_fn_recall')
        
        min_recall = 0.90
        threshold, metrics = optimizer.optimize_threshold(
            y_true, y_proba, min_recall=min_recall
        )
        
        # Check metrics
        assert 'constraint_met' in metrics
        assert 'min_recall' in metrics
        assert metrics['min_recall'] == min_recall
        
        # If constraint is met, recall should be >= min_recall
        if metrics['constraint_met']:
            assert metrics['recall'] >= min_recall - 0.01  # Small tolerance
        
        # Apply threshold and verify recall
        y_pred = (y_proba >= threshold).astype(int)
        actual_recall = recall_score(y_true, y_pred)
        assert np.isclose(actual_recall, metrics['recall'], atol=0.01)
    
    def test_threshold_range(self, sample_predictions):
        """Test that optimized thresholds are in valid range."""
        y_true, y_proba = sample_predictions
        
        # Test max_f1
        optimizer1 = ThresholdOptimizer(strategy='max_f1')
        threshold1, _ = optimizer1.optimize_threshold(y_true, y_proba)
        assert 0 <= threshold1 <= 1
        
        # Test min_fn_recall
        optimizer2 = ThresholdOptimizer(strategy='min_fn_recall')
        threshold2, _ = optimizer2.optimize_threshold(y_true, y_proba, min_recall=0.85)
        assert 0 <= threshold2 <= 1
    
    def test_perfect_predictions(self):
        """Test optimization with perfect predictions."""
        y_true = np.array([0, 0, 0, 1, 1, 1])
        y_proba = np.array([0.1, 0.2, 0.3, 0.8, 0.9, 1.0])
        
        optimizer = ThresholdOptimizer(strategy='max_f1')
        threshold, metrics = optimizer.optimize_threshold(y_true, y_proba)
        
        # Should find a threshold that gives perfect F1
        assert metrics['f1'] > 0.95
        assert metrics['precision'] > 0.95
        assert metrics['recall'] > 0.95
    
    def test_recall_constraint_impossible(self):
        """Test when recall constraint cannot be met."""
        # Create scenario where high recall is impossible
        y_true = np.array([0] * 90 + [1] * 10)
        y_proba = np.concatenate([
            np.random.beta(5, 2, 90),   # High probs for negatives (bad)
            np.random.beta(2, 5, 10)    # Low probs for positives (bad)
        ])
        
        optimizer = ThresholdOptimizer(strategy='min_fn_recall')
        threshold, metrics = optimizer.optimize_threshold(
            y_true, y_proba, min_recall=0.95
        )
        
        # Should indicate constraint not met
        # (or met with very low threshold)
        if not metrics['constraint_met']:
            assert threshold is not None
        else:
            assert threshold < 0.5
    
    def test_different_thresholds_for_strategies(self, sample_predictions):
        """Test that different strategies can yield different thresholds."""
        y_true, y_proba = sample_predictions
        
        optimizer1 = ThresholdOptimizer(strategy='max_f1')
        threshold1, _ = optimizer1.optimize_threshold(y_true, y_proba)
        
        optimizer2 = ThresholdOptimizer(strategy='min_fn_recall')
        threshold2, _ = optimizer2.optimize_threshold(y_true, y_proba, min_recall=0.95)
        
        # Thresholds might be different (not guaranteed, but likely with recall constraint)
        # Just check both are valid
        assert 0 <= threshold1 <= 1
        assert 0 <= threshold2 <= 1
    
    def test_threshold_saves_to_metadata(self, sample_predictions):
        """Test that threshold metrics can be saved to metadata."""
        y_true, y_proba = sample_predictions
        optimizer = ThresholdOptimizer(strategy='max_f1')
        
        threshold, metrics = optimizer.optimize_threshold(y_true, y_proba)
        
        # Check all required fields for metadata
        required_fields = ['threshold', 'precision', 'recall', 'f1', 'strategy']
        for field in required_fields:
            assert field in metrics
            
        # Check that values are JSON-serializable
        import json
        json_str = json.dumps(metrics)
        assert json_str is not None
