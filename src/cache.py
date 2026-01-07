"""
Caching utilities for expensive operations (DNS, SSL, HTTP).
Uses TTL-based caching to improve performance.
"""
import functools
import logging
import time
from typing import Any, Callable, Dict, Optional, Tuple

logger = logging.getLogger(__name__)


class TTLCache:
    """Time-to-live cache for expensive operations."""
    
    def __init__(self, ttl_seconds: int = 3600):
        """
        Initialize TTL cache.
        
        Args:
            ttl_seconds: Time-to-live in seconds (default: 1 hour)
        """
        self.ttl_seconds = ttl_seconds
        self.cache: Dict[str, Tuple[Any, float]] = {}
        self._hits = 0
        self._misses = 0
    
    def get(self, key: str) -> Optional[Any]:
        """
        Get value from cache if not expired.
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None if not found/expired
        """
        if key in self.cache:
            value, timestamp = self.cache[key]
            if time.time() - timestamp < self.ttl_seconds:
                self._hits += 1
                return value
            else:
                # Expired, remove it
                del self.cache[key]
        
        self._misses += 1
        return None
    
    def set(self, key: str, value: Any):
        """
        Set value in cache with current timestamp.
        
        Args:
            key: Cache key
            value: Value to cache
        """
        self.cache[key] = (value, time.time())
    
    def clear(self):
        """Clear all cache entries."""
        self.cache.clear()
        self._hits = 0
        self._misses = 0
    
    def get_stats(self) -> Dict[str, int]:
        """
        Get cache statistics.
        
        Returns:
            Dictionary with hits, misses, size, hit_rate
        """
        total = self._hits + self._misses
        hit_rate = (self._hits / total * 100) if total > 0 else 0
        
        return {
            'hits': self._hits,
            'misses': self._misses,
            'size': len(self.cache),
            'hit_rate': round(hit_rate, 2)
        }
    
    def cleanup_expired(self):
        """Remove expired entries from cache."""
        current_time = time.time()
        expired_keys = [
            key for key, (_, timestamp) in self.cache.items()
            if current_time - timestamp >= self.ttl_seconds
        ]
        
        for key in expired_keys:
            del self.cache[key]
        
        logger.info(f"Cleaned up {len(expired_keys)} expired cache entries")
        return len(expired_keys)


# Global cache instances
_dns_cache = TTLCache(ttl_seconds=3600)  # 1 hour
_ssl_cache = TTLCache(ttl_seconds=3600)  # 1 hour
_http_cache = TTLCache(ttl_seconds=1800)  # 30 minutes


def cached_dns_lookup(func: Callable) -> Callable:
    """
    Decorator for caching DNS lookups.
    
    Args:
        func: Function to cache (should take hostname as first arg)
    
    Returns:
        Wrapped function with caching
    """
    @functools.wraps(func)
    def wrapper(hostname: str, *args, **kwargs):
        # Check cache
        cached_result = _dns_cache.get(hostname)
        if cached_result is not None:
            logger.debug(f"DNS cache hit: {hostname}")
            return cached_result
        
        # Cache miss - call function
        logger.debug(f"DNS cache miss: {hostname}")
        result = func(hostname, *args, **kwargs)
        
        # Cache result
        _dns_cache.set(hostname, result)
        return result
    
    return wrapper


def cached_ssl_check(func: Callable) -> Callable:
    """
    Decorator for caching SSL certificate checks.
    
    Args:
        func: Function to cache (should take hostname as first arg)
    
    Returns:
        Wrapped function with caching
    """
    @functools.wraps(func)
    def wrapper(hostname: str, *args, **kwargs):
        # Check cache
        cached_result = _ssl_cache.get(hostname)
        if cached_result is not None:
            logger.debug(f"SSL cache hit: {hostname}")
            return cached_result
        
        # Cache miss - call function
        logger.debug(f"SSL cache miss: {hostname}")
        result = func(hostname, *args, **kwargs)
        
        # Cache result
        _ssl_cache.set(hostname, result)
        return result
    
    return wrapper


def cached_http_fetch(func: Callable) -> Callable:
    """
    Decorator for caching HTTP fetches.
    
    Args:
        func: Function to cache (should take URL as first arg)
    
    Returns:
        Wrapped function with caching
    """
    @functools.wraps(func)
    def wrapper(url: str, *args, **kwargs):
        # Check cache
        cached_result = _http_cache.get(url)
        if cached_result is not None:
            logger.debug(f"HTTP cache hit: {url}")
            return cached_result
        
        # Cache miss - call function
        logger.debug(f"HTTP cache miss: {url}")
        result = func(url, *args, **kwargs)
        
        # Cache result (only cache successful fetches)
        if result[1] is None:  # No error
            _http_cache.set(url, result)
        return result
    
    return wrapper


def get_cache_stats() -> Dict[str, Dict]:
    """
    Get statistics for all caches.
    
    Returns:
        Dictionary with stats for each cache
    """
    return {
        'dns': _dns_cache.get_stats(),
        'ssl': _ssl_cache.get_stats(),
        'http': _http_cache.get_stats()
    }


def clear_all_caches():
    """Clear all caches."""
    _dns_cache.clear()
    _ssl_cache.clear()
    _http_cache.clear()
    logger.info("All caches cleared")


def cleanup_expired_entries():
    """Cleanup expired entries from all caches."""
    dns_count = _dns_cache.cleanup_expired()
    ssl_count = _ssl_cache.cleanup_expired()
    http_count = _http_cache.cleanup_expired()
    
    total = dns_count + ssl_count + http_count
    logger.info(f"Cleaned up {total} expired entries (DNS: {dns_count}, SSL: {ssl_count}, HTTP: {http_count})")
    return total
