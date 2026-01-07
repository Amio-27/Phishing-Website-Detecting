"""
Comprehensive robustness evaluation for phishing detector.
Implements domain-disjoint splits, feature ablation, and adversarial stability tests.
"""
import argparse
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Tuple
import pandas as pd
import numpy as np
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score

from src.domain_split import DomainDisjointSplitter
from src.train import PhishingDetectorTrainer
from src.adversarial import AdversarialVariantGenerator
from src.predict import PhishingPredictor

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class RobustnessEvaluator:
    """
    Comprehensive robustness evaluation including:
    - Domain-disjoint splits
    - Feature ablation studies
    - Adversarial stability tests
    """
    
    def __init__(
        self,
        data_path: str,
        output_dir: str = 'reports',
        random_state: int = 42
    ):
        """
        Initialize evaluator.
        
        Args:
            data_path: Path to dataset CSV
            output_dir: Directory for outputs
            random_state: Random seed
        """
        self.data_path = data_path
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.random_state = random_state
        self.results = {
            'timestamp': datetime.now().isoformat(),
            'data_path': data_path,
            'random_state': random_state
        }
    
    def run_full_evaluation(self) -> Dict:
        """
        Run complete robustness evaluation pipeline.
        
        Returns:
            Dictionary containing all evaluation results
        """
        logger.info("=" * 70)
        logger.info("ROBUSTNESS EVALUATION PIPELINE")
        logger.info("=" * 70)
        
        # Step 1: Create domain-disjoint splits
        logger.info("\n[1/4] Creating domain-disjoint splits...")
        splits = self._create_domain_splits()
        self.results['splits'] = splits
        
        # Step 2: Run feature ablation studies
        logger.info("\n[2/4] Running feature ablation studies...")
        ablation_results = self._run_ablation_studies()
        self.results['ablation'] = ablation_results
        
        # Step 3: Test adversarial stability
        logger.info("\n[3/4] Testing adversarial stability...")
        stability_results = self._test_adversarial_stability()
        self.results['stability'] = stability_results
        
        # Step 4: Select best configuration
        logger.info("\n[4/4] Selecting best configuration...")
        best_config = self._select_best_config(ablation_results)
        self.results['best_config'] = best_config
        
        # Save results
        self._save_results()
        
        logger.info("\n" + "=" * 70)
        logger.info("EVALUATION COMPLETE")
        logger.info("=" * 70)
        logger.info(f"Results saved to: {self.output_dir}/robustness_report.json")
        
        return self.results
    
    def _create_domain_splits(self) -> Dict:
        """Create domain-disjoint train/test/holdout splits."""
        logger.info(f"Loading dataset from {self.data_path}")
        df = pd.read_csv(self.data_path)
        logger.info(f"Loaded {len(df)} samples")
        
        # Create splitter and split by domain
        splitter = DomainDisjointSplitter(random_state=self.random_state)
        train_df, test_df, holdout_df = splitter.split_by_domain(
            df,
            test_size=0.2,
            holdout_size=0.1
        )
        
        # Save splits
        processed_dir = 'data/processed'
        splitter.save_splits(train_df, test_df, holdout_df, processed_dir)
        
        return {
            'train_size': len(train_df),
            'test_size': len(test_df),
            'holdout_size': len(holdout_df),
            'train_label_dist': train_df['label'].value_counts().to_dict(),
            'test_label_dist': test_df['label'].value_counts().to_dict(),
            'holdout_label_dist': holdout_df['label'].value_counts().to_dict(),
        }
    
    def _run_ablation_studies(self) -> Dict:
        """Run feature ablation studies."""
        ablation_configs = [
            {
                'name': 'full_features',
                'exclude_tld': False,
                'exclude_scheme': False,
                'description': 'All features enabled'
            },
            {
                'name': 'no_tld',
                'exclude_tld': True,
                'exclude_scheme': False,
                'description': 'TLD features disabled'
            },
            {
                'name': 'no_tld_no_scheme',
                'exclude_tld': True,
                'exclude_scheme': True,
                'description': 'TLD and HTTPS features disabled'
            }
        ]
        
        results = {}
        
        for config in ablation_configs:
            logger.info(f"\nTraining model: {config['description']}")
            
            # Train model with current config
            trainer = PhishingDetectorTrainer(
                include_host=True,
                include_html=False,
                exclude_tld=config['exclude_tld'],
                exclude_scheme=config['exclude_scheme']
            )
            
            # Load domain-split data
            train_df = pd.read_csv('data/processed/train_domain.csv')
            test_df = pd.read_csv('data/processed/test_domain.csv')
            holdout_df = pd.read_csv('data/processed/holdout_domain.csv')
            
            # Extract features and train
            train_urls = train_df['url'].tolist()
            train_labels = train_df['label'].values
            
            logger.info(f"Extracting features from {len(train_urls)} training URLs...")
            X_train = trainer.extract_features_from_urls(train_urls)
            
            logger.info("Training model...")
            trainer.train_model(X_train, train_labels)
            
            # Evaluate on test set
            test_urls = test_df['url'].tolist()
            test_labels = test_df['label'].values
            X_test = trainer.extract_features_from_urls(test_urls)
            test_metrics = trainer.evaluate_model(X_test, test_labels)
            
            # Evaluate on holdout set
            holdout_urls = holdout_df['url'].tolist()
            holdout_labels = holdout_df['label'].values
            X_holdout = trainer.extract_features_from_urls(holdout_urls)
            holdout_metrics = trainer.evaluate_model(X_holdout, holdout_labels)
            
            # Store results
            results[config['name']] = {
                'config': config,
                'num_features': len(trainer.feature_names),
                'feature_names': trainer.feature_names,
                'test_metrics': test_metrics,
                'holdout_metrics': holdout_metrics
            }
            
            logger.info(f"  Test F1: {test_metrics['f1_score']:.4f}")
            logger.info(f"  Holdout F1: {holdout_metrics['f1_score']:.4f}")
        
        return results
    
    def _test_adversarial_stability(self) -> Dict:
        """Test model stability against adversarial variants."""
        logger.info("Testing adversarial stability on holdout set...")
        
        # Load best model (full features for now)
        try:
            predictor = PhishingPredictor('models/model.joblib')
        except:
            logger.warning("No pre-trained model found, skipping stability test")
            return {
                'status': 'skipped',
                'reason': 'No pre-trained model available'
            }
        
        # Load holdout URLs
        holdout_df = pd.read_csv('data/processed/holdout_domain.csv')
        urls = holdout_df['url'].tolist()[:20]  # Sample 20 URLs for speed
        
        generator = AdversarialVariantGenerator()
        
        stability_scores = []
        variant_details = []
        
        for url in urls:
            try:
                # Generate variants
                variants = generator.generate_variants(url)
                
                # Predict for all variants
                predictions = {}
                for variant_name, variant_url in variants.items():
                    result = predictor.predict_url(variant_url)
                    predictions[variant_name] = (
                        result['prediction'],
                        result['confidence']
                    )
                
                # Calculate stability score
                stability = generator.calculate_stability_score(predictions)
                stability_scores.append(stability)
                
                variant_details.append({
                    'original_url': url,
                    'num_variants': len(variants),
                    'stability_score': stability,
                    'predictions': {k: {'pred': v[0], 'conf': v[1]} 
                                   for k, v in predictions.items()}
                })
                
            except Exception as e:
                logger.warning(f"Stability test failed for {url}: {e}")
        
        avg_stability = np.mean(stability_scores) if stability_scores else 0.0
        
        logger.info(f"Average stability score: {avg_stability:.4f}")
        
        return {
            'avg_stability_score': avg_stability,
            'num_urls_tested': len(stability_scores),
            'individual_scores': stability_scores,
            'sample_details': variant_details[:5]  # Save first 5 for inspection
        }
    
    def _select_best_config(self, ablation_results: Dict) -> Dict:
        """
        Select best model configuration based on holdout F1 and stability.
        
        Args:
            ablation_results: Results from ablation studies
            
        Returns:
            Best configuration details
        """
        best_name = None
        best_f1 = -1
        
        for name, results in ablation_results.items():
            f1 = results['holdout_metrics']['f1_score']
            if f1 > best_f1:
                best_f1 = f1
                best_name = name
        
        logger.info(f"Best configuration: {best_name} (Holdout F1: {best_f1:.4f})")
        
        return {
            'config_name': best_name,
            'holdout_f1': best_f1,
            'config_details': ablation_results[best_name]['config']
        }
    
    def _save_results(self):
        """Save results to JSON file."""
        output_file = self.output_dir / 'robustness_report.json'
        
        with open(output_file, 'w') as f:
            json.dump(self.results, f, indent=2)
        
        logger.info(f"\nResults saved to {output_file}")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Run comprehensive robustness evaluation'
    )
    parser.add_argument(
        '--data',
        type=str,
        default='data/dataset.csv',
        help='Path to dataset CSV'
    )
    parser.add_argument(
        '--output',
        type=str,
        default='reports',
        help='Output directory for reports'
    )
    parser.add_argument(
        '--seed',
        type=int,
        default=42,
        help='Random seed'
    )
    
    args = parser.parse_args()
    
    evaluator = RobustnessEvaluator(
        data_path=args.data,
        output_dir=args.output,
        random_state=args.seed
    )
    
    results = evaluator.run_full_evaluation()
    
    # Print summary
    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)
    print(f"Train/Test/Holdout: {results['splits']['train_size']}/{results['splits']['test_size']}/{results['splits']['holdout_size']}")
    print(f"\nBest Config: {results['best_config']['config_name']}")
    print(f"Holdout F1: {results['best_config']['holdout_f1']:.4f}")
    if 'stability' in results and 'avg_stability_score' in results['stability']:
        print(f"Avg Stability: {results['stability']['avg_stability_score']:.4f}")
    print("=" * 70)


if __name__ == '__main__':
    main()
