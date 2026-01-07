"""
Adversarial URL variant generator for stability testing.
Generates semantically similar URL variants to test prediction robustness.
"""
import re
from urllib.parse import urlparse, parse_qs, urlencode, urlunparse
from typing import List, Dict, Tuple
import logging

logger = logging.getLogger(__name__)


class AdversarialVariantGenerator:
    """
    Generate adversarial URL variants to test model stability.
    
    Variants should be semantically similar but may fool unstable models.
    """
    
    def __init__(self):
        """Initialize the generator."""
        self.benign_subdomains = ['www', 'web', 'portal', 'app', 'secure', 'my']
    
    def generate_variants(self, url: str) -> Dict[str, str]:
        """
        Generate all variants for a URL.
        
        Args:
            url: Original URL
            
        Returns:
            Dictionary mapping variant name to variant URL
        """
        variants = {}
        
        try:
            # Original URL
            variants['original'] = url
            
            # Add benign subdomain
            subdomain_variant = self._add_benign_subdomain(url)
            if subdomain_variant and subdomain_variant != url:
                variants['add_subdomain'] = subdomain_variant
            
            # Change path/query order
            query_variant = self._shuffle_query_params(url)
            if query_variant and query_variant != url:
                variants['shuffle_query'] = query_variant
            
            # Toggle http <-> https (if allowed)
            scheme_variant = self._toggle_scheme(url)
            if scheme_variant and scheme_variant != url:
                variants['toggle_scheme'] = scheme_variant
            
            # Add trailing slash
            slash_variant = self._add_trailing_slash(url)
            if slash_variant and slash_variant != url:
                variants['add_slash'] = slash_variant
            
            # Remove www if present
            no_www_variant = self._remove_www(url)
            if no_www_variant and no_www_variant != url:
                variants['remove_www'] = no_www_variant
            
            # Add www if not present
            add_www_variant = self._add_www(url)
            if add_www_variant and add_www_variant != url:
                variants['add_www'] = add_www_variant
                
        except Exception as e:
            logger.warning(f"Failed to generate variants for {url}: {e}")
        
        return variants
    
    def _add_benign_subdomain(self, url: str) -> str:
        """Add a benign subdomain to the URL."""
        try:
            parsed = urlparse(url)
            hostname = parsed.hostname
            
            if not hostname or self._is_ip_address(hostname):
                return url
            
            # Add 'www' subdomain if not present
            if not hostname.startswith('www.'):
                new_hostname = f'www.{hostname}'
                new_netloc = parsed.netloc.replace(hostname, new_hostname)
                return urlunparse((
                    parsed.scheme,
                    new_netloc,
                    parsed.path,
                    parsed.params,
                    parsed.query,
                    parsed.fragment
                ))
            
            return url
        except:
            return url
    
    def _shuffle_query_params(self, url: str) -> str:
        """Shuffle query parameters (sorted order)."""
        try:
            parsed = urlparse(url)
            
            if not parsed.query:
                return url
            
            # Parse query parameters
            params = parse_qs(parsed.query, keep_blank_values=True)
            
            # Sort parameters alphabetically (different order)
            sorted_params = sorted(params.items())
            
            # Reconstruct query string
            new_query = urlencode([(k, v[0]) for k, v in sorted_params])
            
            return urlunparse((
                parsed.scheme,
                parsed.netloc,
                parsed.path,
                parsed.params,
                new_query,
                parsed.fragment
            ))
        except:
            return url
    
    def _toggle_scheme(self, url: str) -> str:
        """Toggle between http and https."""
        try:
            parsed = urlparse(url)
            
            if parsed.scheme == 'http':
                new_scheme = 'https'
            elif parsed.scheme == 'https':
                new_scheme = 'http'
            else:
                return url
            
            return urlunparse((
                new_scheme,
                parsed.netloc,
                parsed.path,
                parsed.params,
                parsed.query,
                parsed.fragment
            ))
        except:
            return url
    
    def _add_trailing_slash(self, url: str) -> str:
        """Add trailing slash to path if not present."""
        try:
            parsed = urlparse(url)
            
            if parsed.path and not parsed.path.endswith('/'):
                new_path = parsed.path + '/'
                return urlunparse((
                    parsed.scheme,
                    parsed.netloc,
                    new_path,
                    parsed.params,
                    parsed.query,
                    parsed.fragment
                ))
            
            return url
        except:
            return url
    
    def _remove_www(self, url: str) -> str:
        """Remove www subdomain if present."""
        try:
            parsed = urlparse(url)
            hostname = parsed.hostname
            
            if hostname and hostname.startswith('www.'):
                new_hostname = hostname[4:]  # Remove 'www.'
                new_netloc = parsed.netloc.replace(hostname, new_hostname)
                return urlunparse((
                    parsed.scheme,
                    new_netloc,
                    parsed.path,
                    parsed.params,
                    parsed.query,
                    parsed.fragment
                ))
            
            return url
        except:
            return url
    
    def _add_www(self, url: str) -> str:
        """Add www subdomain if not present."""
        try:
            parsed = urlparse(url)
            hostname = parsed.hostname
            
            if hostname and not hostname.startswith('www.') and not self._is_ip_address(hostname):
                new_hostname = f'www.{hostname}'
                new_netloc = parsed.netloc.replace(hostname, new_hostname)
                return urlunparse((
                    parsed.scheme,
                    new_netloc,
                    parsed.path,
                    parsed.params,
                    parsed.query,
                    parsed.fragment
                ))
            
            return url
        except:
            return url
    
    def _is_ip_address(self, hostname: str) -> bool:
        """Check if hostname is an IP address."""
        return bool(re.match(r'^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$', hostname))
    
    def calculate_stability_score(
        self,
        predictions: Dict[str, Tuple[int, float]]
    ) -> float:
        """
        Calculate stability score for predictions across variants.
        
        Args:
            predictions: Dict mapping variant name to (prediction, confidence)
            
        Returns:
            Stability score between 0 and 1 (1 = perfectly stable)
        """
        if len(predictions) < 2:
            return 1.0
        
        # Extract predictions
        preds = [pred for pred, _ in predictions.values()]
        
        # Calculate agreement rate
        original_pred = preds[0]  # Assuming first is original
        agreements = sum(1 for p in preds if p == original_pred)
        
        stability = agreements / len(preds)
        return stability
