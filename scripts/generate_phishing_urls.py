"""
Generate realistic synthetic phishing URLs for training.
"""
import random
from typing import List

# Common brand names targeted in phishing
BRAND_NAMES = [
    "paypal", "amazon", "microsoft", "apple", "google", "facebook",
    "netflix", "spotify", "linkedin", "instagram", "twitter", "ebay",
    "alibaba", "yahoo", "adobe", "dropbox", "github", "zoom",
    "whatsapp", "telegram", "discord", "slack", "office365", "outlook",
    "banking", "bank", "chase", "wellsfargo", "citibank", "hsbc",
    "dhl", "fedex", "ups", "usps", "americanexpress", "visa"
]

# Suspicious TLDs commonly used in phishing
SUSPICIOUS_TLDS = [
    ".tk", ".ml", ".ga", ".cf", ".gq", ".xyz", ".top", ".club",
    ".online", ".site", ".space", ".info", ".biz", ".pw", ".cc"
]

# Common phishing URL patterns
PHISHING_PATTERNS = [
    "{brand}-verify{tld}",
    "{brand}-secure{tld}",
    "{brand}-account{tld}",
    "{brand}-login{tld}",
    "{brand}-support{tld}",
    "secure-{brand}{tld}",
    "verify-{brand}{tld}",
    "update-{brand}{tld}",
    "{brand}online{tld}",
    "{brand}security{tld}",
    "{brand}help{tld}",
    "{brand}-update{tld}",
    "{brand}1{tld}",
    "{brand}0{tld}",
    "{brand}247{tld}",
    "my{brand}{tld}",
    "signin-{brand}{tld}",
]

# Typosquatting variations
def generate_typo(brand: str) -> str:
    """Generate typosquatting variation."""
    variations = []
    
    # Character substitution (l->1, o->0, etc.)
    subs = {"o": "0", "l": "1", "i": "1", "a": "@", "e": "3", "s": "5"}
    for old, new in subs.items():
        if old in brand:
            variations.append(brand.replace(old, new))
    
    # Double letter
    if len(brand) > 3:
        pos = random.randint(0, len(brand) - 1)
        variations.append(brand[:pos] + brand[pos] + brand[pos:])
    
    # Missing letter
    if len(brand) > 4:
        pos = random.randint(1, len(brand) - 2)
        variations.append(brand[:pos] + brand[pos+1:])
    
    # Add hyphen
    if len(brand) > 4:
        pos = random.randint(1, len(brand) - 1)
        variations.append(brand[:pos] + "-" + brand[pos:])
    
    return random.choice(variations) if variations else brand


# Suspicious paths
PHISHING_PATHS = [
    "/login", "/signin", "/verify", "/update", "/confirm",
    "/secure", "/account", "/billing", "/payment", "/reset",
    "/suspended", "/locked", "/verification", "/authenticate",
    "/restore", "/recovery", "/activate", "/renew"
]

# Suspicious query parameters
PHISHING_PARAMS = [
    "?id=", "?user=", "?email=", "?verify=", "?token=",
    "?session=", "?account=", "?redirect="
]


def generate_phishing_urls(count: int = 500) -> List[str]:
    """Generate synthetic phishing URLs."""
    urls = []
    
    for _ in range(count):
        brand = random.choice(BRAND_NAMES)
        tld = random.choice(SUSPICIOUS_TLDS)
        pattern = random.choice(PHISHING_PATTERNS)
        
        # 30% chance of typosquatting
        if random.random() < 0.3:
            brand = generate_typo(brand)
        
        # Generate domain
        domain = pattern.format(brand=brand, tld=tld)
        
        # 70% http, 30% https (phishing often uses http)
        scheme = "http" if random.random() < 0.7 else "https"
        
        url = f"{scheme}://{domain}"
        
        # Add path (80% of time)
        if random.random() < 0.8:
            url += random.choice(PHISHING_PATHS)
        
        # Add query params (30% of time)
        if random.random() < 0.3:
            param = random.choice(PHISHING_PARAMS)
            url += param + "".join(random.choices("0123456789abcdef", k=8))
        
        # IP-based URLs (10% of time)
        if random.random() < 0.1:
            ip = f"{random.randint(1,223)}.{random.randint(0,255)}.{random.randint(0,255)}.{random.randint(0,255)}"
            path = random.choice(PHISHING_PATHS)
            url = f"http://{ip}{path}"
        
        # URLs with @ symbol (5% of time)
        if random.random() < 0.05:
            fake_domain = random.choice(["google.com", "paypal.com", "amazon.com"])
            real_domain = f"{brand}{random.choice(SUSPICIOUS_TLDS)}"
            url = f"http://{fake_domain}@{real_domain}/login"
        
        # Extremely long URLs (5% of time)
        if random.random() < 0.05:
            padding = "a" * random.randint(50, 150)
            url += f"/{padding}"
        
        urls.append(url)
    
    return list(set(urls))  # Remove duplicates


if __name__ == "__main__":
    import pandas as pd
    import sys
    
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    output = sys.argv[2] if len(sys.argv) > 2 else "phishing_urls.csv"
    
    print(f"Generating {count} phishing URLs...")
    urls = generate_phishing_urls(count * 2)[:count]
    
    df = pd.DataFrame({'url': urls, 'label': [1] * len(urls)})
    df.to_csv(output, index=False)
    
    print(f"Generated {len(urls)} unique phishing URLs")
    print(f"Saved to {output}")
    print(f"\nSample URLs:")
    for url in random.sample(urls, min(10, len(urls))):
        print(f"  {url}")
