"""
Feature ablation study.

Evaluates model performance with different feature configurations:
1. Full features (baseline)
2. Exclude TLD-related features
3. Exclude scheme-related features

Uses the same splits and model settings for fair comparison.
"""
import argparse
import json
import logging
import sys
import time
from pathlib import Path
from typing import Dict, List

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.features import FeatureExtractor
from experiments.utils_metrics import compute_metrics, confusion_dict

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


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


def identify_feature_types(feature_names: List[str]) -> Dict[str, List[str]]:
    """
    Identify which features belong to which category.
    
    Args:
        feature_names: List of all feature names
    
    Returns:
        Dictionary mapping category to list of feature names
    """
    tld_features = []
    scheme_features = []
    
    tld_keywords = ['tld', 'domain_is_known_tld', 'domain_has_suffix', 'suspicious_tld']
    scheme_keywords = ['https', 'scheme', 'port']
    
    for feat in feature_names:
        feat_lower = feat.lower()
        
        # Check TLD-related
        if any(keyword in feat_lower for keyword in tld_keywords):
            tld_features.append(feat)
        
        # Check scheme-related
        if any(keyword in feat_lower for keyword in scheme_keywords):
            scheme_features.append(feat)
    
    return {
        'tld': tld_features,
        'scheme': scheme_features
    }


def train_and_evaluate_ablation(
    config_name: str,
    X_train: pd.DataFrame,
    y_train: np.ndarray,
    X_test: pd.DataFrame,
    y_test: np.ndarray,
    n_estimators: int,
    seed: int
) -> Dict:
    """Train and evaluate with specific feature configuration."""
    start_time = time.time()
    
    logger.info(f"Training with {config_name} (features: {X_train.shape[1]})...")
    
    model = RandomForestClassifier(
        n_estimators=n_estimators,
        random_state=seed,
        n_jobs=-1
    )
    model.fit(X_train, y_train)
    
    # Predict
    y_pred = model.predict(X_test)
    y_proba = model.predict_proba(X_test)[:, 1]
    
    # Compute metrics
    metrics = compute_metrics(y_test, y_pred, y_proba)
    conf = confusion_dict(y_test, y_pred)
    
    runtime = time.time() - start_time
    
    result = {
        'configuration': config_name,
        'num_features': X_train.shape[1],
        'metrics': metrics,
        'confusion': conf,
        'runtime_seconds': runtime
    }
    
    logger.info(f"{config_name} - F1: {metrics['f1']:.4f}, Accuracy: {metrics['accuracy']:.4f}")
    
    return result


