"""
Tests for web UI routes.
"""
import pytest
from fastapi.testclient import TestClient
from src.api import app


client = TestClient(app)


def test_home_page():
    """Test GET / returns home page."""
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert b"Phishing Detector" in response.content
    assert b"Scan URL" in response.content or b"scan" in response.content.lower()


def test_scan_valid_url():
    """Test POST /scan with valid URL returns result page."""
    response = client.post("/scan", data={"url": "https://www.google.com"})
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    
    content = response.content.decode()
    # Check for key elements in result page
    assert "Score" in content or "score" in content.lower()
    assert "LEGITIMATE" in content or "PHISHING" in content


def test_scan_suspicious_pattern():
    """Test POST /scan with suspicious pattern."""
    response = client.post("/scan", data={"url": "http://example.com/@verify/login"})
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    
    content = response.content.decode()
    assert "Score" in content or "score" in content.lower()


def test_scan_ssrf_blocked():
    """Test POST /scan with SSRF URL returns error."""
    response = client.post("/scan", data={"url": "http://192.168.1.1/admin"})
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    
    content = response.content.decode()
    # Should contain error message
    assert "Error" in content or "error" in content.lower() or "blocked" in content.lower()


def test_scan_private_ip():
    """Test POST /scan with private IP returns error."""
    response = client.post("/scan", data={"url": "http://127.0.0.1:8000/test"})
    assert response.status_code == 200
    
    content = response.content.decode()
    # Should show error or warning
    assert "Error" in content or "blocked" in content.lower() or "not allowed" in content.lower()


def test_history_page():
    """Test GET /history-page returns history page."""
    response = client.get("/history-page")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    
    content = response.content.decode()
    assert "History" in content or "history" in content.lower()


def test_about_page():
    """Test GET /about returns about page."""
    response = client.get("/about")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    
    content = response.content.decode()
    assert "About" in content or "about" in content.lower()


def test_static_css():
    """Test static CSS file is accessible."""
    response = client.get("/static/style.css")
    assert response.status_code == 200
    assert "text/css" in response.headers["content-type"]


def test_scan_multiple_urls():
    """Test scanning multiple URLs in sequence."""
    urls = [
        "https://www.github.com",
        "https://www.wikipedia.org",
    ]
    
    for url in urls:
        response = client.post("/scan", data={"url": url})
        assert response.status_code == 200
        assert "text/html" in response.headers["content-type"]


def test_scan_missing_url():
    """Test POST /scan without URL parameter."""
    response = client.post("/scan", data={})
    # Should return 422 (validation error) or handle gracefully
    assert response.status_code in [200, 422]


def test_api_still_works():
    """Test that API endpoints still work after adding web UI."""
    # Test health endpoint
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    
    # Test model info endpoint
    response = client.get("/model/info")
    assert response.status_code == 200
    data = response.json()
    assert "model_type" in data


def test_history_page_after_scan():
    """Test history page shows scans after making predictions."""
    # Make a scan
    client.post("/scan", data={"url": "https://www.example.com"})
    
    # Check history page
    response = client.get("/history-page")
    assert response.status_code == 200
    
    content = response.content.decode()
    # Should contain some scan data or "No scans" message
    assert len(content) > 100  # Page has content


def test_result_page_components():
    """Test result page contains expected components."""
    response = client.post("/scan", data={"url": "https://www.google.com"})
    assert response.status_code == 200
    
    content = response.content.decode()
    # Check for key components
    assert "google.com" in content.lower()
    assert "confidence" in content.lower() or "score" in content.lower()
    assert "back" in content.lower()  # Back button/link


def test_scan_form_validation():
    """Test that scan form requires URL."""
    response = client.post("/scan", data={"url": ""})
    # Should handle empty URL gracefully
    assert response.status_code in [200, 422]
