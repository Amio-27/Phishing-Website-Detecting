"""
Robustness evaluation for phishing detection.

Tests model stability by generating URL variants without network calls:
- Scheme toggling (http <-> https)
- www prefix addition/removal
- Query parameter reordering
- Trailing slash addition/removal

Computes per-URL and aggregate stability metrics.
"""
import argparse
import json
import logging
import sys
import time
from pathlib import Path
from typing import List, Tuple
from urllib.parse import urlparse, parse_qs, urlencode, urlunparse

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.features import FeatureExtractor

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def generate_url_variants(url: str) -> List[str]:
    """
    Generate URL variants without network calls.
    
    Args:
        url: Original URL
    
    Returns:
        List of URL variants (including original)
    """
    variants = []
    
    try:
        parsed = urlparse(url)
        
        # Original
        variants.append(url)
        
        # Scheme toggle (http <-> https)
        if parsed.scheme == 'http':
            new_parsed = parsed._replace(scheme='https')
            variants.append(urlunparse(new_parsed))
        elif parsed.scheme == 'https':
            new_parsed = parsed._replace(scheme='http')
            variants.append(urlunparse(new_parsed))
        
        # www toggle
        netloc = parsed.netloc
        if netloc.startswith('www.'):
            # Remove www
            new_netloc = netloc[4:]
            new_parsed = parsed._replace(netloc=new_netloc)
            variants.append(urlunparse(new_parsed))
        else:
            # Add www
            new_netloc = 'www.' + netloc
            new_parsed = parsed._replace(netloc=new_netloc)
            variants.append(urlunparse(new_parsed))
        
        # Query parameter reordering (if query exists)
        if parsed.query:
            params = parse_qs(parsed.query, keep_blank_values=True)
            if len(params) > 1:
                # Sort parameters in reverse order
                sorted_params = sorted(params.items(), reverse=True)
                new_query = urlencode([(k, v[0]) for k, v in sorted_params])
                new_parsed = parsed._replace(query=new_query)
                variants.append(urlunparse(new_parsed))
        
        # Trailing slash toggle
        path = parsed.path
        if path and path.endswith('/'):
            # Remove trailing slash
            new_path = path.rstrip('/')
            new_parsed = parsed._replace(path=new_path)
            variants.append(urlunparse(new_parsed))
        elif path and not path.endswith('/'):
            # Add trailing slash
            new_path = path + '/'
            new_parsed = parsed._replace(path=new_path)
            variants.append(urlunparse(new_parsed))
        
    except Exception as e:
        logger.warning(f"Failed to generate variants for {url}: {e}")
    
    # Remove duplicates while preserving order
    seen = set()
    unique_variants = []
    for v in variants:
        if v not in seen:
            seen.add(v)
            unique_variants.append(v)
    
    return unique_variants


def compute_stability(original_pred: int, variant_preds: List[int]) -> float:
    """
    Compute stability as % of variants with same prediction as original.
    
    Args:
        original_pred: Prediction for original URL
        variant_preds: Predictions for variants (excluding original)
    
    Returns:
        Stability score between 0 and 1
    """
    if not variant_preds:
        return 1.0  # No variants means perfectly stable
    
    matching = sum(1 for pred in variant_preds if pred == original_pred)
    return matching / len(variant_preds)


def extract_features_batch(urls: List[str], extractor: FeatureExtractor) -> pd.DataFrame:
    """Extract features for a batch of URLs."""
    features_list = []
    for url in urls:
        try:
            features = extractor.extract_features(url)
            features_list.append(features)
        except Exception as e:
            logger.warning(f"Failed to extract features for {url}: {e}")
            features_list.append({})
    
    return pd.DataFrame(features_list).fillna(0)


