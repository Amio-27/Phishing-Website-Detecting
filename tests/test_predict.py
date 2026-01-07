"""
Tests for prediction/inference module.
"""
import pytest
from src.predict import PhishingPredictor


def test_predictor_initialization(temp_model_dir):
    """Test predictor initialization."""
    predictor = PhishingPredictor(model_dir=temp_model_dir)
    
    assert predictor.model is not None
    assert predictor.feature_names is not None
    assert predictor.metadata is not None


def test_predict_url_legitimate(temp_model_dir):
    """Test prediction on legitimate URL."""
    predictor = PhishingPredictor(model_dir=temp_model_dir)
    
    result = predictor.predict_url("https://www.google.com")
    
    assert 'url' in result
    assert 'prediction' in result
    assert 'label' in result
    assert 'confidence' in result
    assert 'probabilities' in result
    assert 'execution_time' in result
    assert result['prediction'] in [0, 1]
    assert 0 <= result['confidence'] <= 1


def test_predict_url_phishing(temp_model_dir):
    """Test prediction on phishing URL."""
    predictor = PhishingPredictor(model_dir=temp_model_dir)
    
    result = predictor.predict_url("http://192.168.1.1/phishing.php")
    
    assert result['prediction'] in [0, 1]
    assert result['label'] in ['LEGITIMATE', 'PHISHING']
    assert 'probabilities' in result
    assert 'legitimate' in result['probabilities']
    assert 'phishing' in result['probabilities']


def test_predict_batch(temp_model_dir, sample_urls):
    """Test batch prediction."""
    predictor = PhishingPredictor(model_dir=temp_model_dir)
    
    test_urls = sample_urls['legitimate'][:2] + sample_urls['phishing'][:2]
    results = predictor.predict_batch(test_urls)
    
    assert len(results) == len(test_urls)
    assert all('url' in r for r in results)
    assert all('prediction' in r or 'error' in r for r in results)


def test_predictor_handles_various_urls(temp_model_dir):
    """Test predictor with various URL formats."""
    predictor = PhishingPredictor(model_dir=temp_model_dir)
    
    test_cases = [
        "https://example.com",
        "http://test.com/path/to/page",
        "https://sub.domain.com:8080/path",
        "http://192.168.0.1",
    ]
    
    for url in test_cases:
        result = predictor.predict_url(url)
        assert 'prediction' in result
        assert result['prediction'] in [0, 1]


def test_prediction_consistency(temp_model_dir):
    """Test that same URL gives consistent predictions."""
    predictor = PhishingPredictor(model_dir=temp_model_dir)
    
    url = "https://www.example.com"
    result1 = predictor.predict_url(url)
    result2 = predictor.predict_url(url)
    
    assert result1['prediction'] == result2['prediction']
    assert abs(result1['confidence'] - result2['confidence']) < 0.001
