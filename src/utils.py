"""
Utility functions for safe HTTP fetching and common operations.
"""
import requests
import socket
import ipaddress
from typing import Optional, Tuple
from urllib.parse import urlparse
from bs4 import BeautifulSoup
import logging

from src.cache import cached_dns_lookup, cached_http_fetch

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Constants for safe HTTP fetching
DEFAULT_TIMEOUT = 5  # seconds
MAX_CONTENT_SIZE = 1024 * 1024  # 1 MB
MAX_REDIRECTS = 3  # Maximum number of redirects to follow
DEFAULT_HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}

# Private IP ranges to block (SSRF protection)
PRIVATE_IP_RANGES = [
    ipaddress.ip_network('127.0.0.0/8'),      # Loopback
    ipaddress.ip_network('10.0.0.0/8'),       # Private
    ipaddress.ip_network('172.16.0.0/12'),    # Private
    ipaddress.ip_network('192.168.0.0/16'),   # Private
    ipaddress.ip_network('169.254.0.0/16'),   # Link-local
    ipaddress.ip_network('::1/128'),          # IPv6 loopback
    ipaddress.ip_network('fc00::/7'),         # IPv6 private
    ipaddress.ip_network('fe80::/10'),        # IPv6 link-local
]


def is_private_ip(ip_str: str) -> bool:
    """
    Check if an IP address is in a private/reserved range.
    
    Args:
        ip_str: IP address string
    
    Returns:
        True if IP is private/reserved, False otherwise
    """
    try:
        ip = ipaddress.ip_address(ip_str)
        
        # Check against private ranges
        for network in PRIVATE_IP_RANGES:
            if ip in network:
                return True
        
        # Additional checks
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved:
            return True
        
        return False
    except ValueError:
        return False


@cached_dns_lookup
def resolve_hostname(hostname: str) -> Tuple[Optional[str], Optional[str]]:
    """
    Resolve hostname to IP address and validate it's not private.
    Uses caching to avoid repeated DNS lookups.
    
    Args:
        hostname: Hostname to resolve
    
    Returns:
        Tuple of (resolved_ip, error_message)
    """
    try:
        # Resolve hostname
        ip = socket.gethostbyname(hostname)
        
        # Check if resolved IP is private
        if is_private_ip(ip):
            return None, f"Hostname resolves to private IP: {ip}"
        
        return ip, None
    except socket.gaierror:
        return None, f"Cannot resolve hostname: {hostname}"
    except Exception as e:
        return None, f"DNS resolution error: {str(e)}"


def validate_url_safety(url: str) -> Tuple[bool, Optional[str]]:
    """
    Validate URL for SSRF and security issues.
    
    Args:
        url: URL to validate
    
    Returns:
        Tuple of (is_safe, error_message)
    """
    try:
        parsed = urlparse(url)
        
        # Check scheme - only allow http and https
        if parsed.scheme not in ['http', 'https']:
            return False, f"Invalid scheme: {parsed.scheme}. Only http/https allowed"
        
        # Get hostname
        hostname = parsed.hostname
        if not hostname:
            return False, "No hostname in URL"
        
        # Check for localhost variations
        localhost_names = ['localhost', 'localhost.localdomain']
        if hostname.lower() in localhost_names:
            return False, "Localhost access not allowed"
        
        # Check if hostname is an IP address
        try:
            ip = ipaddress.ip_address(hostname)
            if is_private_ip(str(ip)):
                return False, f"Private IP address not allowed: {hostname}"
        except ValueError:
            # Not an IP address, it's a hostname - resolve it
            resolved_ip, error = resolve_hostname(hostname)
            if error:
                return False, error
        
        return True, None
    
    except Exception as e:
        return False, f"URL validation error: {str(e)}"


