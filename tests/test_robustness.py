"""
Tests for robustness features: domain-disjoint splits, ablation, and adversarial stability.
"""
import pytest
import pandas as pd
from src.domain_utils import extract_registrable_domain, check_domain_overlap, get_domain_set
from src.domain_split import DomainDisjointSplitter
from src.features import FeatureExtractor
from src.adversarial import AdversarialVariantGenerator


class TestDomainExtraction:
    """Test domain extraction utility."""
    
    def test_extract_simple_domain(self):
        """Test extraction of simple domains."""
        assert extract_registrable_domain('https://www.example.com/path') == 'example.com'
        assert extract_registrable_domain('http://example.com') == 'example.com'
        assert extract_registrable_domain('https://sub.example.com/test') == 'example.com'
    
    def test_extract_two_level_tld(self):
        """Test extraction with two-level TLDs."""
        assert extract_registrable_domain('https://www.example.co.uk/path') == 'example.co.uk'
        assert extract_registrable_domain('http://test.example.ac.uk') == 'example.ac.uk'
    
    def test_extract_ip_address(self):
        """Test handling of IP addresses."""
        assert extract_registrable_domain('http://192.168.1.1/admin') == '192.168.1.1'
        assert extract_registrable_domain('https://10.0.0.1/test') == '10.0.0.1'
    
    def test_extract_invalid_url(self):
        """Test handling of invalid URLs."""
        assert extract_registrable_domain('not-a-url') is None
        assert extract_registrable_domain('') is None
    
    def test_domain_overlap_detection(self):
        """Test domain overlap detection."""
        urls1 = [
            'https://www.google.com',
            'https://www.github.com',
            'https://www.example.com'
        ]
        urls2 = [
            'https://github.com/user/repo',  # Same domain as urls1
            'https://www.amazon.com'
        ]
        
        overlap, count = check_domain_overlap(urls1, urls2)
        assert count == 1
        assert 'github.com' in overlap
    
    def test_no_domain_overlap(self):
        """Test when there's no domain overlap."""
        urls1 = ['https://www.google.com', 'https://www.example.com']
        urls2 = ['https://www.github.com', 'https://www.amazon.com']
        
        overlap, count = check_domain_overlap(urls1, urls2)
        assert count == 0
        assert len(overlap) == 0


class TestDomainDisjointSplit:
    """Test domain-disjoint splitting."""
    
    def test_split_has_no_domain_overlap(self):
        """Critical test: verify zero domain overlap across splits."""
        # Create sample dataset with multiple URLs per domain
        data = {
            'url': [
                'https://www.google.com',
                'https://www.google.com/search',
                'https://github.com',
                'https://github.com/user',
                'https://www.example.com',
                'https://example.com/path',
                'https://www.amazon.com',
                'https://amazon.com/product',
                'https://www.microsoft.com',
                'https://microsoft.com/windows',
                'https://www.apple.com',
                'https://apple.com/iphone',
                'https://www.netflix.com',
                'https://netflix.com/watch',
                'https://www.spotify.com',
                'https://spotify.com/playlist',
            ],
            'label': [0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0]
        }
        df = pd.DataFrame(data)
        
        # Split by domain
        splitter = DomainDisjointSplitter(random_state=42)
        train_df, test_df, holdout_df = splitter.split_by_domain(
            df,
            test_size=0.2,
            holdout_size=0.1
        )
        
        # Extract domain sets
        train_domains = get_domain_set(train_df['url'].tolist())
        test_domains = get_domain_set(test_df['url'].tolist())
        holdout_domains = get_domain_set(holdout_df['url'].tolist())
        
        # Verify ZERO overlap
        assert len(train_domains & test_domains) == 0, "Train-Test domain overlap detected!"
        assert len(train_domains & holdout_domains) == 0, "Train-Holdout domain overlap detected!"
        assert len(test_domains & holdout_domains) == 0, "Test-Holdout domain overlap detected!"
        
        # Verify all splits have data
        assert len(train_df) > 0
        assert len(test_df) > 0
        assert len(holdout_df) > 0
    
    def test_split_preserves_all_urls(self):
        """Test that split preserves all URLs."""
        data = {
            'url': [
                'https://www.google.com',
                'https://github.com',
                'https://www.example.com',
                'https://www.amazon.com',
                'https://www.microsoft.com',
                'https://www.apple.com',
            ],
            'label': [0, 0, 1, 0, 0, 1]
        }
        df = pd.DataFrame(data)
        
        splitter = DomainDisjointSplitter(random_state=42)
        train_df, test_df, holdout_df = splitter.split_by_domain(df)
        
        # Total URLs should match
        total_split = len(train_df) + len(test_df) + len(holdout_df)
        assert total_split == len(df)


