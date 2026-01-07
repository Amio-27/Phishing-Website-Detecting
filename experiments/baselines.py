"""
Baseline model comparison.

Trains and evaluates multiple baseline models on the same domain-disjoint splits:
- LogisticRegression
- LinearSVC (with probability calibration)
- RandomForest

Uses the split files created by domain_split_eval.py.
"""
import argparse
import json
import logging
import sys
import time
from pathlib import Path
from typing import Dict, Tuple

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import RandomForestClassifier

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.features import FeatureExtractor
from experiments.utils_metrics import compute_metrics, confusion_dict

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def extract_features_batch(urls: list, extractor: FeatureExtractor) -> pd.DataFrame:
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


def load_splits(split_dir: Path) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Load train/val/holdout splits."""
    train_path = split_dir / 'train.csv'
    val_path = split_dir / 'val.csv'
    holdout_path = split_dir / 'holdout.csv'
    
    if not all([train_path.exists(), val_path.exists(), holdout_path.exists()]):
        raise FileNotFoundError(
            f"Split files not found in {split_dir}. "
            "Run domain_split_eval.py first to create splits."
        )
    
    train_df = pd.read_csv(train_path)
    val_df = pd.read_csv(val_path)
    holdout_df = pd.read_csv(holdout_path)
    
    return train_df, val_df, holdout_df


def train_and_evaluate(
    model_name: str,
    model,
    X_train: pd.DataFrame,
    y_train: np.ndarray,
    X_test: pd.DataFrame,
    y_test: np.ndarray
) -> Dict:
    """Train a model and evaluate it."""
    start_time = time.time()
    
    # Train
    logger.info(f"Training {model_name}...")
    model.fit(X_train, y_train)
    
    # Predict
    y_pred = model.predict(X_test)
    
    # Get probabilities (if available)
    y_proba = None
    if hasattr(model, 'predict_proba'):
        y_proba = model.predict_proba(X_test)[:, 1]
    elif hasattr(model, 'decision_function'):
        # For SVM, use decision function
        try:
            y_proba = model.decision_function(X_test)
        except:
            pass
    
    # Compute metrics
    metrics = compute_metrics(y_test, y_pred, y_proba)
    conf = confusion_dict(y_test, y_pred)
    
    runtime = time.time() - start_time
    
    result = {
        'model': model_name,
        'metrics': metrics,
        'confusion': conf,
        'runtime_seconds': runtime
    }
    
    logger.info(f"{model_name} - Accuracy: {metrics['accuracy']:.4f}, F1: {metrics['f1']:.4f}, Runtime: {runtime:.2f}s")
    
    return result


def main():
    parser = argparse.ArgumentParser(description='Baseline model comparison')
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
    logger.info("BASELINE MODEL COMPARISON")
    logger.info("=" * 80)
    
    # Load splits
    logger.info(f"Loading splits from {split_dir}")
    train_df, val_df, holdout_df = load_splits(split_dir)
    
    # Combine train and val for final training (as is common practice)
    train_full_df = pd.concat([train_df, val_df], ignore_index=True)
    
    logger.info(f"Train+Val: {len(train_full_df)}, Holdout: {len(holdout_df)}")
    
    # Initialize feature extractor (same as domain_split_eval)
    logger.info("Initializing feature extractor (include_html=False)...")
    extractor = FeatureExtractor(include_host=True, include_html=False)
    
    # Extract features
    logger.info("Extracting features for training set...")
    X_train = extract_features_batch(train_full_df['url'].tolist(), extractor)
    y_train = train_full_df['label'].values
    
    logger.info("Extracting features for holdout set...")
    X_test = extract_features_batch(holdout_df['url'].tolist(), extractor)
    y_test = holdout_df['label'].values
    
    # Ensure same features
    all_features = sorted(set(X_train.columns) | set(X_test.columns))
    for feat in all_features:
        if feat not in X_train.columns:
            X_train[feat] = 0
        if feat not in X_test.columns:
            X_test[feat] = 0
    
    X_train = X_train[all_features]
    X_test = X_test[all_features]
    
    # Define models
    models = {
        'LogisticRegression': LogisticRegression(
            max_iter=500,
            solver='liblinear',
            random_state=args.seed,
            n_jobs=-1
        ),
        'LinearSVC': CalibratedClassifierCV(
            LinearSVC(max_iter=1000, random_state=args.seed),
            cv=3
        ),
        'RandomForest': RandomForestClassifier(
            n_estimators=args.n_estimators,
            random_state=args.seed,
            n_jobs=-1
        )
    }
    
    # Train and evaluate each model
    results = []
    for model_name, model in models.items():
        result = train_and_evaluate(
            model_name, model, X_train, y_train, X_test, y_test
        )
        results.append(result)
    
    # Create comparison table
    rows = []
    for result in results:
        row = {
            'Model': result['model'],
            'Accuracy': result['metrics']['accuracy'],
            'Precision': result['metrics']['precision'],
            'Recall': result['metrics']['recall'],
            'F1': result['metrics']['f1'],
            'ROC-AUC': result['metrics'].get('roc_auc', 'N/A'),
            'Runtime (s)': result['runtime_seconds']
        }
        rows.append(row)
    
    df_results = pd.DataFrame(rows)
    
    # Save CSV
    csv_path = report_dir / 'baselines.csv'
    df_results.to_csv(csv_path, index=False)
    logger.info(f"Results saved to {csv_path}")
    
    # Save Markdown
    md_path = report_dir / 'baselines.md'
    with open(md_path, 'w') as f:
        f.write("# Baseline Model Comparison\n\n")
        f.write(df_results.to_markdown(index=False))
        f.write("\n\n")
        f.write(f"**Configuration:**\n")
        f.write(f"- Random seed: {args.seed}\n")
        f.write(f"- RandomForest n_estimators: {args.n_estimators}\n")
        f.write(f"- Feature extraction: include_html=False\n")
    logger.info(f"Markdown report saved to {md_path}")
    
    # Save JSON
    json_path = report_dir / 'baselines.json'
    with open(json_path, 'w') as f:
        json.dump({
            'experiment': 'baseline_comparison',
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
            'config': {
                'seed': args.seed,
                'n_estimators': args.n_estimators,
                'include_html': False
            },
            'results': results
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