def main():
    parser = argparse.ArgumentParser(description='Robustness evaluation')
    parser.add_argument('--split_dir', type=str, default='data/splits',
                        help='Directory with split files')
    parser.add_argument('--report_dir', type=str, default='reports',
                        help='Directory to save reports')
    parser.add_argument('--seed', type=int, default=42,
                        help='Random seed')
    parser.add_argument('--n_estimators', type=int, default=80,
                        help='Number of trees for RandomForest')
    parser.add_argument('--sample_size', type=int, default=50,
                        help='Number of URLs to sample for robustness test')
    
    args = parser.parse_args()
    
    # Setup paths
    split_dir = Path(args.split_dir)
    report_dir = Path(args.report_dir)
    report_dir.mkdir(exist_ok=True)
    
    # Set seed
    np.random.seed(args.seed)
    
    logger.info("=" * 80)
    logger.info("ROBUSTNESS EVALUATION")
    logger.info("=" * 80)
    
    start_time = time.time()
    
    # Load splits
    logger.info(f"Loading splits from {split_dir}")
    train_path = split_dir / 'train.csv'
    val_path = split_dir / 'val.csv'
    holdout_path = split_dir / 'holdout.csv'
    
    if not all([train_path.exists(), val_path.exists(), holdout_path.exists()]):
        logger.error("Split files not found. Run domain_split_eval.py first.")
        return 1
    
    train_df = pd.read_csv(train_path)
    val_df = pd.read_csv(val_path)
    holdout_df = pd.read_csv(holdout_path)
    
    # Combine train and val for training
    train_full_df = pd.concat([train_df, val_df], ignore_index=True)
    
    # Sample from holdout
    if len(holdout_df) > args.sample_size:
        sample_df = holdout_df.sample(n=args.sample_size, random_state=args.seed)
    else:
        sample_df = holdout_df
    
    logger.info(f"Sampled {len(sample_df)} URLs for robustness test")
    
    # Initialize feature extractor
    logger.info("Initializing feature extractor (include_html=False)...")
    extractor = FeatureExtractor(include_host=True, include_html=False)
    
    # Extract features for training
    logger.info("Extracting features for training set...")
    X_train = extract_features_batch(train_full_df['url'].tolist(), extractor)
    y_train = train_full_df['label'].values
    
    # Train model
    logger.info(f"Training RandomForest (n_estimators={args.n_estimators})...")
    model = RandomForestClassifier(
        n_estimators=args.n_estimators,
        random_state=args.seed,
        n_jobs=-1
    )
    model.fit(X_train, y_train)
    
    # Evaluate robustness on sample
    logger.info("Generating variants and evaluating stability...")
    results = []
    
    for idx, row in sample_df.iterrows():
        url = row['url']
        true_label = row['label']
        
        # Generate variants
        variants = generate_url_variants(url)
        
        if len(variants) <= 1:
            # No meaningful variants generated
            continue
        
        # Extract features for all variants
        all_urls = variants
        X_all = extract_features_batch(all_urls, extractor)
        
        # Ensure same features as training
        for feat in X_train.columns:
            if feat not in X_all.columns:
                X_all[feat] = 0
        X_all = X_all[X_train.columns]
        
        # Predict
        preds = model.predict(X_all)
        
        # Compute stability
        original_pred = preds[0]
        variant_preds = preds[1:].tolist()
        stability = compute_stability(original_pred, variant_preds)
        
        results.append({
            'url': url,
            'true_label': int(true_label),
            'predicted_label': int(original_pred),
            'num_variants': len(variants) - 1,
            'stability': stability
        })
    
    # Aggregate statistics
    stabilities = [r['stability'] for r in results]
    mean_stability = np.mean(stabilities)
    median_stability = np.median(stabilities)
    fully_stable_pct = sum(1 for s in stabilities if s == 1.0) / len(stabilities) * 100
    
    # Build report
    report = {
        'experiment': 'robustness_evaluation',
        'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
        'config': {
            'seed': args.seed,
            'n_estimators': args.n_estimators,
            'sample_size': args.sample_size,
            'include_html': False
        },
        'summary': {
            'num_urls_tested': len(results),
            'mean_stability': float(mean_stability),
            'median_stability': float(median_stability),
            'fully_stable_percent': float(fully_stable_pct)
        },
        'per_url_results': results,
        'runtime_seconds': time.time() - start_time
    }
    
    # Save report
    report_path = report_dir / 'robustness.json'
    with open(report_path, 'w') as f:
        json.dump(report, f, indent=2)
    logger.info(f"Report saved to {report_path}")
    
    # Print summary
    logger.info("\n" + "=" * 80)
    logger.info("RESULTS SUMMARY")
    logger.info("=" * 80)
    logger.info(f"URLs tested: {len(results)}")
    logger.info(f"Mean stability: {mean_stability:.4f}")
    logger.info(f"Median stability: {median_stability:.4f}")
    logger.info(f"Fully stable URLs: {fully_stable_pct:.2f}%")
    logger.info(f"Runtime: {report['runtime_seconds']:.2f} seconds")
    logger.info("=" * 80)
    
    return 0


if __name__ == '__main__':
    sys.exit(main())
