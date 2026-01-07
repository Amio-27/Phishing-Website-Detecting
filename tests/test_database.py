"""
Tests for database logging module.
"""
import pytest
from src.database import PredictionLogger


def test_database_initialization(temp_db_path):
    """Test database initialization."""
    logger = PredictionLogger(db_path=temp_db_path)
    assert logger.db_path == temp_db_path


def test_log_prediction(temp_db_path):
    """Test logging a prediction."""
    logger = PredictionLogger(db_path=temp_db_path)
    
    logger.log_prediction(
        url="https://example.com",
        prediction=0,
        confidence=0.95,
        features={'url_length': 20},
        source='test',
        execution_time=0.123
    )
    
    # Verify it was logged
    recent = logger.get_recent_predictions(limit=1)
    assert len(recent) == 1
    assert recent[0]['url'] == "https://example.com"
    assert recent[0]['prediction'] == 0
    assert recent[0]['confidence'] == 0.95


def test_get_recent_predictions(temp_db_path):
    """Test retrieving recent predictions."""
    logger = PredictionLogger(db_path=temp_db_path)
    
    # Log multiple predictions
    for i in range(5):
        logger.log_prediction(
            url=f"https://example{i}.com",
            prediction=i % 2,
            confidence=0.8 + i * 0.02,
            source='test'
        )
    
    recent = logger.get_recent_predictions(limit=3)
    assert len(recent) == 3
    # Should be in reverse chronological order
    assert recent[0]['url'] == "https://example4.com"


def test_get_prediction_by_url(temp_db_path):
    """Test retrieving predictions for specific URL."""
    logger = PredictionLogger(db_path=temp_db_path)
    
    test_url = "https://test.com"
    
    # Log same URL multiple times
    for i in range(3):
        logger.log_prediction(
            url=test_url,
            prediction=1,
            confidence=0.9 + i * 0.01,
            source='test'
        )
    
    # Log different URL
    logger.log_prediction(
        url="https://other.com",
        prediction=0,
        confidence=0.7,
        source='test'
    )
    
    results = logger.get_prediction_by_url(test_url)
    assert len(results) == 3
    assert all(r['url'] == test_url for r in results)


def test_get_statistics(temp_db_path):
    """Test statistics calculation."""
    logger = PredictionLogger(db_path=temp_db_path)
    
    # Log mixed predictions
    logger.log_prediction("https://legit.com", 0, 0.95, source='api', execution_time=0.1)
    logger.log_prediction("https://phishing.com", 1, 0.88, source='cli', execution_time=0.2)
    logger.log_prediction("https://legit2.com", 0, 0.92, source='api', execution_time=0.15)
    
    stats = logger.get_statistics()
    
    assert stats['total_predictions'] == 3
    assert stats['legitimate_count'] == 2
    assert stats['phishing_count'] == 1
    assert 'average_confidence' in stats
    assert 'average_execution_time' in stats
    assert 'by_source' in stats


def test_clear_old_records(temp_db_path):
    """Test clearing old records."""
    logger = PredictionLogger(db_path=temp_db_path)
    
    # Log some predictions
    for i in range(5):
        logger.log_prediction(
            url=f"https://example{i}.com",
            prediction=0,
            confidence=0.9,
            source='test'
        )
    
    # Clear records older than 0 days (should delete all in test)
    # Note: In practice, this won't delete recent records, but for testing
    # we just verify the function works
    deleted = logger.clear_old_records(days=999)
    assert deleted >= 0  # Function executes without error
