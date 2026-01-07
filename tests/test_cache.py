"""
Tests for caching utilities.
"""
import time
import pytest

from src.cache import (
    TTLCache,
    cached_dns_lookup,
    cached_http_fetch,
    get_cache_stats,
    clear_all_caches
)


class TestTTLCache:
    """Tests for TTLCache class."""
    
    def test_cache_initialization(self):
        """Test cache initialization."""
        cache = TTLCache(ttl_seconds=60)
        assert cache.ttl_seconds == 60
        assert len(cache.cache) == 0
    
    def test_cache_set_get(self):
        """Test setting and getting values."""
        cache = TTLCache(ttl_seconds=60)
        
        cache.set('key1', 'value1')
        assert cache.get('key1') == 'value1'
    
    def test_cache_miss(self):
        """Test cache miss."""
        cache = TTLCache(ttl_seconds=60)
        assert cache.get('nonexistent') is None
    
    def test_cache_expiration(self):
        """Test that entries expire after TTL."""
        cache = TTLCache(ttl_seconds=1)  # 1 second TTL
        
        cache.set('key1', 'value1')
        assert cache.get('key1') == 'value1'
        
        # Wait for expiration
        time.sleep(1.1)
        assert cache.get('key1') is None
    
    def test_cache_stats(self):
        """Test cache statistics."""
        cache = TTLCache(ttl_seconds=60)
        
        # Initial stats
        stats = cache.get_stats()
        assert stats['hits'] == 0
        assert stats['misses'] == 0
        assert stats['size'] == 0
        
        # Add entry and test
        cache.set('key1', 'value1')
        cache.get('key1')  # hit
        cache.get('key2')  # miss
        
        stats = cache.get_stats()
        assert stats['hits'] == 1
        assert stats['misses'] == 1
        assert stats['size'] == 1
        assert stats['hit_rate'] == 50.0
    
    def test_cache_clear(self):
        """Test cache clearing."""
        cache = TTLCache(ttl_seconds=60)
        
        cache.set('key1', 'value1')
        cache.set('key2', 'value2')
        assert cache.get('key1') == 'value1'
        
        cache.clear()
        assert cache.get('key1') is None
        assert len(cache.cache) == 0
        assert cache.get_stats()['hits'] == 0
    
    def test_cleanup_expired(self):
        """Test cleanup of expired entries."""
        cache = TTLCache(ttl_seconds=1)
        
        cache.set('key1', 'value1')
        cache.set('key2', 'value2')
        
        time.sleep(1.1)
        
        # Add new entry that should not be cleaned
        cache.set('key3', 'value3')
        
        cleaned = cache.cleanup_expired()
        assert cleaned == 2  # key1 and key2 expired
        assert cache.get('key3') == 'value3'


class TestCacheDecorators:
    """Tests for cache decorators."""
    
    def test_dns_cache_decorator(self):
        """Test DNS lookup caching."""
        call_count = {'count': 0}
        
        @cached_dns_lookup
        def mock_dns_lookup(hostname):
            call_count['count'] += 1
            return f"192.168.1.{call_count['count']}", None
        
        # Clear cache first
        clear_all_caches()
        
        # First call - cache miss
        result1, _ = mock_dns_lookup('example.com')
        assert call_count['count'] == 1
        
        # Second call - cache hit
        result2, _ = mock_dns_lookup('example.com')
        assert call_count['count'] == 1  # Should not increase
        assert result1 == result2
        
        # Different hostname - cache miss
        result3, _ = mock_dns_lookup('google.com')
        assert call_count['count'] == 2
    
    def test_http_cache_decorator(self):
        """Test HTTP fetch caching."""
        call_count = {'count': 0}
        
        @cached_http_fetch
        def mock_http_fetch(url):
            call_count['count'] += 1
            return f"<html>{call_count['count']}</html>", None
        
        # Clear cache first
        clear_all_caches()
        
        # First call - cache miss
        result1, _ = mock_http_fetch('http://example.com')
        assert call_count['count'] == 1
        
        # Second call - cache hit
        result2, _ = mock_http_fetch('http://example.com')
        assert call_count['count'] == 1
        assert result1 == result2
    
    def test_cache_stats_global(self):
        """Test global cache statistics."""
        clear_all_caches()
        
        stats = get_cache_stats()
        assert 'dns' in stats
        assert 'ssl' in stats
        assert 'http' in stats
        
        # All should be empty after clear
        assert stats['dns']['size'] == 0
        assert stats['ssl']['size'] == 0
        assert stats['http']['size'] == 0
