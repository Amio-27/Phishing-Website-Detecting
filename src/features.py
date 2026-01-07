"""
Feature extraction module for phishing detection.
Extracts URL lexical features, host-based features, and optional HTML features.
"""
import re
import tldextract
from urllib.parse import urlparse, parse_qs
from typing import Dict, Optional
import numpy as np
from src.utils import safe_http_fetch, parse_html_safe
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FeatureExtractor:
    """Extract features from URLs for phishing detection."""
    
    def __init__(
        self,
        include_host: bool = True,
        include_html: bool = False,
        exclude_tld: bool = False,
        exclude_scheme: bool = False
    ):
        """
        Initialize feature extractor.
        
        Args:
            include_host: Whether to include host-based features
            include_html: Whether to include HTML content features
            exclude_tld: Whether to exclude TLD-related features (for ablation)
            exclude_scheme: Whether to exclude HTTPS/scheme features (for ablation)
        """
        self.include_host = include_host
        self.include_html = include_html
        self.exclude_tld = exclude_tld
        self.exclude_scheme = exclude_scheme
    
    def extract_features(self, url: str) -> Dict[str, float]:
        """
        Extract all features from a URL.
        
        Args:
            url: URL string to analyze
        
        Returns:
            Dictionary of feature names and values
        """
        features = {}
        
        # URL Lexical Features (always included)
        features.update(self._extract_lexical_features(url))
        
        # Host-based features (optional)
        if self.include_host:
            features.update(self._extract_host_features(url))
        
        # HTML content features (optional)
        if self.include_html:
            html_features = self._extract_html_features(url)
            if html_features:
                features.update(html_features)
        
        # Apply feature ablation
        if self.exclude_tld:
            # Remove TLD-related features
            tld_features = ['suspicious_tld', 'domain_is_known_tld', 'domain_has_suffix']
            for feat in tld_features:
                features.pop(feat, None)
        
        if self.exclude_scheme:
            # Remove scheme-related features
            scheme_features = ['is_https', 'has_port']
            for feat in scheme_features:
                features.pop(feat, None)
        
        return features
    
    def _extract_lexical_features(self, url: str) -> Dict[str, float]:
        """Extract URL lexical features."""
        features = {}
        
        try:
            parsed = urlparse(url)
            ext = tldextract.extract(url)
            
            # Basic URL metrics
            features['url_length'] = len(url)
            features['domain_length'] = len(ext.domain)
            features['path_length'] = len(parsed.path)
            features['query_length'] = len(parsed.query) if parsed.query else 0
            
            # Character counts
            features['num_dots'] = url.count('.')
            features['num_hyphens'] = url.count('-')
            features['num_underscores'] = url.count('_')
            features['num_slashes'] = url.count('/')
            features['num_digits'] = sum(c.isdigit() for c in url)
            features['num_params'] = len(parse_qs(parsed.query))
            
            # Suspicious patterns
            features['has_ip'] = float(self._has_ip_address(url))
            features['has_at_symbol'] = float('@' in url)
            features['has_double_slash_redirect'] = float('//' in parsed.path)
            features['has_dash_in_domain'] = float('-' in ext.domain)
            
            # HTTPS and port
            features['is_https'] = float(parsed.scheme == 'https')
            features['has_port'] = float(bool(parsed.port))
            
            # Subdomain metrics
            subdomains = ext.subdomain.split('.') if ext.subdomain else []
            features['num_subdomains'] = len([s for s in subdomains if s])
            features['subdomain_length'] = len(ext.subdomain) if ext.subdomain else 0
            
            # Suspicious words (common in phishing)
            suspicious_words = ['secure', 'account', 'update', 'login', 'verify', 
                                'bank', 'confirm', 'suspend', 'restrict']
            features['num_suspicious_words'] = sum(
                word in url.lower() for word in suspicious_words
            )
            
            # Entropy (randomness measure)
            features['url_entropy'] = self._calculate_entropy(url)
            
            # Special characters ratio
            special_chars = sum(not c.isalnum() for c in url)
            features['special_char_ratio'] = special_chars / len(url) if len(url) > 0 else 0
            
            # Domain in suspicious TLDs
            suspicious_tlds = ['.tk', '.ml', '.ga', '.cf', '.gq', '.zip', '.xyz']
            features['suspicious_tld'] = float(any(url.endswith(tld) for tld in suspicious_tlds))
            
        except Exception as e:
            logger.error(f"Error extracting lexical features: {e}")
            # Return zeros for all features on error
            return {k: 0.0 for k in self._get_lexical_feature_names()}
        
        return features
    
    def _extract_host_features(self, url: str) -> Dict[str, float]:
        """Extract host-based features (DNS, WHOIS-like)."""
        features = {}
        
        try:
            parsed = urlparse(url)
            ext = tldextract.extract(url)
            
            # Domain age estimation (simplified - would need WHOIS in production)
            # Here we use heuristics
            features['domain_has_suffix'] = float(bool(ext.suffix))
            features['domain_is_known_tld'] = float(
                ext.suffix in ['com', 'org', 'net', 'edu', 'gov']
            )
            
            # Hostname characteristics
            hostname = parsed.hostname or ''
            features['hostname_length'] = len(hostname)
            features['has_www'] = float(hostname.startswith('www.'))
            
            # URL shortening services
            shorteners = ['bit.ly', 'tinyurl.com', 't.co', 'goo.gl', 'ow.ly']
            features['is_shortened'] = float(any(s in hostname for s in shorteners))
            
        except Exception as e:
            logger.error(f"Error extracting host features: {e}")
            return {k: 0.0 for k in self._get_host_feature_names()}
        
        return features
    
    def _extract_html_features(self, url: str) -> Optional[Dict[str, float]]:
        """Extract HTML content features."""
        features = {}
        
        try:
            # Safely fetch HTML content
            html_content, error = safe_http_fetch(url)
            
            if error or not html_content:
                logger.warning(f"Could not fetch HTML for {url}: {error}")
                return {k: 0.0 for k in self._get_html_feature_names()}
            
            # Parse HTML
            soup = parse_html_safe(html_content)
            if not soup:
                return {k: 0.0 for k in self._get_html_feature_names()}
            
            # Form analysis
            forms = soup.find_all('form')
            features['num_forms'] = len(forms)
            features['has_password_field'] = float(bool(soup.find('input', {'type': 'password'})))
            features['has_hidden_fields'] = float(bool(soup.find('input', {'type': 'hidden'})))
            
            # External resources
            links = soup.find_all('a', href=True)
            scripts = soup.find_all('script', src=True)
            images = soup.find_all('img', src=True)
            
            features['num_links'] = len(links)
            features['num_scripts'] = len(scripts)
            features['num_images'] = len(images)
            
            # External links ratio
            parsed = urlparse(url)
            external_links = sum(
                1 for link in links 
                if link.get('href', '').startswith(('http://', 'https://'))
                and parsed.netloc not in link['href']
            )
            features['external_links_ratio'] = (
                external_links / len(links) if len(links) > 0 else 0
            )
            
            # Meta tags
            features['has_favicon'] = float(bool(
                soup.find('link', rel='icon') or soup.find('link', rel='shortcut icon')
            ))
            features['has_title'] = float(bool(soup.find('title')))
            
            # Suspicious patterns in HTML
            html_lower = html_content.lower()
            features['has_popup'] = float('popup' in html_lower or 'alert(' in html_lower)
            features['has_iframe'] = float(bool(soup.find('iframe')))
            
        except Exception as e:
            logger.error(f"Error extracting HTML features: {e}")
            return {k: 0.0 for k in self._get_html_feature_names()}
        
        return features
    
    def _has_ip_address(self, url: str) -> bool:
        """Check if URL contains an IP address."""
        ip_pattern = re.compile(
            r'(\d{1,3}\.){3}\d{1,3}'
        )
        return bool(ip_pattern.search(url))
    
    def _calculate_entropy(self, text: str) -> float:
        """Calculate Shannon entropy of text."""
        if not text:
            return 0.0
        
        # Character frequency
        freq = {}
        for char in text:
            freq[char] = freq.get(char, 0) + 1
        
        # Calculate entropy
        entropy = 0.0
        length = len(text)
        for count in freq.values():
            probability = count / length
            entropy -= probability * np.log2(probability)
        
        return entropy
    
    def _get_lexical_feature_names(self) -> list:
        """Get list of lexical feature names."""
        return [
            'url_length', 'domain_length', 'path_length', 'query_length',
            'num_dots', 'num_hyphens', 'num_underscores', 'num_slashes',
            'num_digits', 'num_params', 'has_ip', 'has_at_symbol',
            'has_double_slash_redirect', 'has_dash_in_domain', 'is_https',
            'has_port', 'num_subdomains', 'subdomain_length',
            'num_suspicious_words', 'url_entropy', 'special_char_ratio',
            'suspicious_tld'
        ]
    
    def _get_host_feature_names(self) -> list:
        """Get list of host feature names."""
        return [
            'domain_has_suffix', 'domain_is_known_tld', 'hostname_length',
            'has_www', 'is_shortened'
        ]
    
    def _get_html_feature_names(self) -> list:
        """Get list of HTML feature names."""
        return [
            'num_forms', 'has_password_field', 'has_hidden_fields',
            'num_links', 'num_scripts', 'num_images', 'external_links_ratio',
            'has_favicon', 'has_title', 'has_popup', 'has_iframe'
        ]
    
    def get_feature_names(self) -> list:
        """Get all feature names based on configuration."""
        features = self._get_lexical_feature_names()
        
        if self.include_host:
            features.extend(self._get_host_feature_names())
        
        if self.include_html:
            features.extend(self._get_html_feature_names())
        
        return features
