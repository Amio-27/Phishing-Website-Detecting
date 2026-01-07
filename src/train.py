"""
Training script for phishing detection model.
Loads dataset, extracts features, trains model, and evaluates performance.
"""
import argparse
import json
import logging
import os
from datetime import datetime
from pathlib import Path
from typing import Tuple, Optional

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, classification_report, roc_auc_score, roc_curve
)
from sklearn.model_selection import train_test_split, cross_val_score

from src.features import FeatureExtractor
from src.utils import normalize_url_for_dedup
from src.calibration import ProbabilityCalibrator
from src.thresholding import ThresholdOptimizer
from src.explainability import ModelExplainer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PhishingDetectorTrainer:
    """Train and evaluate phishing detection model."""
    
    def __init__(
        self,
        include_host: bool = True,
        include_html: bool = False,
        exclude_tld: bool = False,
        exclude_scheme: bool = False,
        n_estimators: int = 100
    ):
        """
        Initialize trainer.
        
        Args:
            include_host: Include host-based features
            include_html: Include HTML content features (slower)
            exclude_tld: Exclude TLD-related features (for ablation study)
            exclude_scheme: Exclude HTTPS/scheme features (for ablation study)
            n_estimators: Number of trees in Random Forest (default: 100)
        """
        self.include_host = include_host
        self.include_html = include_html
        self.exclude_tld = exclude_tld
        self.exclude_scheme = exclude_scheme
        self.n_estimators = n_estimators
        self.feature_extractor = FeatureExtractor(
            include_host=include_host,
            include_html=include_html,
            exclude_tld=exclude_tld,
            exclude_scheme=exclude_scheme
        )
        self.model = None
        self.feature_names = None
        self.metadata = {}
    
    def load_dataset(self, csv_path: str, deduplicate: bool = True) -> Tuple[pd.DataFrame, pd.Series]:
        """
        Load dataset from CSV file with deduplication.
        
        Args:
            csv_path: Path to CSV file with 'url' and 'label' columns
            deduplicate: Whether to remove duplicate and near-duplicate URLs
        
        Returns:
            Tuple of (urls DataFrame, labels Series)
        """
        logger.info(f"Loading dataset from {csv_path}")
        
        df = pd.read_csv(csv_path)
        
        # Validate columns
        if 'url' not in df.columns or 'label' not in df.columns:
            raise ValueError("Dataset must have 'url' and 'label' columns")
        
        initial_count = len(df)
        
        # Remove missing values
        df = df.dropna(subset=['url', 'label'])
        
        if deduplicate:
            # Normalize URLs for deduplication
            from src.utils import normalize_url_for_dedup
            df['normalized_url'] = df['url'].apply(normalize_url_for_dedup)
            
            # Remove exact duplicates after normalization
            before_dedup = len(df)
            df = df.drop_duplicates(subset=['normalized_url'], keep='first')
            after_dedup = len(df)
            
            if before_dedup > after_dedup:
                logger.info(f"Removed {before_dedup - after_dedup} duplicate URLs")
            
            # Drop the normalized column
            df = df.drop(columns=['normalized_url'])
        else:
            # Just remove exact duplicates
            df = df.drop_duplicates(subset=['url'])
        
        logger.info(f"Loaded {len(df)} samples (from {initial_count} raw)")
        logger.info(f"Label distribution:\n{df['label'].value_counts()}")
        
        return df['url'], df['label']
    
    def extract_features_from_urls(self, urls: pd.Series) -> pd.DataFrame:
        """
        Extract features from list of URLs.
        
        Args:
            urls: Series of URLs
        
        Returns:
            DataFrame of features
        """
        logger.info(f"Extracting features from {len(urls)} URLs...")
        
        features_list = []
        for idx, url in enumerate(urls):
            if idx % 100 == 0:
                logger.info(f"Processed {idx}/{len(urls)} URLs")
            
            features = self.feature_extractor.extract_features(url)
            features_list.append(features)
        
        df = pd.DataFrame(features_list)
        self.feature_names = df.columns.tolist()
        
        logger.info(f"Extracted {len(self.feature_names)} features")
        return df
    
    def train_model(self, X_train: pd.DataFrame, y_train: pd.Series) -> RandomForestClassifier:
        """
        Train Random Forest classifier.
        
        Args:
            X_train: Training features
            y_train: Training labels
        
        Returns:
            Trained model
        """
        logger.info("Training Random Forest classifier...")
        
        # Initialize model with good defaults
        self.model = RandomForestClassifier(
            n_estimators=self.n_estimators,
            max_depth=20,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1,
            class_weight='balanced'
        )
        
        # Train model
        self.model.fit(X_train, y_train)
        
        logger.info("Training completed")
        return self.model
    
    def evaluate_model(self, X_test: pd.DataFrame, y_test: pd.Series) -> dict:
        """
        Evaluate model performance.
        
        Args:
            X_test: Test features
            y_test: Test labels
        
        Returns:
            Dictionary of evaluation metrics
        """
        logger.info("Evaluating model...")
        
        # Predictions
        y_pred = self.model.predict(X_test)
        y_pred_proba = self.model.predict_proba(X_test)[:, 1]
        
        # Calculate metrics
        metrics = {
            'accuracy': accuracy_score(y_test, y_pred),
            'precision': precision_score(y_test, y_pred, zero_division=0),
            'recall': recall_score(y_test, y_pred, zero_division=0),
            'f1_score': f1_score(y_test, y_pred, zero_division=0),
            'roc_auc': roc_auc_score(y_test, y_pred_proba)
        }
        
        # Confusion matrix
        cm = confusion_matrix(y_test, y_pred)
        metrics['confusion_matrix'] = cm.tolist()
        metrics['tn'] = int(cm[0, 0])
        metrics['fp'] = int(cm[0, 1])
        metrics['fn'] = int(cm[1, 0])
        metrics['tp'] = int(cm[1, 1])
        
        # Classification report
        report = classification_report(y_test, y_pred, output_dict=True)
        metrics['classification_report'] = report
        
        # Log results
        logger.info(f"Accuracy: {metrics['accuracy']:.4f}")
        logger.info(f"Precision: {metrics['precision']:.4f}")
        logger.info(f"Recall: {metrics['recall']:.4f}")
        logger.info(f"F1 Score: {metrics['f1_score']:.4f}")
        logger.info(f"ROC AUC: {metrics['roc_auc']:.4f}")
        logger.info(f"\nConfusion Matrix:\n{cm}")
        
        return metrics
    
    def get_feature_importance(self, top_n: int = 20) -> pd.DataFrame:
        """
        Get feature importance from trained model.
        
        Args:
            top_n: Number of top features to return
        
        Returns:
            DataFrame with features and importance scores
        """
        if self.model is None:
            raise ValueError("Model not trained yet")
        
        # Get base estimator if model is calibrated
        base_model = self.model
        if hasattr(self.model, 'estimator'):
            base_model = self.model.estimator
        
        # Check if base model has feature importances
        if not hasattr(base_model, 'feature_importances_'):
            logger.warning("Model doesn't have feature_importances_ attribute")
            return pd.DataFrame()
        
        importance_df = pd.DataFrame({
            'feature': self.feature_names,
            'importance': base_model.feature_importances_
        })
        importance_df = importance_df.sort_values('importance', ascending=False)
        
        logger.info(f"\nTop {top_n} Important Features:")
        for idx, row in importance_df.head(top_n).iterrows():
            logger.info(f"{row['feature']}: {row['importance']:.4f}")
        
        return importance_df.head(top_n)
    
    def calibrate_probabilities(
        self,
        X_train: pd.DataFrame,
        y_train: np.ndarray
    ) -> dict:
        """
        Calibrate model probabilities using validation split.
        
        Args:
            X_train: Training features
            y_train: Training labels
            
        Returns:
            Calibration metrics dictionary
        """
        logger.info("\n" + "="*60)
        logger.info("PROBABILITY CALIBRATION")
        logger.info("="*60)
        
        calibrator = ProbabilityCalibrator()
        self.model, calibration_metrics = calibrator.select_best_method(
            self.model, X_train, y_train, validation_size=0.2
        )
        
        logger.info(f"Selected method: {calibration_metrics.get('selected_method', 'unknown')}")
        logger.info(f"Brier score improvement: {calibration_metrics.get('improvement', 0):.4f}")
        
        return calibration_metrics
    
    def optimize_threshold(
        self,
        X_val: pd.DataFrame,
        y_val: np.ndarray,
        strategy: str = 'max_f1',
        min_recall: float = 0.95
    ) -> dict:
        """
        Optimize decision threshold on validation data.
        
        Args:
            X_val: Validation features
            y_val: Validation labels
            strategy: Threshold optimization strategy
            min_recall: Minimum recall for 'min_fn_recall' strategy
            
        Returns:
            Threshold metrics dictionary
        """
        logger.info("\n" + "="*60)
        logger.info("THRESHOLD OPTIMIZATION")
        logger.info("="*60)
        
        # Get predicted probabilities
        y_pred_proba = self.model.predict_proba(X_val)[:, 1]
        
        # Optimize threshold
        optimizer = ThresholdOptimizer(strategy=strategy)
        threshold, threshold_metrics = optimizer.optimize_threshold(
            y_val, y_pred_proba, min_recall=min_recall
        )
        
        return threshold_metrics
    
    def save_model(self, output_dir: str):
        """
        Save trained model and metadata.
        
        Args:
            output_dir: Directory to save model files
        """
        if self.model is None:
            raise ValueError("Model not trained yet")
        
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Save model
        model_path = output_path / 'model.joblib'
        joblib.dump(self.model, model_path)
        logger.info(f"Model saved to {model_path}")
        
        # Save feature names
        features_path = output_path / 'feature_names.json'
        with open(features_path, 'w') as f:
            json.dump(self.feature_names, f, indent=2)
        logger.info(f"Feature names saved to {features_path}")
        
        # Save metadata (filter out non-serializable params)
        model_params = self.model.get_params()
        serializable_params = {
            k: v for k, v in model_params.items()
            if isinstance(v, (int, float, str, bool, type(None)))
        }
        
        self.metadata.update({
            'model_type': 'RandomForestClassifier',
            'n_features': len(self.feature_names),
            'include_host': self.include_host,
            'include_html': self.include_html,
            'training_date': datetime.now().isoformat(),
            'model_params': serializable_params
        })
        
        metadata_path = output_path / 'metadata.json'
        with open(metadata_path, 'w') as f:
            json.dump(self.metadata, f, indent=2)
        logger.info(f"Metadata saved to {metadata_path}")
    
    def train_and_evaluate(self, csv_path: str, test_size: float = 0.2,
                          output_dir: str = 'models/', holdout_path: Optional[str] = None):
        """
        Complete training pipeline: load data, train, evaluate, save.
        IMPORTANT: Split is done BEFORE feature extraction to prevent leakage.
        
        Args:
            csv_path: Path to dataset CSV
            test_size: Proportion of data for testing
            output_dir: Directory to save model
            holdout_path: Optional path to holdout test set
        """
        # Load dataset with deduplication
        urls, labels = self.load_dataset(csv_path, deduplicate=True)
        
        # CRITICAL: Split URLs BEFORE feature extraction to prevent leakage
        url_train, url_test, y_train, y_test = train_test_split(
            urls, labels, test_size=test_size, random_state=42, stratify=labels
        )
        
        logger.info(f"Training set: {len(url_train)} URLs")
        logger.info(f"Test set: {len(url_test)} URLs")
        
        # Extract features from training URLs
        logger.info("Extracting features from training set...")
        X_train = self.extract_features_from_urls(url_train)
        
        # Extract features from test URLs
        logger.info("Extracting features from test set...")
        X_test = self.extract_features_from_urls(url_test)
        
        # Train model
        self.train_model(X_train, y_train)
        
        # Evaluate model on test set
        logger.info("\n" + "="*60)
        logger.info("TEST SET EVALUATION")
        logger.info("="*60)
        metrics = self.evaluate_model(X_test, y_test)
        self.metadata['test_metrics'] = {
            k: v for k, v in metrics.items() 
            if k not in ['confusion_matrix', 'classification_report']
        }
        
        # Evaluate on holdout set if provided
        X_holdout = None
        y_holdout = None
        
        if holdout_path and Path(holdout_path).exists():
            logger.info("\n" + "="*60)
            logger.info("HOLDOUT SET EVALUATION (Never seen during training)")
            logger.info("="*60)
            
            holdout_urls, holdout_labels = self.load_dataset(holdout_path, deduplicate=False)
            logger.info(f"Holdout set: {len(holdout_urls)} samples")
            
            # Extract features from holdout
            X_holdout = self.extract_features_from_urls(holdout_urls)
            y_holdout = holdout_labels
            
            # Evaluate on holdout
            holdout_metrics = self.evaluate_model(X_holdout, y_holdout)
            self.metadata['holdout_metrics'] = {
                k: v for k, v in holdout_metrics.items() 
                if k not in ['confusion_matrix', 'classification_report']
            }
            logger.info("="*60 + "\n")
        
        # Cross-validation on training set only
        logger.info("Performing 5-fold cross-validation on training set...")
        cv_scores = cross_val_score(self.model, X_train, y_train, cv=5, scoring='f1')
        logger.info(f"CV F1 Scores: {cv_scores}")
        logger.info(f"CV F1 Mean: {cv_scores.mean():.4f} (+/- {cv_scores.std() * 2:.4f})")
        self.metadata['cv_f1_mean'] = float(cv_scores.mean())
        self.metadata['cv_f1_std'] = float(cv_scores.std())
        
        # Calibrate probabilities
        calibration_metrics = self.calibrate_probabilities(X_train, y_train)
        self.metadata['calibration'] = calibration_metrics
        
        # Optimize threshold on test set (using calibrated model)
        threshold_metrics = self.optimize_threshold(X_test, y_test, strategy='max_f1')
        self.metadata['threshold'] = threshold_metrics
        
        # Feature importance
        self.get_feature_importance()
        
        # Global explainability on holdout set
        if X_holdout is not None and y_holdout is not None:
            logger.info("Computing global feature importance on holdout set...")
            explainer = ModelExplainer(self.model, self.feature_names)
            importance_metrics = explainer.compute_global_importance(
                X_holdout, y_holdout, n_repeats=10
            )
            self.metadata['feature_importance'] = importance_metrics
            
            # Save detailed importance to separate file
            importance_path = Path(output_dir) / 'feature_importance.json'
            with open(importance_path, 'w') as f:
                json.dump(importance_metrics, f, indent=2)
            logger.info(f"Feature importance saved to {importance_path}")
        
        # Save model
        self.save_model(output_dir)
        
        logger.info("Training pipeline completed successfully!")