class TestFeatureAblation:
    """Test feature ablation functionality."""
    
    def test_full_features_extraction(self):
        """Test extraction with all features."""
        extractor = FeatureExtractor(
            include_host=True,
            include_html=False,
            exclude_tld=False,
            exclude_scheme=False
        )
        
        features = extractor.extract_features('https://www.example.com/path')
        
        # Verify TLD features present
        assert 'suspicious_tld' in features
        assert 'domain_is_known_tld' in features
        
        # Verify scheme features present
        assert 'is_https' in features
    
    def test_tld_ablation_removes_features(self):
        """Test that TLD ablation removes TLD features."""
        extractor = FeatureExtractor(
            include_host=True,
            include_html=False,
            exclude_tld=True,
            exclude_scheme=False
        )
        
        features = extractor.extract_features('https://www.example.com/path')
        
        # Verify TLD features removed
        assert 'suspicious_tld' not in features
        assert 'domain_is_known_tld' not in features
        
        # Verify scheme features still present
        assert 'is_https' in features
    
    def test_scheme_ablation_removes_features(self):
        """Test that scheme ablation removes scheme features."""
        extractor = FeatureExtractor(
            include_host=True,
            include_html=False,
            exclude_tld=False,
            exclude_scheme=True
        )
        
        features = extractor.extract_features('https://www.example.com/path')
        
        # Verify scheme features removed
        assert 'is_https' not in features
        assert 'has_port' not in features
        
        # Verify TLD features still present
        assert 'suspicious_tld' in features
    
    def test_full_ablation_removes_both(self):
        """Test that both ablations work together."""
        extractor = FeatureExtractor(
            include_host=True,
            include_html=False,
            exclude_tld=True,
            exclude_scheme=True
        )
        
        features = extractor.extract_features('https://www.example.com/path')
        
        # Verify both feature sets removed
        assert 'suspicious_tld' not in features
        assert 'is_https' not in features
        
        # Verify other features still present
        assert 'url_length' in features
        assert 'num_dots' in features
    
    def test_ablation_flag_actually_reduces_feature_count(self):
        """Test that ablation flags reduce the number of features."""
        full_extractor = FeatureExtractor(exclude_tld=False, exclude_scheme=False)
        ablation_extractor = FeatureExtractor(exclude_tld=True, exclude_scheme=True)
        
        url = 'https://www.example.com/path'
        full_features = full_extractor.extract_features(url)
        ablation_features = ablation_extractor.extract_features(url)
        
        # Ablation should have fewer features
        assert len(ablation_features) < len(full_features)


class TestAdversarialGenerator:
    """Test adversarial URL variant generation."""
    
    def test_generates_variants(self):
        """Test that generator creates variants."""
        generator = AdversarialVariantGenerator()
        variants = generator.generate_variants('https://www.example.com/path')
        
        # Should generate at least original + some variants
        assert len(variants) >= 1
        assert 'original' in variants
    
    def test_variants_are_valid_urls(self):
        """Test that all generated variants are valid URLs."""
        generator = AdversarialVariantGenerator()
        variants = generator.generate_variants('https://www.example.com/path?a=1&b=2')
        
        for name, variant_url in variants.items():
            # Should start with http or https
            assert variant_url.startswith('http://') or variant_url.startswith('https://')
            # Should contain a domain
            assert '.' in variant_url
    
    def test_subdomain_variant(self):
        """Test adding subdomain variant."""
        generator = AdversarialVariantGenerator()
        variants = generator.generate_variants('https://example.com/path')
        
        # Should have variants
        assert len(variants) > 1
    
    def test_scheme_toggle(self):
        """Test scheme toggling."""
        generator = AdversarialVariantGenerator()
        variants = generator.generate_variants('https://www.example.com')
        
        if 'toggle_scheme' in variants:
            assert variants['toggle_scheme'].startswith('http://')
    
    def test_query_shuffle(self):
        """Test query parameter shuffling."""
        generator = AdversarialVariantGenerator()
        variants = generator.generate_variants('https://www.example.com?b=2&a=1')
        
        # Should have at least original
        assert 'original' in variants
    
    def test_stability_score_perfect(self):
        """Test stability score with perfect agreement."""
        generator = AdversarialVariantGenerator()
        
        predictions = {
            'original': (0, 0.9),
            'variant1': (0, 0.85),
            'variant2': (0, 0.88)
        }
        
        score = generator.calculate_stability_score(predictions)
        assert score == 1.0  # Perfect agreement
    
    def test_stability_score_partial(self):
        """Test stability score with partial agreement."""
        generator = AdversarialVariantGenerator()
        
        predictions = {
            'original': (0, 0.9),
            'variant1': (1, 0.6),  # Different prediction
            'variant2': (0, 0.85)
        }
        
        score = generator.calculate_stability_score(predictions)
        assert 0.0 < score < 1.0  # Partial agreement
    
    def test_stability_report_runs(self):
        """Test that stability reporting doesn't crash."""
        generator = AdversarialVariantGenerator()
        
        url = 'https://www.example.com'
        variants = generator.generate_variants(url)
        
        # Simulate predictions
        predictions = {name: (0, 0.9) for name in variants.keys()}
        
        score = generator.calculate_stability_score(predictions)
        assert 0.0 <= score <= 1.0
