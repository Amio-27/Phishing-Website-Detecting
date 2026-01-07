"""
Domain-disjoint split evaluation with threshold tuning.

Creates train/val/holdout splits where no domain appears in multiple sets.
Trains RandomForest model, tunes threshold on validation set, and evaluates on holdout.
"""
import argparse
import json
import logging
import sys
import time
from pathlib import Path
from typing import Tuple, Dict, List

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.features import FeatureExtractor
from src.domain_utils import extract_registrable_domain, get_domain_set, check_domain_overlap
from experiments.utils_metrics import (
    compute_metrics, confusion_dict, bootstrap_ci, bootstrap_f1, bootstrap_roc_auc
)

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def create_domain_disjoint_split(
    df: pd.DataFrame,
    train_ratio: float = 0.6,
    val_ratio: float = 0.2,
    seed: int = 42
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Split dataset by domain ensuring no overlap.
    
    Args:
        df: DataFrame with 'url' and 'label' columns
        train_ratio: Proportion for training (default 0.6)
        val_ratio: Proportion for validation (default 0.2)
        seed: Random seed
    
    Returns:
        Tuple of (train_df, val_df, holdout_df)
    """
    np.random.seed(seed)
    
    # Extract domain for each URL
    logger.info("Extracting domains from URLs...")
    df['domain'] = df['url'].apply(extract_registrable_domain)
    df = df.dropna(subset=['domain'])  # Remove URLs where domain extraction failed
    
    # Get unique domains
    unique_domains = df['domain'].unique()
    n_domains = len(unique_domains)
    logger.info(f"Found {n_domains} unique domains")
    
    # Shuffle domains
    shuffled_domains = np.random.permutation(unique_domains)
    
    # Split domains
    train_end = int(n_domains * train_ratio)
    val_end = train_end + int(n_domains * val_ratio)
    
    train_domains = set(shuffled_domains[:train_end])
    val_domains = set(shuffled_domains[train_end:val_end])
    holdout_domains = set(shuffled_domains[val_end:])
    
    # Split data by domain
    train_df = df[df['domain'].isin(train_domains)].copy()
    val_df = df[df['domain'].isin(val_domains)].copy()
    holdout_df = df[df['domain'].isin(holdout_domains)].copy()
    
    # Verify no overlap
    overlap_train_val = train_domains & val_domains
    overlap_train_holdout = train_domains & holdout_domains
    overlap_val_holdout = val_domains & holdout_domains
    
    assert len(overlap_train_val) == 0, f"Domain overlap between train and val: {len(overlap_train_val)}"
    assert len(overlap_train_holdout) == 0, f"Domain overlap between train and holdout: {len(overlap_train_holdout)}"
    assert len(overlap_val_holdout) == 0, f"Domain overlap between val and holdout: {len(overlap_val_holdout)}"
    
    logger.info(f"Split sizes - Train: {len(train_df)}, Val: {len(val_df)}, Holdout: {len(holdout_df)}")
    logger.info(f"Domain counts - Train: {len(train_domains)}, Val: {len(val_domains)}, Holdout: {len(holdout_domains)}")
    
    return train_df, val_df, holdout_df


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


def tune_threshold(
    y_true: np.ndarray,
    y_proba: np.ndarray,
    metric: str = 'f1'
) -> Tuple[float, float]:
    """
    Find optimal classification threshold.
    
    Args:
        y_true: True labels
        y_proba: Predicted probabilities for positive class
        metric: Metric to optimize ('f1' or 'balanced')
    
    Returns:
        Tuple of (best_threshold, best_score)
    """
    thresholds = np.linspace(0.1, 0.9, 81)
    best_threshold = 0.5
    best_score = 0.0
    
    for threshold in thresholds:
        y_pred = (y_proba >= threshold).astype(int)
        
        if metric == 'f1':
            score = f1_score(y_true, y_pred, zero_division=0)
        else:  # balanced accuracy
            from sklearn.metrics import balanced_accuracy_score
            score = balanced_accuracy_score(y_true, y_pred)
        
        if score > best_score:
            best_score = score
            best_threshold = threshold
    
    return best_threshold, best_score


def main():
    parser = argparse.ArgumentParser(description='Domain-disjoint split evaluation')
    parser.add_argument('--data', type=str, default='data/dataset_large.csv',
                        help='Path to main dataset CSV')
    parser.add_argument('--holdout', type=str, default=None,
                        help='Path to separate holdout CSV (optional)')
    parser.add_argument('--report_dir', type=str, default='reports',
                        help='Directory to save reports')
    parser.add_argument('--split_dir', type=str, default='data/splits',
                        help='Directory to save split files')
    parser.add_argument('--seed', type=int, default=42,
                        help='Random seed')
    parser.add_argument('--n_estimators', type=int, default=80,
                        help='Number of trees in RandomForest')
    parser.add_argument('--max_depth', type=int, default=None,
                        help='Maximum depth of trees')
    parser.add_argument('--threshold_metric', type=str, default='f1',
                        choices=['f1', 'balanced'], help='Metric for threshold tuning')
    
    args = parser.parse_args()
    
    # Setup paths
    report_dir = Path(args.report_dir)
    report_dir.mkdir(exist_ok=True)
    split_dir = Path(args.split_dir)
    split_dir.mkdir(exist_ok=True, parents=True)
    
    # Set seed
    np.random.seed(args.seed)
    
    logger.info("=" * 80)
    logger.info("DOMAIN-DISJOINT SPLIT EVALUATION")
    logger.info("=" * 80)
    
    start_time = time.time()
    
    # Load data
    logger.info(f"Loading dataset from {args.data}")
    df_main = pd.read_csv(args.data)
    
    if args.holdout and Path(args.holdout).exists():
        logger.info(f"Loading separate holdout from {args.holdout}")
        df_holdout = pd.read_csv(args.holdout)
        # Split main data into train/val only
        df_main['domain'] = df_main['url'].apply(extract_registrable_domain)
        df_main = df_main.dropna(subset=['domain'])
        
        unique_domains = df_main['domain'].unique()
        n_domains = len(unique_domains)
        np.random.seed(args.seed)
        shuffled_domains = np.random.permutation(unique_domains)
        
        train_end = int(n_domains * 0.75)
        train_domains = set(shuffled_domains[:train_end])
        val_domains = set(shuffled_domains[train_end:])
        
        train_df = df_main[df_main['domain'].isin(train_domains)].copy()
        val_df = df_main[df_main['domain'].isin(val_domains)].copy()
        holdout_df = df_holdout.copy()
        holdout_df['domain'] = holdout_df['url'].apply(extract_registrable_domain)
        holdout_df = holdout_df.dropna(subset=['domain'])
    else:
        # Create 3-way split from main data
        train_df, val_df, holdout_df = create_domain_disjoint_split(
            df_main, train_ratio=0.6, val_ratio=0.2, seed=args.seed
        )
    
    # Verify domain disjointness
    train_domains = set(train_df['domain'].unique())
    val_domains = set(val_df['domain'].unique())
    holdout_domains = set(holdout_df['domain'].unique())
    
    overlap_count = len(train_domains & holdout_domains) + len(val_domains & holdout_domains) + len(train_domains & val_domains)
    logger.info(f"Domain overlap count: {overlap_count} (must be 0)")
    assert overlap_count == 0, "Domain overlap detected!"
    
    # Save split files
    logger.info("Saving split files...")
    train_df.to_csv(split_dir / 'train.csv', index=False)
    val_df.to_csv(split_dir / 'val.csv', index=False)
    holdout_df.to_csv(split_dir / 'holdout.csv', index=False)
    
    # Initialize feature extractor (NO HTML to keep it fast)
    logger.info("Initializing feature extractor (include_html=False)...")
    extractor = FeatureExtractor(include_host=True, include_html=False)
    
    # Extract features
    logger.info("Extracting features for train set...")
    X_train = extract_features_batch(train_df['url'].tolist(), extractor)
    y_train = train_df['label'].values
    
    logger.info("Extracting features for validation set...")
    X_val = extract_features_batch(val_df['url'].tolist(), extractor)
    y_val = val_df['label'].values
    
    logger.info("Extracting features for holdout set...")
    X_holdout = extract_features_batch(holdout_df['url'].tolist(), extractor)
    y_holdout = holdout_df['label'].values
    
    # Ensure all sets have same features
    all_features = sorted(set(X_train.columns) | set(X_val.columns) | set(X_holdout.columns))
    for feat in all_features:
        if feat not in X_train.columns:
            X_train[feat] = 0
        if feat not in X_val.columns:
            X_val[feat] = 0
        if feat not in X_holdout.columns:
            X_holdout[feat] = 0
    
    X_train = X_train[all_features]
    X_val = X_val[all_features]
    X_holdout = X_holdout[all_features]
    
    # Train model
    logger.info(f"Training RandomForest (n_estimators={args.n_estimators}, max_depth={args.max_depth})...")
    model = RandomForestClassifier(
        n_estimators=args.n_estimators,
        max_depth=args.max_depth,
        random_state=args.seed,
        n_jobs=-1
    )
    model.fit(X_train, y_train)
    
    # Predict probabilities
    y_val_proba = model.predict_proba(X_val)[:, 1]
    y_holdout_proba = model.predict_proba(X_holdout)[:, 1]
    
    # Tune threshold on validation set
    logger.info(f"Tuning threshold on validation set (metric={args.threshold_metric})...")
    best_threshold, val_score = tune_threshold(y_val, y_val_proba, metric=args.threshold_metric)
    logger.info(f"Best threshold: {best_threshold:.3f} (val {args.threshold_metric}: {val_score:.4f})")
    
    # Apply threshold to holdout
    y_holdout_pred = (y_holdout_proba >= best_threshold).astype(int)
    
    # Compute metrics on holdout
    logger.info("Computing metrics on holdout set...")
    metrics = compute_metrics(y_holdout, y_holdout_pred, y_holdout_proba)
    conf_dict = confusion_dict(y_holdout, y_holdout_pred)
    
    # Bootstrap confidence intervals
    logger.info("Computing bootstrap confidence intervals (n=1000)...")
    f1_mean, f1_lo, f1_hi = bootstrap_f1(y_holdout, y_holdout_pred, n=1000, seed=args.seed)
    auc_mean, auc_lo, auc_hi = bootstrap_roc_auc(y_holdout, y_holdout_proba, n=1000, seed=args.seed)
    
    # Build report
    report = {
        'experiment': 'domain_disjoint_split',
        'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
        'config': {
            'seed': args.seed,
            'n_estimators': args.n_estimators,
            'max_depth': args.max_depth,
            'threshold_metric': args.threshold_metric,
            'include_html': False
        },
        'data_split': {
            'train_samples': len(train_df),
            'val_samples': len(val_df),
            'holdout_samples': len(holdout_df),
            'train_domains': len(train_domains),
            'val_domains': len(val_domains),
            'holdout_domains': len(holdout_domains),
            'domain_overlap': overlap_count
        },
        'threshold_tuning': {
            'best_threshold': float(best_threshold),
            'validation_score': float(val_score)
        },
        'holdout_metrics': metrics,
        'confusion_matrix': conf_dict,
        'bootstrap_ci': {
            'f1': {'mean': f1_mean, 'ci_lower': f1_lo, 'ci_upper': f1_hi},
            'roc_auc': {'mean': auc_mean, 'ci_lower': auc_lo, 'ci_upper': auc_hi}
        },
        'runtime_seconds': time.time() - start_time
    }
    
    # Save report
    report_path = report_dir / 'domain_split.json'
    with open(report_path, 'w') as f:
        json.dump(report, f, indent=2)
    logger.info(f"Report saved to {report_path}")
    
    # Print summary
    logger.info("\n" + "=" * 80)
    logger.info("RESULTS SUMMARY")
    logger.info("=" * 80)
    logger.info(f"Threshold: {best_threshold:.3f}")
    logger.info(f"Holdout Accuracy: {metrics['accuracy']:.4f}")
    logger.info(f"Holdout Precision: {metrics['precision']:.4f}")
    logger.info(f"Holdout Recall: {metrics['recall']:.4f}")
    logger.info(f"Holdout F1: {metrics['f1']:.4f} (95% CI: [{f1_lo:.4f}, {f1_hi:.4f}])")
    logger.info(f"Holdout ROC-AUC: {metrics['roc_auc']:.4f} (95% CI: [{auc_lo:.4f}, {auc_hi:.4f}])")
    logger.info(f"Confusion Matrix: TP={conf_dict['tp']}, TN={conf_dict['tn']}, FP={conf_dict['fp']}, FN={conf_dict['fn']}")
    logger.info(f"Runtime: {report['runtime_seconds']:.2f} seconds")
    logger.info("=" * 80)
    
    return 0


if __name__ == '__main__':
    sys.exit(main())
