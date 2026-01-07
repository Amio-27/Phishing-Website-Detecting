"""
Tests for feature extraction module.
"""
import pytest
from src.features import FeatureExtractor


def test_feature_extractor_initialization():
    """Test FeatureExtractor initialization."""
    extractor = FeatureExtractor(include_host=True, include_html=False)
    assert extractor.include_host is True
    assert extractor.include_html is False


def test_lexical_features_legitimate_url():
    """Test lexical feature extraction for legitimate URL."""
    extractor = FeatureExtractor(include_host=False, include_html=False)
    url = "https://www.google.com"
    features = extractor.extract_features(url)
    
    assert 'url_length' in features
    assert 'is_https' in features
    assert features['is_https'] == 1.0
    assert features['has_ip'] == 0.0
    assert features['has_at_symbol'] == 0.0


def test_lexical_features_phishing_url():
    """Test lexical feature extraction for phishing URL."""
    extractor = FeatureExtractor(include_host=False, include_html=False)
    url = "http://192.168.1.1/login.php"
    features = extractor.extract_features(url)
    
    assert features['has_ip'] == 1.0
    assert features['is_https'] == 0.0
    assert 'num_dots' in features


def test_suspicious_patterns():
    """Test detection of suspicious patterns."""
    extractor = FeatureExtractor(include_host=False, include_html=False)
    url = "http://secure-login-verify@phishing.com/update"
    features = extractor.extract_features(url)
    
    assert features['has_at_symbol'] == 1.0
    assert features['num_suspicious_words'] > 0


def test_entropy_calculation():
    """Test URL entropy calculation."""
    extractor = FeatureExtractor(include_host=False, include_html=False)
    
    # Random string should have high entropy
    url1 = "http://asdkfjhalksjdhflaksjdhf.com"
    features1 = extractor.extract_features(url1)
    
    # Repeated characters should have lower entropy
    url2 = "http://aaaaaaaaaa.com"
    features2 = extractor.extract_features(url2)
    
    assert features1['url_entropy'] > features2['url_entropy']


def test_host_features():
    """Test host-based feature extraction."""
    extractor = FeatureExtractor(include_host=True, include_html=False)
    url = "https://www.example.com"
    features = extractor.extract_features(url)
    
    assert 'hostname_length' in features
    assert 'has_www' in features
    assert 'domain_has_suffix' in features


def test_suspicious_tld():
    """Test suspicious TLD detection."""
    extractor = FeatureExtractor(include_host=False, include_html=False)
    
    url1 = "http://phishing.tk"
    features1 = extractor.extract_features(url1)
    assert features1['suspicious_tld'] == 1.0
    
    url2 = "http://legitimate.com"
    features2 = extractor.extract_features(url2)
    assert features2['suspicious_tld'] == 0.0


def test_get_feature_names():
    """Test getting feature names."""
    extractor = FeatureExtractor(include_host=True, include_html=False)
    feature_names = extractor.get_feature_names()
    
    assert isinstance(feature_names, list)
    assert len(feature_names) > 0
    assert 'url_length' in feature_names
    assert 'hostname_length' in feature_names


def test_feature_extraction_error_handling():
    """Test feature extraction with invalid URL."""
    extractor = FeatureExtractor(include_host=False, include_html=False)
    
    # Should not raise exception
    features = extractor.extract_features("")
    assert isinstance(features, dict)
    assert len(features) > 0


def test_url_shortener_detection():
    """Test URL shortener detection."""
    extractor = FeatureExtractor(include_host=True, include_html=False)
    
    url = "http://bit.ly/abc123"
    features = extractor.extract_features(url)
    assert features['is_shortened'] == 1.0
