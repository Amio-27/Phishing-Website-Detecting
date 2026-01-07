"""
Command-line interface for phishing detection predictions.
"""
import argparse
import json
import logging
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import joblib
import pandas as pd

from src.features import FeatureExtractor
from src.database import PredictionLogger

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PhishingPredictor:
    """Phishing detection predictor for inference."""
    
    def __init__(self, model_dir: str = 'models/'):
        """
        Load trained model and metadata.
        
        Args:
            model_dir: Directory containing model files
        """
        self.model_dir = Path(model_dir)
        self.model = None
        self.feature_names = None
        self.metadata = None
        self.feature_extractor = None
        self._load_model()
    
    def _load_model(self):
        """Load model, feature names, and metadata."""
        # Load model
        model_path = self.model_dir / 'model.joblib'
        if not model_path.exists():
            raise FileNotFoundError(f"Model not found at {model_path}")
        
        self.model = joblib.load(model_path)
        logger.info(f"Model loaded from {model_path}")
        
        # Load feature names
        features_path = self.model_dir / 'feature_names.json'
        if features_path.exists():
            with open(features_path, 'r') as f:
                self.feature_names = json.load(f)
            logger.info(f"Loaded {len(self.feature_names)} features")
        
        # Load metadata
        metadata_path = self.model_dir / 'metadata.json'
        if metadata_path.exists():
            with open(metadata_path, 'r') as f:
                self.metadata = json.load(f)
            logger.info(f"Model metadata loaded")
        
        # Initialize feature extractor with same config as training
        include_host = self.metadata.get('include_host', True) if self.metadata else True
        include_html = self.metadata.get('include_html', False) if self.metadata else False
        
        self.feature_extractor = FeatureExtractor(
            include_host=include_host,
            include_html=include_html
        )
    
    def predict_url(self, url: str) -> dict:
        """
        Predict if a URL is phishing or legitimate.
        Uses calibrated threshold from metadata if available.
        
        Args:
            url: URL to analyze
        
        Returns:
            Dictionary with prediction results including threshold info
        """
        start_time = time.time()
        
        # Extract features
        features = self.feature_extractor.extract_features(url)
        
        # Convert to DataFrame with correct feature order
        features_df = pd.DataFrame([features])
        
        # Ensure features match training features
        if self.feature_names:
            # Add missing features as 0
            for fname in self.feature_names:
                if fname not in features_df.columns:
                    features_df[fname] = 0
            
            # Reorder to match training
            features_df = features_df[self.feature_names]
        
        # Get probability scores
        probabilities = self.model.predict_proba(features_df)[0]
        phishing_score = float(probabilities[1])
        
        # Get threshold from metadata or use default
        threshold_info = self.metadata.get('threshold', {}) if self.metadata else {}
        threshold = threshold_info.get('threshold', 0.5)
        
        # Apply threshold to make prediction
        prediction = 1 if phishing_score >= threshold else 0
        
        # Get calibration info
        calibration_info = self.metadata.get('calibration', {}) if self.metadata else {}
        
        execution_time = time.time() - start_time
        
        result = {
            'url': url,
            'prediction': int(prediction),
            'label': 'PHISHING' if prediction == 1 else 'LEGITIMATE',
            'score': phishing_score,
            'threshold': threshold,
            'confidence': float(probabilities[prediction]),
            'probabilities': {
                'legitimate': float(probabilities[0]),
                'phishing': float(probabilities[1])
            },
            'calibrated': bool(calibration_info),
            'calibration_method': calibration_info.get('selected_method', 'none'),
            'model_version': self.metadata.get('training_date', 'unknown') if self.metadata else 'unknown',
            'execution_time': round(execution_time, 4),
            'features': features
        }
        
        return result
    
    def predict_batch(self, urls: list, parallel: bool = True, max_workers: int = 4) -> list:
        """
        Predict multiple URLs with optional parallel processing.
        
        Args:
            urls: List of URLs to analyze
            parallel: Whether to process URLs in parallel
            max_workers: Maximum number of parallel workers
        
        Returns:
            List of prediction dictionaries
        """
        if not parallel or len(urls) <= 1:
            # Sequential processing
            results = []
            for url in urls:
                try:
                    result = self.predict_url(url)
                    results.append(result)
                except Exception as e:
                    logger.error(f"Error predicting {url}: {e}")
                    results.append({
                        'url': url,
                        'error': str(e)
                    })
            return results
        
        # Parallel processing
        results = []
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit all URLs
            future_to_url = {
                executor.submit(self.predict_url, url): url
                for url in urls
            }
            
            # Collect results as they complete
            for future in as_completed(future_to_url):
                url = future_to_url[future]
                try:
                    result = future.result()
                    results.append(result)
                except Exception as e:
                    logger.error(f"Error predicting {url}: {e}")
                    results.append({
                        'url': url,
                        'error': str(e)
                    })
        
        return results


