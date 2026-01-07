"""
Script to expand phishing detection dataset.
Downloads phishing URLs from PhishTank and adds legitimate URLs from top domains.
"""
import argparse
import json
import logging
import random
import time
from pathlib import Path
from typing import List, Tuple
from urllib.parse import urlparse

import pandas as pd
import requests

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DatasetExpander:
    """Expand phishing detection dataset with public sources."""
    
    # Top legitimate domains (Alexa Top 1000 subset)
    LEGITIMATE_DOMAINS = [
        "google.com", "youtube.com", "facebook.com", "baidu.com", "wikipedia.org",
        "yahoo.com", "reddit.com", "amazon.com", "twitter.com", "instagram.com",
        "linkedin.com", "netflix.com", "twitch.tv", "microsoft.com", "apple.com",
        "stackoverflow.com", "github.com", "whatsapp.com", "zoom.us", "discord.com",
        "office.com", "live.com", "bing.com", "ebay.com", "adobe.com",
        "cnn.com", "bbc.com", "nytimes.com", "forbes.com", "imdb.com",
        "espn.com", "walmart.com", "target.com", "bestbuy.com", "yelp.com",
        "paypal.com", "spotify.com", "dropbox.com", "airbnb.com", "uber.com",
        "craigslist.org", "etsy.com", "pinterest.com", "tumblr.com", "medium.com",
        "quora.com", "slideshare.net", "soundcloud.com", "vimeo.com", "flickr.com",
        "blogger.com", "wordpress.com", "wix.com", "squarespace.com", "shopify.com",
        "alibaba.com", "aliexpress.com", "taobao.com", "jd.com", "tmall.com",
        "rakuten.co.jp", "mercadolibre.com", "booking.com", "tripadvisor.com", "expedia.com",
        "mozilla.org", "gnu.org", "apache.org", "python.org", "nodejs.org",
        "java.com", "oracle.com", "ibm.com", "cisco.com", "dell.com",
        "hp.com", "intel.com", "amd.com", "nvidia.com", "samsung.com",
        "sony.com", "lg.com", "canon.com", "nikon.com", "panasonic.com",
        "bbc.co.uk", "theguardian.com", "washingtonpost.com", "reuters.com", "bloomberg.com",
        "wsj.com", "ft.com", "economist.com", "nature.com", "sciencemag.org",
        "nih.gov", "cdc.gov", "who.int", "un.org", "worldbank.org",
        "imf.org", "gov.uk", "europa.eu", "canada.ca", "australia.gov.au",
        "coursera.org", "edx.org", "khanacademy.org", "udemy.com", "udacity.com",
        "duolingo.com", "mit.edu", "stanford.edu", "harvard.edu", "oxford.ac.uk",
        "cambridge.ac.uk", "berkeley.edu", "yale.edu", "princeton.edu", "columbia.edu",
    ]
    
    # URL path variations for legitimate sites
    PATH_VARIATIONS = [
        "", "/", "/home", "/about", "/contact", "/help", "/faq",
        "/products", "/services", "/pricing", "/blog", "/news",
        "/login", "/signin", "/signup", "/register", "/account",
        "/profile", "/settings", "/dashboard", "/search", "/explore",
    ]
    
    def __init__(self):
        """Initialize dataset expander."""
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Phishing Detection Research)'
        })
    
    def fetch_phishtank_urls(self, limit: int = 1000) -> List[str]:
        """
        Fetch phishing URLs from PhishTank.
        
        Args:
            limit: Maximum number of URLs to fetch
            
        Returns:
            List of phishing URLs
        """
        logger.info("Fetching phishing URLs from PhishTank...")
        
        phishing_urls = []
        
        try:
            # PhishTank provides a JSON feed of verified phishing URLs
            url = "http://data.phishtank.com/data/online-valid.json"
            
            logger.info(f"Downloading from {url}...")
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            logger.info(f"Downloaded {len(data)} phishing entries")
            
            # Extract URLs
            for entry in data[:limit]:
                phish_url = entry.get('url', '')
                if phish_url and self._is_valid_url(phish_url):
                    phishing_urls.append(phish_url)
            
            logger.info(f"Extracted {len(phishing_urls)} valid phishing URLs")
            
        except Exception as e:
            logger.error(f"Error fetching PhishTank data: {e}")
            logger.info("Continuing with empty phishing list...")
        
        return phishing_urls
    
    def generate_legitimate_urls(self, count: int = 1000) -> List[str]:
        """
        Generate legitimate URLs from known safe domains.
        
        Args:
            count: Number of URLs to generate
            
        Returns:
            List of legitimate URLs
        """
        logger.info(f"Generating {count} legitimate URLs...")
        
        legitimate_urls = []
        
        for _ in range(count):
            # Random domain
            domain = random.choice(self.LEGITIMATE_DOMAINS)
            
            # Random scheme (80% https, 20% http)
            scheme = "https" if random.random() > 0.2 else "http"
            
            # Random path (70% with path, 30% without)
            if random.random() > 0.3:
                path = random.choice(self.PATH_VARIATIONS)
            else:
                path = ""
            
            # Construct URL
            url = f"{scheme}://{domain}{path}"
            
            # Add www prefix sometimes
            if random.random() > 0.7 and not domain.startswith("www."):
                url = f"{scheme}://www.{domain}{path}"
            
            legitimate_urls.append(url)
        
        # Remove duplicates
        legitimate_urls = list(set(legitimate_urls))
        
        logger.info(f"Generated {len(legitimate_urls)} unique legitimate URLs")
        return legitimate_urls
    
    def _is_valid_url(self, url: str) -> bool:
        """Check if URL is valid and parseable."""
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc]) and len(url) < 2048
        except:
            return False
    
    def load_existing_dataset(self, csv_path: str) -> Tuple[List[str], List[int]]:
        """
        Load existing dataset.
        
        Args:
            csv_path: Path to CSV file
            
        Returns:
            Tuple of (urls, labels)
        """
        logger.info(f"Loading existing dataset from {csv_path}...")
        
        df = pd.read_csv(csv_path)
        urls = df['url'].tolist()
        labels = df['label'].tolist()
        
        logger.info(f"Loaded {len(urls)} existing samples")
        return urls, labels
    
    def expand_dataset(
        self,
        existing_csv: str,
        output_csv: str,
        phishing_count: int = 500,
        legitimate_count: int = 500,
        use_phishtank: bool = True
    ):
        """
        Expand dataset with new URLs.
        
        Args:
            existing_csv: Path to existing dataset CSV
            output_csv: Path to save expanded dataset
            phishing_count: Number of phishing URLs to add
            legitimate_count: Number of legitimate URLs to add
            use_phishtank: Whether to fetch from PhishTank
        """
        # Load existing data
        existing_urls, existing_labels = self.load_existing_dataset(existing_csv)
        existing_set = set(existing_urls)
        
        all_urls = existing_urls.copy()
        all_labels = existing_labels.copy()
        
        # Add phishing URLs
        if use_phishtank and phishing_count > 0:
            phishing_urls = self.fetch_phishtank_urls(limit=phishing_count * 2)
            
            # Filter out existing URLs
            new_phishing = [url for url in phishing_urls if url not in existing_set][:phishing_count]
            
            all_urls.extend(new_phishing)
            all_labels.extend([1] * len(new_phishing))
            
            logger.info(f"Added {len(new_phishing)} new phishing URLs")
        
        # Add legitimate URLs
        if legitimate_count > 0:
            legitimate_urls = self.generate_legitimate_urls(legitimate_count * 2)
            
            # Filter out existing URLs
            new_legitimate = [url for url in legitimate_urls if url not in existing_set][:legitimate_count]
            
            all_urls.extend(new_legitimate)
            all_labels.extend([0] * len(new_legitimate))
            
            logger.info(f"Added {len(new_legitimate)} new legitimate URLs")
        
        # Create DataFrame and shuffle
        df = pd.DataFrame({'url': all_urls, 'label': all_labels})
        df = df.sample(frac=1, random_state=42).reset_index(drop=True)
        
        # Save
        df.to_csv(output_csv, index=False)
        
        logger.info(f"\n{'='*60}")
        logger.info(f"Dataset expansion completed!")
        logger.info(f"{'='*60}")
        logger.info(f"Original size: {len(existing_urls)} samples")
        logger.info(f"New size: {len(all_urls)} samples (+{len(all_urls) - len(existing_urls)})")
        logger.info(f"Label distribution:")
        logger.info(f"  Legitimate (0): {sum(1 for l in all_labels if l == 0)}")
        logger.info(f"  Phishing (1): {sum(1 for l in all_labels if l == 1)}")
        logger.info(f"Saved to: {output_csv}")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description='Expand phishing detection dataset')
    parser.add_argument('--input', type=str, default='data/dataset.csv',
                       help='Input dataset CSV file')
    parser.add_argument('--output', type=str, default='data/dataset_expanded.csv',
                       help='Output expanded dataset CSV file')
    parser.add_argument('--phishing', type=int, default=500,
                       help='Number of phishing URLs to add (default: 500)')
    parser.add_argument('--legitimate', type=int, default=500,
                       help='Number of legitimate URLs to add (default: 500)')
    parser.add_argument('--no-phishtank', action='store_true',
                       help='Skip PhishTank download (use generated data only)')
    
    args = parser.parse_args()
    
    expander = DatasetExpander()
    expander.expand_dataset(
        existing_csv=args.input,
        output_csv=args.output,
        phishing_count=args.phishing,
        legitimate_count=args.legitimate,
        use_phishtank=not args.no_phishtank
    )


if __name__ == '__main__':
    main()
