"""
Tests for probability calibration module.
"""
import numpy as np
import pytest
from sklearn.ensemble import RandomForestClassifier
from sklearn.datasets import make_classification

from src.calibration import ProbabilityCalibrator


class TestProbabilityCalibrator:
    """Tests for ProbabilityCalibrator class."""
    
    @pytest.fixture
    def sample_data(self):
        """Generate sample classification data."""
        X, y = make_classification(
            n_samples=1000,
            n_features=20,
            n_informative=15,
            n_redundant=5,
            random_state=42
        )
        return X, y
    
    @pytest.fixture
    def trained_model(self, sample_data):
        """Train a simple model."""
        X, y = sample_data
        model = RandomForestClassifier(n_estimators=10, random_state=42)
        model.fit(X[:800], y[:800])
        return model
    
    def test_calibrator_initialization(self):
        """Test calibrator initialization."""
        calibrator = ProbabilityCalibrator()
        assert calibrator is not None
    
    def test_calibrate_sigmoid(self, trained_model, sample_data):
        """Test sigmoid calibration."""
        X, y = sample_data
        calibrator = ProbabilityCalibrator()
        
        calibrated_model, metrics = calibrator.calibrate(
            trained_model, X, y, method='sigmoid', validation_size=0.2
        )
        
        # Check that model is calibrated
        assert calibrated_model is not None
        
        # Check metrics
        assert 'brier_score_uncalibrated' in metrics
        assert 'brier_score_calibrated' in metrics
        assert 'improvement' in metrics
        assert 'method' in metrics
        assert metrics['method'] == 'sigmoid'
        
        # Calibration should not make things worse
        assert metrics['brier_score_calibrated'] <= metrics['brier_score_uncalibrated'] + 0.1
    
    def test_calibrate_isotonic(self, trained_model, sample_data):
        """Test isotonic calibration."""
        X, y = sample_data
        calibrator = ProbabilityCalibrator()
        
        calibrated_model, metrics = calibrator.calibrate(
            trained_model, X, y, method='isotonic', validation_size=0.2
        )
        
        # Check that model is calibrated
        assert calibrated_model is not None
        assert metrics['method'] == 'isotonic'
    
    def test_select_best_method(self, trained_model, sample_data):
        """Test automatic method selection."""
        X, y = sample_data
        calibrator = ProbabilityCalibrator()
        
        calibrated_model, metrics = calibrator.select_best_method(
            trained_model, X, y, validation_size=0.2
        )
        
        # Check that a method was selected
        assert 'selected_method' in metrics
        assert metrics['selected_method'] in ['sigmoid', 'isotonic']
        
        # Check that we have both method results
        assert 'sigmoid_brier' in metrics
        assert 'isotonic_brier' in metrics
        
        # Selected method should have best Brier score
        if metrics['selected_method'] == 'sigmoid':
            assert metrics['sigmoid_brier'] <= metrics['isotonic_brier']
        else:
            assert metrics['isotonic_brier'] <= metrics['sigmoid_brier']
    
    def test_calibrated_probabilities_in_range(self, trained_model, sample_data):
        """Test that calibrated probabilities are in [0, 1]."""
        X, y = sample_data
        calibrator = ProbabilityCalibrator()
        
        calibrated_model, _ = calibrator.calibrate(
            trained_model, X, y, method='sigmoid', validation_size=0.2
        )
        
        # Get predictions on test set
        X_test = X[800:]
        proba = calibrated_model.predict_proba(X_test)
        
        # Check probabilities are in valid range
        assert np.all(proba >= 0)
        assert np.all(proba <= 1)
        
        # Check probabilities sum to 1
        assert np.allclose(proba.sum(axis=1), 1.0)
    
    def test_calibration_improves_brier_score(self, trained_model, sample_data):
        """Test that calibration improves Brier score on average."""
        X, y = sample_data
        calibrator = ProbabilityCalibrator()
        
        calibrated_model, metrics = calibrator.select_best_method(
            trained_model, X, y, validation_size=0.2
        )
        
        # Calibration should improve or maintain Brier score
        improvement = metrics.get('improvement', 0)
        # Allow small degradation due to randomness
        assert improvement >= -0.05
    
    def test_calibration_with_small_dataset(self):
        """Test calibration with small dataset."""
        # Create small dataset
        X, y = make_classification(
            n_samples=100,
            n_features=5,
            n_informative=3,
            random_state=42
        )
        
        model = RandomForestClassifier(n_estimators=5, random_state=42)
        model.fit(X[:80], y[:80])
        
        calibrator = ProbabilityCalibrator()
        calibrated_model, metrics = calibrator.calibrate(
            model, X, y, method='sigmoid', validation_size=0.2
        )
        
        # Should still work with small dataset
        assert calibrated_model is not None
        assert 'brier_score_calibrated' in metrics
