
import pytest
import numpy as np
import pandas as pd
from pathlib import Path

# Import experiment utilities
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from experiments.utils_metrics import compute_metrics, confusion_dict, bootstrap_ci
from experiments.robustness import generate_url_variants
from src.domain_utils import extract_registrable_domain, check_domain_overlap


class TestDomainSplit:
    """Tests for domain-disjoint splitting."""
    
    def test_domain_overlap_detection(self):
        """Test that domain overlap detection works correctly."""
        # Create test URLs with known domains
        train_urls = [
            'http://example.com/page1',
            'http://test.org/page2',
            'http://www.example.com/page3',
        ]
        
        holdout_urls = [
            'http://another.com/page1',
            'http://different.org/page2',
        ]
        
        # Check overlap (should be 0)
        overlap, count = check_domain_overlap(train_urls, holdout_urls)
        assert count == 0, f"Expected no overlap, but found {count}"
    
    def test_domain_overlap_detection_with_overlap(self):
        """Test that domain overlap is correctly identified."""
        train_urls = [
            'http://example.com/page1',
            'http://test.org/page2',
        ]
        
        holdout_urls = [
            'http://example.com/different',  # Same domain as train
            'http://another.com/page',
        ]
        
        # Check overlap (should be 1)
        overlap, count = check_domain_overlap(train_urls, holdout_urls)
        assert count > 0, "Expected overlap but found none"
        assert 'example.com' in overlap


class TestBootstrapCI:
    """Tests for bootstrap confidence intervals."""
    
    def test_bootstrap_ci_deterministic(self):
        """Test that bootstrap CI is deterministic with fixed seed."""
        np.random.seed(42)
        
        # Generate synthetic data
        y_true = np.array([0, 0, 1, 1, 0, 1, 1, 0, 1, 0] * 10)
        y_pred = np.array([0, 0, 1, 1, 0, 1, 0, 0, 1, 1] * 10)
        
        # Compute bootstrap CI twice with same seed
        from sklearn.metrics import f1_score
        mean1, lo1, hi1 = bootstrap_ci(f1_score, y_true, y_pred, n=100, seed=42)
        mean2, lo2, hi2 = bootstrap_ci(f1_score, y_true, y_pred, n=100, seed=42)
        
        # Should be identical
        assert mean1 == mean2
        assert lo1 == lo2
        assert hi1 == hi2
    
    def test_bootstrap_ci_bounds_valid(self):
        """Test that bootstrap CI bounds are valid."""
        np.random.seed(42)
        
        y_true = np.array([0, 0, 1, 1, 0, 1, 1, 0, 1, 0] * 10)
        y_pred = np.array([0, 0, 1, 1, 0, 1, 0, 0, 1, 1] * 10)
        
        from sklearn.metrics import f1_score
        mean, lo, hi = bootstrap_ci(f1_score, y_true, y_pred, n=100, seed=42)
        
        # Lower bound should be less than mean, mean less than upper
        assert lo <= mean <= hi, f"Invalid bounds: lo={lo}, mean={mean}, hi={hi}"
        
        # All should be in valid range [0, 1] for F1
        assert 0 <= lo <= 1
        assert 0 <= mean <= 1
        assert 0 <= hi <= 1


class TestRobustnessVariants:
    """Tests for robustness URL variant generation."""
    
    def test_variant_generation_produces_variants(self):
        """Test that variant generation produces at least one variant."""
        url = 'http://example.com/path?query=1'
        
        variants = generate_url_variants(url)
        
        # Should have original + at least one variant
        assert len(variants) >= 1
        assert url in variants
    
    def test_variant_generation_scheme_toggle(self):
        """Test that scheme toggling works."""
        url = 'http://example.com/path'
        
        variants = generate_url_variants(url)
        
        # Should include https variant
        assert any('https://' in v for v in variants)
    
    def test_variant_generation_www_toggle(self):
        """Test that www toggling works."""
        url_without = 'http://example.com/path'
        url_with = 'http://www.example.com/path'
        
        variants_without = generate_url_variants(url_without)
        variants_with = generate_url_variants(url_with)
        
        # Without www should produce with www
        assert any('www.' in v for v in variants_without)
        
        # With www should produce without www
        assert any(v == 'http://example.com/path' for v in variants_with)
    
    def test_variant_generation_preserves_validity(self):
        """Test that generated variants are valid URLs."""
        url = 'http://example.com/path?a=1&b=2'
        
        variants = generate_url_variants(url)
        
        # All variants should be parseable
        from urllib.parse import urlparse
        for variant in variants:
            parsed = urlparse(variant)
            assert parsed.scheme in ['http', 'https']
            assert parsed.netloc != ''


class TestMetrics:
    """Tests for metrics computation."""
    
    def test_compute_metrics_perfect_prediction(self):
        """Test metrics computation with perfect predictions."""
        y_true = np.array([0, 1, 0, 1, 0, 1])
        y_pred = np.array([0, 1, 0, 1, 0, 1])
        y_proba = np.array([0.1, 0.9, 0.2, 0.8, 0.1, 0.9])
        
        metrics = compute_metrics(y_true, y_pred, y_proba)
        
        assert metrics['accuracy'] == 1.0
        assert metrics['precision'] == 1.0
        assert metrics['recall'] == 1.0
        assert metrics['f1'] == 1.0
        assert metrics['roc_auc'] == 1.0
    
    def test_confusion_dict_correct(self):
        """Test confusion matrix dictionary computation."""
        y_true = np.array([0, 0, 1, 1])
        y_pred = np.array([0, 1, 1, 1])
        
        conf = confusion_dict(y_true, y_pred)
        
        assert conf['tn'] == 1  # Correctly predicted 0
        assert conf['fp'] == 1  # Incorrectly predicted 1
        assert conf['tp'] == 2  # Correctly predicted 1
        assert conf['fn'] == 0  # Incorrectly predicted 0


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
