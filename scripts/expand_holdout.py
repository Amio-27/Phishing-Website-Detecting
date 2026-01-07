import pandas as pd
import random
import sys
sys.path.insert(0, '/home/root_seeker/Desktop/jinia')
from scripts.generate_phishing_urls import generate_phishing_urls

# Generate 50 phishing
phishing = generate_phishing_urls(100)[:50]

# Generate 50 legitimate (from different sources than training)
legitimate_domains = [
    'booking.com', 'airbnb.com', 'uber.com', 'lyft.com', 'doordash.com',
    'grubhub.com', 'yelp.com', 'tripadvisor.com', 'zillow.com', 'realtor.com',
    'indeed.com', 'glassdoor.com', 'monster.com', 'craigslist.org', 'etsy.com',
    'shopify.com', 'squarespace.com', 'wix.com', 'wordpress.org', 'medium.com',
    'quora.com', 'stackoverflow.com', 'github.com', 'gitlab.com', 'bitbucket.org',
    'slack.com', 'discord.com', 'telegram.org', 'signal.org', 'zoom.us',
    'teams.microsoft.com', 'meet.google.com', 'webex.com', 'gotomeeting.com', 'jitsi.org',
    'mozilla.org', 'firefox.com', 'chrome.google.com', 'brave.com', 'opera.com',
    'reuters.com', 'bbc.com', 'cnn.com', 'nytimes.com', 'theguardian.com',
    'economist.com', 'bloomberg.com', 'wsj.com', 'forbes.com', 'businessinsider.com'
]

legitimate = [f'https://{random.choice(legitimate_domains)}{random.choice(["", "/", "/about", "/help", "/contact"])}' for _ in range(100)]
legitimate = list(set(legitimate))[:50]

# Load existing holdout
df_holdout_old = pd.read_csv('data/holdout.csv')

# Combine
df_holdout = pd.concat([
    df_holdout_old,
    pd.DataFrame({'url': phishing, 'label': [1]*len(phishing)}),
    pd.DataFrame({'url': legitimate, 'label': [0]*len(legitimate)})
], ignore_index=True)

# Shuffle and deduplicate
df_holdout = df_holdout.drop_duplicates(subset=['url']).sample(frac=1, random_state=42).reset_index(drop=True)

# Save
df_holdout.to_csv('data/holdout.csv', index=False)

print(f'Expanded holdout set: {len(df_holdout)} samples')
print(f'  Legitimate (0): {sum(df_holdout["label"] == 0)}')
print(f'  Phishing (1): {sum(df_holdout["label"] == 1)}')
print('Saved to: data/holdout.csv')
