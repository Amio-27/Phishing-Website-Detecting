"""
Pytest configuration and fixtures.
"""
import pytest
import tempfile
import shutil
from pathlib import Path
import pandas as pd
import joblib
from sklearn.ensemble import RandomForestClassifier


@pytest.fixture
def sample_dataset():
    """Create a sample dataset for testing."""
    data = {
        'url': [
            'https://www.google.com',
            'https://www.github.com',
            'https://www.example.com',
            'https://www.example.org',
            'https://www.amazon.com',
            'https://www.example.net',
            'https://www.microsoft.com',
            'https://www.wikipedia.org',
            'https://www.apple.com',
            'https://www.example.edu',
            'https://www.mozilla.org',
            'https://www.python.org',
            'https://www.reddit.com',
            'https://www.stackoverflow.com',
            'https://www.npmjs.com',
            'https://www.ubuntu.com'
        ],
        'label': [0, 0, 1, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1]
    }
    return pd.DataFrame(data)


@pytest.fixture
def temp_dataset_file(sample_dataset, tmp_path):
    """Create a temporary dataset CSV file."""
    csv_path = tmp_path / "test_dataset.csv"
    sample_dataset.to_csv(csv_path, index=False)
    return str(csv_path)


@pytest.fixture
def temp_model_dir(tmp_path):
    """Create a temporary directory for model files."""
    model_dir = tmp_path / "models"
    model_dir.mkdir()
    
    # Create a simple trained model
    from src.features import FeatureExtractor
    extractor = FeatureExtractor(include_host=True, include_html=False)
    
    # Extract features from sample URLs
    urls = ['https://www.google.com', 'http://phishing.tk']
    labels = [0, 1]
    
    features_list = [extractor.extract_features(url) for url in urls]
    feature_names = list(features_list[0].keys())
    
    X = pd.DataFrame(features_list)
    y = pd.Series(labels)
    
    # Train simple model
    model = RandomForestClassifier(n_estimators=10, random_state=42)
    model.fit(X, y)
    
    # Save model files
    joblib.dump(model, model_dir / 'model.joblib')
    
    import json
    with open(model_dir / 'feature_names.json', 'w') as f:
        json.dump(feature_names, f)
    
    with open(model_dir / 'metadata.json', 'w') as f:
        json.dump({
            'include_host': True,
            'include_html': False,
            'n_features': len(feature_names)
        }, f)
    
    return str(model_dir)


@pytest.fixture
def temp_db_path(tmp_path):
    """Create a temporary database file path."""
    return str(tmp_path / "test_predictions.db")


@pytest.fixture
def sample_urls():
    """Provide sample URLs for testing."""
    return {
        'legitimate': [
            'https://www.google.com',
            'https://www.github.com',
            'https://www.amazon.com',
            'https://www.microsoft.com'
        ],
        'phishing': [
            'http://192.168.1.1/login.php',
            'http://secure-paypal-verify.tk/update',
            'http://fake-bank.ml/login',
            'http://phishing@site.com/verify'
        ]
    }