def main():
    parser = argparse.ArgumentParser(description='Feature ablation study')
    parser.add_argument('--split_dir', type=str, default='data/splits',
                        help='Directory with split files')
    parser.add_argument('--report_dir', type=str, default='reports',
                        help='Directory to save reports')
    parser.add_argument('--seed', type=int, default=42,
                        help='Random seed')
    parser.add_argument('--n_estimators', type=int, default=80,
                        help='Number of trees for RandomForest')
    
    args = parser.parse_args()
    
    # Setup paths
    split_dir = Path(args.split_dir)
    report_dir = Path(args.report_dir)
    report_dir.mkdir(exist_ok=True)
    
    # Set seed
    np.random.seed(args.seed)
    
    logger.info("=" * 80)
    logger.info("FEATURE ABLATION STUDY")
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
    
    # Combine train and val
    train_full_df = pd.concat([train_df, val_df], ignore_index=True)
    
    logger.info(f"Train+Val: {len(train_full_df)}, Holdout: {len(holdout_df)}")
    
    # Configuration 1: Full features
    logger.info("\n--- Configuration 1: Full features ---")
    extractor_full = FeatureExtractor(
        include_host=True,
        include_html=False,
        exclude_tld=False,
        exclude_scheme=False
    )
    
    X_train_full = extract_features_batch(train_full_df['url'].tolist(), extractor_full)
    y_train = train_full_df['label'].values
    X_test_full = extract_features_batch(holdout_df['url'].tolist(), extractor_full)
    y_test = holdout_df['label'].values
    
    # Ensure same features
    all_features_full = sorted(set(X_train_full.columns) | set(X_test_full.columns))
    for feat in all_features_full:
        if feat not in X_train_full.columns:
            X_train_full[feat] = 0
        if feat not in X_test_full.columns:
            X_test_full[feat] = 0
    X_train_full = X_train_full[all_features_full]
    X_test_full = X_test_full[all_features_full]
    
    # Identify feature types
    feature_types = identify_feature_types(all_features_full)
    logger.info(f"TLD-related features: {feature_types['tld']}")
    logger.info(f"Scheme-related features: {feature_types['scheme']}")
    
    result_full = train_and_evaluate_ablation(
        'Full features',
        X_train_full, y_train, X_test_full, y_test,
        args.n_estimators, args.seed
    )
    
    # Configuration 2: Exclude TLD features
    logger.info("\n--- Configuration 2: Exclude TLD features ---")
    extractor_no_tld = FeatureExtractor(
        include_host=True,
        include_html=False,
        exclude_tld=True,
        exclude_scheme=False
    )
    
    X_train_no_tld = extract_features_batch(train_full_df['url'].tolist(), extractor_no_tld)
    X_test_no_tld = extract_features_batch(holdout_df['url'].tolist(), extractor_no_tld)
    
    # Ensure same features
    all_features_no_tld = sorted(set(X_train_no_tld.columns) | set(X_test_no_tld.columns))
    for feat in all_features_no_tld:
        if feat not in X_train_no_tld.columns:
            X_train_no_tld[feat] = 0
        if feat not in X_test_no_tld.columns:
            X_test_no_tld[feat] = 0
    X_train_no_tld = X_train_no_tld[all_features_no_tld]
    X_test_no_tld = X_test_no_tld[all_features_no_tld]
    
    result_no_tld = train_and_evaluate_ablation(
        'Exclude TLD features',
        X_train_no_tld, y_train, X_test_no_tld, y_test,
        args.n_estimators, args.seed
    )
    
    # Configuration 3: Exclude scheme features
    logger.info("\n--- Configuration 3: Exclude scheme features ---")
    extractor_no_scheme = FeatureExtractor(
        include_host=True,
        include_html=False,
        exclude_tld=False,
        exclude_scheme=True
    )
    
    X_train_no_scheme = extract_features_batch(train_full_df['url'].tolist(), extractor_no_scheme)
    X_test_no_scheme = extract_features_batch(holdout_df['url'].tolist(), extractor_no_scheme)
    
    # Ensure same features
    all_features_no_scheme = sorted(set(X_train_no_scheme.columns) | set(X_test_no_scheme.columns))
    for feat in all_features_no_scheme:
        if feat not in X_train_no_scheme.columns:
            X_train_no_scheme[feat] = 0
        if feat not in X_test_no_scheme.columns:
            X_test_no_scheme[feat] = 0
    X_train_no_scheme = X_train_no_scheme[all_features_no_scheme]
    X_test_no_scheme = X_test_no_scheme[all_features_no_scheme]
    
    result_no_scheme = train_and_evaluate_ablation(
        'Exclude scheme features',
        X_train_no_scheme, y_train, X_test_no_scheme, y_test,
        args.n_estimators, args.seed
    )
    
    # Compile results
    results = [result_full, result_no_tld, result_no_scheme]
    
    # Create comparison table
    rows = []
    for result in results:
        row = {
            'Configuration': result['configuration'],
            'Num Features': result['num_features'],
            'Accuracy': result['metrics']['accuracy'],
            'Precision': result['metrics']['precision'],
            'Recall': result['metrics']['recall'],
            'F1': result['metrics']['f1'],
            'ROC-AUC': result['metrics']['roc_auc'],
            'Runtime (s)': result['runtime_seconds']
        }
        rows.append(row)
    
    df_results = pd.DataFrame(rows)
    
    # Save CSV
    csv_path = report_dir / 'ablation.csv'
    df_results.to_csv(csv_path, index=False)
    logger.info(f"Results saved to {csv_path}")
    
    # Save Markdown
    md_path = report_dir / 'ablation.md'
    with open(md_path, 'w') as f:
        f.write("# Feature Ablation Study\n\n")
        f.write(df_results.to_markdown(index=False))
        f.write("\n\n")
        f.write("## Removed Features\n\n")
        f.write(f"**TLD-related features:** {', '.join(feature_types['tld']) if feature_types['tld'] else 'None identified'}\n\n")
        f.write(f"**Scheme-related features:** {', '.join(feature_types['scheme']) if feature_types['scheme'] else 'None identified'}\n\n")
        f.write(f"**Configuration:**\n")
        f.write(f"- Random seed: {args.seed}\n")
        f.write(f"- RandomForest n_estimators: {args.n_estimators}\n")
        f.write(f"- Feature extraction: include_html=False\n")
    logger.info(f"Markdown report saved to {md_path}")
    
    # Save JSON
    json_path = report_dir / 'ablation.json'
    with open(json_path, 'w') as f:
        json.dump({
            'experiment': 'feature_ablation',
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
            'config': {
                'seed': args.seed,
                'n_estimators': args.n_estimators,
                'include_html': False
            },
            'feature_types': feature_types,
            'results': results,
            'runtime_seconds': time.time() - start_time
        }, f, indent=2)
    
    # Print summary
    logger.info("\n" + "=" * 80)
    logger.info("RESULTS SUMMARY")
    logger.info("=" * 80)
    print(df_results.to_string(index=False))
    logger.info("=" * 80)
    
    return 0


if __name__ == '__main__':
    sys.exit(main())