def main():
    """Main entry point for CLI prediction."""
    parser = argparse.ArgumentParser(description='Predict phishing URLs')
    parser.add_argument('--url', type=str, help='Single URL to predict')
    parser.add_argument('--file', type=str, help='File with URLs (one per line)')
    parser.add_argument('--model-dir', type=str, default='models/',
                       help='Directory containing trained model')
    parser.add_argument('--output', type=str, help='Output JSON file for results')
    parser.add_argument('--log-db', action='store_true', default=True,
                       help='Log predictions to database')
    parser.add_argument('--verbose', action='store_true', help='Verbose output')
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Initialize predictor
    predictor = PhishingPredictor(model_dir=args.model_dir)
    
    # Initialize logger if needed
    logger_db = PredictionLogger() if args.log_db else None
    
    results = []
    
    # Single URL prediction
    if args.url:
        result = predictor.predict_url(args.url)
        results.append(result)
        
        # Print result
        print("\n" + "="*60)
        print(f"URL: {result['url']}")
        print(f"Prediction: {result['label']}")
        print(f"Confidence: {result['confidence']:.2%}")
        print(f"Probabilities:")
        print(f"  - Legitimate: {result['probabilities']['legitimate']:.2%}")
        print(f"  - Phishing: {result['probabilities']['phishing']:.2%}")
        print(f"Execution Time: {result['execution_time']:.4f}s")
        print("="*60 + "\n")
        
        # Log to database
        if logger_db:
            logger_db.log_prediction(
                url=result['url'],
                prediction=result['prediction'],
                confidence=result['confidence'],
                features=result['features'],
                source='cli',
                execution_time=result['execution_time']
            )
    
    # Batch prediction from file
    elif args.file:
        with open(args.file, 'r') as f:
            urls = [line.strip() for line in f if line.strip()]
        
        logger.info(f"Predicting {len(urls)} URLs from {args.file}")
        results = predictor.predict_batch(urls)
        
        # Print summary
        phishing_count = sum(1 for r in results if r.get('prediction') == 1)
        legit_count = sum(1 for r in results if r.get('prediction') == 0)
        error_count = sum(1 for r in results if 'error' in r)
        
        print("\n" + "="*60)
        print(f"Batch Prediction Results:")
        print(f"  Total URLs: {len(results)}")
        print(f"  Phishing: {phishing_count}")
        print(f"  Legitimate: {legit_count}")
        print(f"  Errors: {error_count}")
        print("="*60 + "\n")
        
        # Log to database
        if logger_db:
            for result in results:
                if 'prediction' in result:
                    logger_db.log_prediction(
                        url=result['url'],
                        prediction=result['prediction'],
                        confidence=result['confidence'],
                        features=result.get('features'),
                        source='cli_batch',
                        execution_time=result.get('execution_time')
                    )
    
    else:
        parser.print_help()
        return
    
    # Save results to file if specified
    if args.output:
        with open(args.output, 'w') as f:
            json.dump(results, f, indent=2)
        logger.info(f"Results saved to {args.output}")


if __name__ == '__main__':
    main()
