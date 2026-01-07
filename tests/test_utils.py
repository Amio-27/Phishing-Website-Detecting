"""
Tests for utility functions.
"""
import pytest
from src.utils import safe_http_fetch, parse_html_safe, normalize_url


def test_normalize_url():
    """Test URL normalization."""
    assert normalize_url("HTTPS://EXAMPLE.COM") == "https://example.com"
    assert normalize_url("  example.com  ") == "http://example.com"
    assert normalize_url("http://test.com") == "http://test.com"


def test_safe_http_fetch_timeout():
    """Test HTTP fetch with timeout."""
    # Test with a non-existent domain (should timeout or fail)
    html, error = safe_http_fetch("http://this-domain-does-not-exist-12345.com", timeout=1)
    assert html is None
    assert error is not None


def test_safe_http_fetch_invalid_url():
    """Test HTTP fetch with invalid URL."""
    html, error = safe_http_fetch("not-a-valid-url", timeout=1)
    assert html is None
    assert error is not None


def test_parse_html_safe_valid():
    """Test HTML parsing with valid content."""
    html = "<html><body><h1>Test</h1></body></html>"
    soup = parse_html_safe(html)
    assert soup is not None
    assert soup.find('h1').text == 'Test'


def test_parse_html_safe_invalid():
    """Test HTML parsing with malformed content."""
    html = "<html><body><h1>Test</body>"  # Missing closing tag
    soup = parse_html_safe(html)
    assert soup is not None  # BeautifulSoup handles malformed HTML gracefully
