"""
Explainability module for phishing detection model.
Provides global feature importance and per-URL explanations.
"""
import logging
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd
from sklearn.inspection import permutation_importance

logger = logging.getLogger(__name__)


class ModelExplainer:
    """Provides explanations for phishing detection model predictions."""
    
    def __init__(self, model, feature_names: List[str]):
        """
        Initialize explainer.
        
        Args:
            model: Trained model
            feature_names: List of feature names
        """
        self.model = model
        self.feature_names = feature_names
        self.global_importance = None
    
    def compute_global_importance(
        self,
        X: pd.DataFrame,
        y: np.ndarray,
        n_repeats: int = 10,
        random_state: int = 42
    ) -> Dict:
        """
        Compute global feature importance using permutation importance.
        
        Args:
            X: Features
            y: Labels
            n_repeats: Number of times to permute each feature
            random_state: Random seed
            
        Returns:
            Dictionary with importance scores and rankings
        """
        logger.info("\n" + "="*60)
        logger.info("COMPUTING GLOBAL FEATURE IMPORTANCE")
        logger.info("="*60)
        
        # Compute permutation importance
        result = permutation_importance(
            self.model, X, y,
            n_repeats=n_repeats,
            random_state=random_state,
            scoring='f1',
            n_jobs=-1
        )
        
        # Create importance dataframe
        importance_df = pd.DataFrame({
            'feature': self.feature_names,
            'importance_mean': result.importances_mean,
            'importance_std': result.importances_std
        })
        
        # Sort by importance
        importance_df = importance_df.sort_values('importance_mean', ascending=False)
        importance_df['rank'] = range(1, len(importance_df) + 1)
        
        self.global_importance = importance_df
        
        # Log top features
        logger.info("\nTop 10 Most Important Features:")
        for idx, row in importance_df.head(10).iterrows():
            logger.info(f"  {row['rank']:2d}. {row['feature']:30s} - {row['importance_mean']:.4f} (+/- {row['importance_std']:.4f})")
        
        return {
            'features': importance_df.to_dict('records'),
            'n_features': len(importance_df),
            'top_feature': importance_df.iloc[0]['feature'],
            'top_importance': float(importance_df.iloc[0]['importance_mean'])
        }
    
    def explain_url(
        self,
        url: str,
        features: Dict,
        top_n: int = 5
    ) -> Dict:
        """
        Explain prediction for a specific URL.
        
        Args:
            url: URL being explained
            features: Extracted features dictionary
            top_n: Number of top contributing features to return
            
        Returns:
            Dictionary with explanation
        """
        if self.global_importance is None:
            raise ValueError("Global importance not computed. Call compute_global_importance first.")
        
        # Get feature values for this URL
        feature_values = []
        for fname in self.feature_names:
            value = features.get(fname, 0)
            # Get importance for this feature
            importance_row = self.global_importance[self.global_importance['feature'] == fname]
            if not importance_row.empty:
                importance = importance_row.iloc[0]['importance_mean']
                # Contribution is feature value * importance
                # (simplified - actual SHAP would be better but requires more computation)
                contribution = abs(value * importance) if value != 0 else 0
                
                feature_values.append({
                    'feature': fname,
                    'value': float(value),
                    'importance': float(importance),
                    'contribution': float(contribution)
                })
        
        # Sort by contribution
        feature_values.sort(key=lambda x: x['contribution'], reverse=True)
        
        # Get top contributors
        top_contributors = feature_values[:top_n]
        
        # Create human-readable reasons
        reasons = []
        for contrib in top_contributors:
            if contrib['value'] != 0:
                reasons.append({
                    'feature': contrib['feature'],
                    'value': contrib['value'],
                    'reason': self._format_reason(contrib['feature'], contrib['value'])
                })
        
        return {
            'url': url,
            'top_contributors': top_contributors,
            'reasons': reasons,
            'n_active_features': sum(1 for f in feature_values if f['value'] != 0)
        }
    
    def _format_reason(self, feature_name: str, value: float) -> str:
        """
        Format a feature into human-readable reason.
        
        Args:
            feature_name: Name of the feature
            value: Feature value
            
        Returns:
            Human-readable explanation string
        """
        # Map feature names to explanations
        explanations = {
            'url_length': f"URL length is {int(value)} characters",
            'num_dots': f"Contains {int(value)} dots in URL",
            'num_hyphens': f"Contains {int(value)} hyphens",
            'num_underscores': f"Contains {int(value)} underscores",
            'num_slashes': f"Contains {int(value)} slashes",
            'num_at': f"Contains {int(value)} @ symbols",
            'num_digits': f"Contains {int(value)} digits",
            'num_special_chars': f"Contains {int(value)} special characters",
            'has_ip': "URL uses IP address instead of domain",
            'has_port': "URL specifies non-standard port",
            'has_https': "URL uses HTTPS protocol",
            'has_suspicious_tld': "Uses suspicious top-level domain",
            'domain_length': f"Domain length is {int(value)} characters",
            'subdomain_count': f"Has {int(value)} subdomains",
            'entropy': f"URL entropy is {value:.2f}",
            'has_double_slash': "Contains suspicious double slashes",
            'has_shortening_service': "Uses URL shortening service",
            'has_punycode': "Uses punycode (internationalized domain)",
            'ssl_cert_valid': "Has valid SSL certificate" if value else "No valid SSL certificate",
            'dns_record_exists': "DNS record exists" if value else "No DNS record found",
            'domain_age_days': f"Domain is {int(value)} days old",
        }
        
        # Return explanation or default
        return explanations.get(feature_name, f"{feature_name} = {value}")
    
    def get_feature_statistics(self, X: pd.DataFrame) -> Dict:
        """
        Get statistics about feature distributions.
        
        Args:
            X: Feature dataframe
            
        Returns:
            Dictionary with feature statistics
        """
        stats = {}
        for feature in self.feature_names:
            if feature in X.columns:
                values = X[feature]
                stats[feature] = {
                    'mean': float(values.mean()),
                    'std': float(values.std()),
                    'min': float(values.min()),
                    'max': float(values.max()),
                    'median': float(values.median()),
                    'non_zero_count': int((values != 0).sum()),
                    'non_zero_pct': float((values != 0).mean() * 100)
                }
        
        return stats
