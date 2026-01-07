"""
Tests for FastAPI endpoints.
"""
import pytest
from fastapi.testclient import TestClient
from src.api import app
import json


@pytest.fixture
def client(temp_model_dir, temp_db_path, monkeypatch):
    """Create test client with mocked predictor and logger."""
    from src.predict import PhishingPredictor
    from src.database import PredictionLogger
    
    # Initialize with test directories
    predictor = PhishingPredictor(model_dir=temp_model_dir)
    logger_db = PredictionLogger(db_path=temp_db_path)
    
    # Monkey patch the global variables
    import src.api
    monkeypatch.setattr(src.api, 'predictor', predictor)
    monkeypatch.setattr(src.api, 'logger_db', logger_db)
    
    return TestClient(app)


def test_root_endpoint(client):
    """Test root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert 'message' in data
    assert 'endpoints' in data


def test_health_check(client):
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data['status'] == 'healthy'
    assert data['model_loaded'] is True
    assert data['database_connected'] is True


def test_predict_single_url(client):
    """Test single URL prediction endpoint."""
    response = client.post(
        "/predict",
        json={"url": "https://www.google.com"}
    )
    assert response.status_code == 200
    data = response.json()
    assert 'url' in data
    assert 'prediction' in data
    assert 'label' in data
    assert 'confidence' in data
    assert data['prediction'] in [0, 1]


def test_predict_batch(client):
    """Test batch prediction endpoint."""
    urls = [
        "https://www.google.com",
        "https://www.example.com",
        "https://www.github.com"
    ]
    
    response = client.post(
        "/predict/batch",
        json={"urls": urls}
    )
    assert response.status_code == 200
    data = response.json()
    assert 'results' in data
    assert 'summary' in data
    assert len(data['results']) == len(urls)
    assert 'total' in data['summary']
    assert data['summary']['total'] == len(urls)


def test_predict_batch_limit(client):
    """Test batch prediction size limit."""
    urls = ["https://example.com"] * 101  # Exceeds limit
    
    response = client.post(
        "/predict/batch",
        json={"urls": urls}
    )
    assert response.status_code == 400
    assert 'Maximum 100 URLs' in response.json()['detail']


def test_get_history(client):
    """Test history endpoint."""
    # First make a prediction to populate history
    client.post("/predict", json={"url": "https://www.example.com"})
    
    # Get history
    response = client.get("/history?limit=10")
    assert response.status_code == 200
    data = response.json()
    assert 'predictions' in data
    assert 'count' in data
    assert isinstance(data['predictions'], list)


def test_get_history_by_url(client):
    """Test history endpoint with URL filter."""
    test_url = "https://www.example.org"
    
    # Make prediction
    client.post("/predict", json={"url": test_url})
    
    # Get history for specific URL
    response = client.get(f"/history?url={test_url}&limit=10")
    assert response.status_code == 200
    data = response.json()
    assert len(data['predictions']) > 0


def test_get_statistics(client):
    """Test statistics endpoint."""
    # Make some predictions
    client.post("/predict", json={"url": "https://www.example.com"})
    client.post("/predict", json={"url": "https://www.example.net"})
    
    response = client.get("/statistics")
    assert response.status_code == 200
    data = response.json()
    assert 'total_predictions' in data
    assert 'phishing_count' in data
    assert 'legitimate_count' in data
    assert 'average_confidence' in data


def test_cleanup_old_records(client):
    """Test cleanup endpoint."""
    response = client.delete("/history/cleanup?days=30")
    assert response.status_code == 200
    data = response.json()
    assert 'deleted_count' in data
    assert 'message' in data


def test_invalid_url_format(client):
    """Test prediction with invalid URL."""
    response = client.post(
        "/predict",
        json={"url": ""}
    )
    # With SSRF validation, invalid URLs return 400
    assert response.status_code == 400
    data = response.json()
    assert 'detail' in data


def test_missing_url_field(client):
    """Test prediction without URL field."""
    response = client.post(
        "/predict",
        json={}
    )
    assert response.status_code == 422  # Validation error
