"""
Tests for SSRF protection and URL safety validation.
"""
import pytest
from src.utils import (
    is_private_ip, resolve_hostname, validate_url_safety,
    safe_http_fetch, normalize_url_for_dedup
)


class TestPrivateIPDetection:
    """Test private IP address detection."""
    
    def test_is_private_ip_loopback(self):
        """Test loopback addresses."""
        assert is_private_ip('127.0.0.1') is True
        assert is_private_ip('127.0.0.2') is True
        assert is_private_ip('127.255.255.255') is True
    
    def test_is_private_ip_class_a(self):
        """Test Class A private range."""
        assert is_private_ip('10.0.0.0') is True
        assert is_private_ip('10.0.0.1') is True
        assert is_private_ip('10.255.255.255') is True
    
    def test_is_private_ip_class_b(self):
        """Test Class B private range."""
        assert is_private_ip('172.16.0.0') is True
        assert is_private_ip('172.16.0.1') is True
        assert is_private_ip('172.31.255.255') is True
    
    def test_is_private_ip_class_c(self):
        """Test Class C private range."""
        assert is_private_ip('192.168.0.0') is True
        assert is_private_ip('192.168.0.1') is True
        assert is_private_ip('192.168.255.255') is True
    
    def test_is_private_ip_link_local(self):
        """Test link-local addresses."""
        assert is_private_ip('169.254.0.0') is True
        assert is_private_ip('169.254.1.1') is True
    
    def test_is_private_ip_ipv6(self):
        """Test IPv6 private addresses."""
        assert is_private_ip('::1') is True
        assert is_private_ip('fc00::1') is True
        assert is_private_ip('fe80::1') is True
    
    def test_is_private_ip_public(self):
        """Test public IP addresses."""
        assert is_private_ip('8.8.8.8') is False
        assert is_private_ip('1.1.1.1') is False
        assert is_private_ip('93.184.216.34') is False
    
    def test_is_private_ip_invalid(self):
        """Test invalid IP addresses."""
        assert is_private_ip('not.an.ip') is False
        assert is_private_ip('999.999.999.999') is False


class TestURLSafetyValidation:
    """Test URL safety validation."""
    
    def test_validate_url_localhost_names(self):
        """Test localhost name blocking."""
        is_safe, error = validate_url_safety('http://localhost/test')
        assert is_safe is False
        assert 'localhost' in error.lower()
        
        is_safe, error = validate_url_safety('http://localhost.localdomain/test')
        assert is_safe is False
    
    def test_validate_url_loopback_ip(self):
        """Test loopback IP blocking."""
        is_safe, error = validate_url_safety('http://127.0.0.1/admin')
        assert is_safe is False
        assert 'private' in error.lower() or 'not allowed' in error.lower()
    
    def test_validate_url_private_ips(self):
        """Test private IP blocking."""
        private_ips = [
            'http://10.0.0.1/secret',
            'http://192.168.1.1/admin',
            'http://172.16.0.1/internal'
        ]
        
        for url in private_ips:
            is_safe, error = validate_url_safety(url)
            assert is_safe is False
            assert 'private' in error.lower() or 'not allowed' in error.lower()
    
    def test_validate_url_invalid_scheme(self):
        """Test invalid scheme blocking."""
        invalid_schemes = [
            'file:///etc/passwd',
            'ftp://example.com',
            'gopher://example.com',
            'javascript:alert(1)'
        ]
        
        for url in invalid_schemes:
            is_safe, error = validate_url_safety(url)
            assert is_safe is False
            assert 'scheme' in error.lower()
    
    def test_validate_url_valid_public(self):
        """Test valid public URLs."""
        valid_urls = [
            'http://example.com',
            'https://www.google.com',
            'https://github.com/user/repo'
        ]
        
        for url in valid_urls:
            is_safe, error = validate_url_safety(url)
            if not is_safe and error:
                assert 'scheme' not in error.lower()
                assert 'localhost' not in error.lower()


class TestSafeHTTPFetch:
    """Test safe HTTP fetching with SSRF protection."""
    
    def test_safe_http_fetch_blocks_localhost(self):
        """Test that localhost URLs are blocked."""
        html, error = safe_http_fetch('http://localhost:8000/test', timeout=1)
        assert html is None
        assert error is not None
        assert 'security' in error.lower() or 'localhost' in error.lower()
    
    def test_safe_http_fetch_blocks_loopback(self):
        """Test that loopback IPs are blocked."""
        html, error = safe_http_fetch('http://127.0.0.1:8000/test', timeout=1)
        assert html is None
        assert error is not None
        assert 'security' in error.lower() or 'private' in error.lower()
    
    def test_safe_http_fetch_blocks_private_ips(self):
        """Test that private IPs are blocked."""
        private_urls = [
            'http://192.168.1.1/admin',
            'http://10.0.0.1/secret',
            'http://172.16.0.1/internal'
        ]
        
        for url in private_urls:
            html, error = safe_http_fetch(url, timeout=1)
            assert html is None
            assert error is not None
            assert 'security' in error.lower() or 'private' in error.lower()
    
    def test_safe_http_fetch_blocks_invalid_scheme(self):
        """Test that non-http schemes are blocked."""
        html, error = safe_http_fetch('file:///etc/passwd', timeout=1)
        assert html is None
        assert error is not None
        assert 'security' in error.lower() or 'scheme' in error.lower()


class TestURLNormalization:
    """Test URL normalization for deduplication."""
    
    def test_normalize_scheme(self):
        """Test scheme normalization."""
        url1 = normalize_url_for_dedup('HTTP://EXAMPLE.COM')
        url2 = normalize_url_for_dedup('http://example.com')
        assert url1 == url2
    
    def test_normalize_trailing_slash(self):
        """Test trailing slash removal."""
        url1 = normalize_url_for_dedup('http://example.com/path/')
        url2 = normalize_url_for_dedup('http://example.com/path')
        assert url1 == url2
    
    def test_normalize_case(self):
        """Test case normalization."""
        url1 = normalize_url_for_dedup('http://EXAMPLE.COM/Path')
        url2 = normalize_url_for_dedup('http://example.com/Path')
        assert url1.startswith('http://example.com')
    
    def test_normalize_query_params(self):
        """Test query parameter sorting."""
        url1 = normalize_url_for_dedup('http://example.com?b=2&a=1')
        url2 = normalize_url_for_dedup('http://example.com?a=1&b=2')
        assert url1 == url2
    
    def test_normalize_fragment_removed(self):
        """Test fragment removal for deduplication."""
        url1 = normalize_url_for_dedup('http://example.com/page#section')
        url2 = normalize_url_for_dedup('http://example.com/page')
        assert url1 == url2
    
    def test_normalize_port(self):
        """Test port handling."""
        url1 = normalize_url_for_dedup('http://example.com:8080/path')
        url2 = normalize_url_for_dedup('http://example.com:8080/path')
        assert url1 == url2
    
    def test_normalize_different_urls(self):
        """Test that actually different URLs remain different."""
        url1 = normalize_url_for_dedup('http://example.com/page1')
        url2 = normalize_url_for_dedup('http://example.com/page2')
        assert url1 != url2