@cached_http_fetch
def safe_http_fetch(url: str, timeout: int = DEFAULT_TIMEOUT, 
                    max_size: int = MAX_CONTENT_SIZE) -> Tuple[Optional[str], Optional[str]]:
    """
    Safely fetch HTTP content with timeout and size limits.
    No JavaScript execution - only static HTML content.
    Includes SSRF protection: blocks private IPs, validates redirects.
    Uses caching to avoid repeated fetches.
    
    Args:
        url: URL to fetch
        timeout: Request timeout in seconds
        max_size: Maximum content size in bytes
    
    Returns:
        Tuple of (html_content, error_message)
        Returns (None, error) if fetch fails
    """
    try:
        # Normalize URL
        if not url.startswith(('http://', 'https://')):
            url = 'http://' + url
        
        # Validate URL safety (SSRF protection)
        is_safe, error = validate_url_safety(url)
        if not is_safe:
            return None, f"Security: {error}"
        
        # Custom session with redirect validation
        session = requests.Session()
        session.max_redirects = MAX_REDIRECTS
        
        # Hook to validate redirect URLs
        def check_redirect(response, *args, **kwargs):
            if response.is_redirect or response.is_permanent_redirect:
                next_url = response.headers.get('Location')
                if next_url:
                    # Validate redirect URL
                    is_safe_redirect, redirect_error = validate_url_safety(next_url)
                    if not is_safe_redirect:
                        raise requests.exceptions.InvalidURL(
                            f"Redirect blocked: {redirect_error}"
                        )
        
        session.hooks['response'] = check_redirect
        
        # Stream response to check size before downloading
        response = session.get(
            url,
            timeout=timeout,
            headers=DEFAULT_HEADERS,
            stream=True,
            allow_redirects=True,
            verify=True
        )
        
        # Check content length header
        content_length = response.headers.get('Content-Length')
        if content_length and int(content_length) > max_size:
            return None, f"Content too large: {content_length} bytes"
        
        # Download content with size limit
        content = b''
        for chunk in response.iter_content(chunk_size=8192):
            content += chunk
            if len(content) > max_size:
                return None, f"Content exceeds max size: {max_size} bytes"
        
        # Decode content
        html = content.decode('utf-8', errors='ignore')
        return html, None
        
    except requests.exceptions.Timeout:
        return None, "Request timeout"
    except requests.exceptions.ConnectionError:
        return None, "Connection error"
    except requests.exceptions.TooManyRedirects:
        return None, "Too many redirects"
    except requests.exceptions.RequestException as e:
        return None, f"Request error: {str(e)}"
    except Exception as e:
        return None, f"Unexpected error: {str(e)}"


def parse_html_safe(html_content: str) -> Optional[BeautifulSoup]:
    """
    Safely parse HTML content using BeautifulSoup.
    
    Args:
        html_content: HTML string to parse
    
    Returns:
        BeautifulSoup object or None if parsing fails
    """
    try:
        return BeautifulSoup(html_content, 'html.parser')
    except Exception as e:
        logger.error(f"HTML parsing error: {e}")
        return None


def normalize_url(url: str) -> str:
    """Normalize URL to standard format."""
    url = url.strip().lower()
    if not url.startswith(('http://', 'https://')):
        url = 'http://' + url
    return url


def normalize_url_for_dedup(url: str) -> str:
    """
    Normalize URL for deduplication.
    - Lowercase scheme and hostname
    - Remove trailing slash
    - Sort query parameters
    - Remove fragments
    
    Args:
        url: URL to normalize
    
    Returns:
        Normalized URL string
    """
    try:
        parsed = urlparse(url.strip())
        
        # Normalize scheme (default to http)
        scheme = parsed.scheme.lower() if parsed.scheme else 'http'
        
        # Normalize hostname (lowercase)
        hostname = parsed.hostname.lower() if parsed.hostname else parsed.netloc.lower()
        
        # Handle port
        port = f":{parsed.port}" if parsed.port else ''
        
        # Normalize path (remove trailing slash unless it's root)
        path = parsed.path.rstrip('/') if parsed.path != '/' else parsed.path
        if not path:
            path = '/'
        
        # Normalize query (sort parameters)
        query = ''
        if parsed.query:
            from urllib.parse import parse_qsl, urlencode
            params = sorted(parse_qsl(parsed.query))
            query = '?' + urlencode(params)
        
        # Reconstruct URL (ignore fragment for dedup)
        normalized = f"{scheme}://{hostname}{port}{path}{query}"
        return normalized
    
    except Exception as e:
        logger.error(f"Error normalizing URL {url}: {e}")
        return url.lower().strip()