def main():
    """Main entry point for training script."""
    parser = argparse.ArgumentParser(description='Train phishing detection model')
    parser.add_argument('--data', type=str, default='data/dataset.csv',
                       help='Path to dataset CSV file')
    parser.add_argument('--output', type=str, default='models/',
                       help='Output directory for saved model')
    parser.add_argument('--test-size', type=float, default=0.2,
                       help='Proportion of data for testing (default: 0.2)')
    parser.add_argument('--include-host', action='store_true', default=True,
                       help='Include host-based features')
    parser.add_argument('--include-html', action='store_true', default=False,
                       help='Include HTML content features (slower)')
    parser.add_argument('--holdout', type=str, default='data/holdout.csv',
                       help='Path to holdout test set (default: data/holdout.csv)')
    parser.add_argument('--n-estimators', type=int, default=100,
                       help='Number of trees in Random Forest (default: 100)')
    
    args = parser.parse_args()
    
    # Initialize trainer
    trainer = PhishingDetectorTrainer(
        include_host=args.include_host,
        include_html=args.include_html,
        n_estimators=args.n_estimators
    )
    
    # Run training pipeline
    trainer.train_and_evaluate(
        csv_path=args.data,
        test_size=args.test_size,
        output_dir=args.output,
        holdout_path=args.holdout
    )


if __name__ == '__main__':
    main()
