"""
Domain extraction and manipulation utilities.
Handles eTLD+1 (registrable domain) extraction for domain-disjoint splits.
"""
import re
from urllib.parse import urlparse
from typing import Optional, List, Set
import logging

logger = logging.getLogger(__name__)


# Common public suffixes (simplified list - in production, use public_suffix package)
PUBLIC_SUFFIXES = {
    # Generic TLDs
    'com', 'org', 'net', 'edu', 'gov', 'mil', 'int',
    # Country code TLDs
    'uk', 'us', 'ca', 'au', 'de', 'fr', 'jp', 'cn', 'in', 'br',
    # New gTLDs and suspicious
    'tk', 'ml', 'ga', 'cf', 'gq', 'xyz', 'top', 'site', 'online',
    # Two-level suffixes (simplified)
    'co.uk', 'co.jp', 'co.in', 'com.au', 'com.br', 'com.cn',
    'ac.uk', 'gov.uk', 'org.uk', 'net.uk',
}


def extract_registrable_domain(url: str) -> Optional[str]:
    """
    Extract the registrable domain (eTLD+1) from a URL.
    
    Examples:
        https://www.example.com/path -> example.com
        https://sub.domain.example.co.uk/path -> example.co.uk
        http://192.168.1.1/admin -> 192.168.1.1 (IP address)
        
    Args:
        url: The URL to extract domain from
        
    Returns:
        The registrable domain (eTLD+1) or None if extraction fails
    """
    try:
        parsed = urlparse(url)
        hostname = parsed.hostname
        
        if not hostname:
            return None
            
        # Handle IP addresses
        if re.match(r'^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$', hostname):
            return hostname
            
        # Handle IPv6 addresses
        if ':' in hostname and '[' not in url:
            return hostname
            
        # Split hostname into parts
        parts = hostname.lower().split('.')
        
        if len(parts) < 2:
            return hostname
            
        # Check for two-level public suffix (e.g., co.uk)
        if len(parts) >= 3:
            two_level = f"{parts[-2]}.{parts[-1]}"
            if two_level in PUBLIC_SUFFIXES:
                # Return domain.co.uk format
                return f"{parts[-3]}.{two_level}"
        
        # Return domain.tld format
        return f"{parts[-2]}.{parts[-1]}"
        
    except Exception as e:
        logger.warning(f"Failed to extract domain from {url}: {e}")
        return None


def get_domain_set(urls: List[str]) -> Set[str]:
    """
    Extract unique registrable domains from a list of URLs.
    
    Args:
        urls: List of URLs
        
    Returns:
        Set of unique registrable domains
    """
    domains = set()
    for url in urls:
        domain = extract_registrable_domain(url)
        if domain:
            domains.add(domain)
    return domains


def check_domain_overlap(set1_urls: List[str], set2_urls: List[str]) -> tuple[Set[str], int]:
    """
    Check for domain overlap between two URL sets.
    
    Args:
        set1_urls: First set of URLs
        set2_urls: Second set of URLs
        
    Returns:
        Tuple of (overlapping domains set, overlap count)
    """
    domains1 = get_domain_set(set1_urls)
    domains2 = get_domain_set(set2_urls)
    
    overlap = domains1 & domains2
    return overlap, len(overlap)


def get_url_domain_map(urls: List[str]) -> dict[str, List[str]]:
    """
    Create a mapping from domains to URLs.
    
    Args:
        urls: List of URLs
        
    Returns:
        Dictionary mapping domains to list of URLs
    """
    domain_map = {}
    for url in urls:
        domain = extract_registrable_domain(url)
        if domain:
            if domain not in domain_map:
                domain_map[domain] = []
            domain_map[domain].append(url)
    return domain_map
