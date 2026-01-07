"""
Data audit script for detecting leakage risks and data quality issues.
"""
import argparse
import pandas as pd
import numpy as np
from pathlib import Path
from collections import Counter
import logging

from src.utils import normalize_url_for_dedup
from src.domain_utils import extract_registrable_domain, check_domain_overlap

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataAuditor:
    """Audit training data for leakage and quality issues."""
    
    def __init__(self):
        self.issues = []
    
    def audit_dataset(self, train_path: str, test_path: str = None, 
                     holdout_path: str = None) -> dict:
        """
        Comprehensive audit of dataset for leakage risks.
        
        Args:
            train_path: Path to training dataset
            test_path: Path to test dataset (if split separately)
            holdout_path: Path to holdout dataset
        
        Returns:
            Dictionary with audit results
        """
        results = {
            'issues': [],
            'warnings': [],
            'statistics': {}
        }
        
        # Load datasets
        train_df = pd.read_csv(train_path)
        logger.info(f"Loaded training set: {len(train_df)} samples")
        
        datasets = {'train': train_df}
        
        if test_path and Path(test_path).exists():
            datasets['test'] = pd.read_csv(test_path)
            logger.info(f"Loaded test set: {len(datasets['test'])} samples")
        
        if holdout_path and Path(holdout_path).exists():
            datasets['holdout'] = pd.read_csv(holdout_path)
            logger.info(f"Loaded holdout set: {len(datasets['holdout'])} samples")
        
        # Run audits
        logger.info("\n" + "="*60)
        logger.info("DATA QUALITY AUDIT")
        logger.info("="*60)
        
        # 1. Check for duplicates within datasets
        self._check_duplicates_within(datasets, results)
        
        # 2. Check for duplicates across datasets (CRITICAL LEAKAGE)
        if len(datasets) > 1:
            self._check_duplicates_across(datasets, results)
        
        # 2b. Check for domain overlap across datasets
        if len(datasets) > 1:
            self._check_domain_overlap(datasets, results)
        
        # 3. Check label distribution
        self._check_label_distribution(datasets, results)
        
        # 4. Check URL quality
        self._check_url_quality(datasets, results)
        
        # 5. Check for potential feature leakage patterns
        self._check_feature_leakage(datasets, results)
        
        # 6. Check for too-predictive features (shortcuts)
        self._check_shortcut_features(datasets, results)
        
        # Print summary
        self._print_summary(results)
        
        return results
    
    def _check_duplicates_within(self, datasets: dict, results: dict):
        """Check for duplicates within each dataset."""
        logger.info("\n[1] Checking for duplicates within datasets...")
        
        for name, df in datasets.items():
            # Exact duplicates
            exact_dupes = df['url'].duplicated().sum()
            if exact_dupes > 0:
                results['issues'].append(
                    f"{name}: {exact_dupes} exact duplicate URLs found"
                )
                logger.warning(f"  WARNING {name}: {exact_dupes} exact duplicates")
            
            # Near-duplicates (after normalization)
            df['normalized'] = df['url'].apply(normalize_url_for_dedup)
            near_dupes = df['normalized'].duplicated().sum()
            if near_dupes > 0:
                results['warnings'].append(
                    f"{name}: {near_dupes} near-duplicate URLs (after normalization)"
                )
                logger.warning(f"  WARNING {name}: {near_dupes} near-duplicates")
            
            if exact_dupes == 0 and near_dupes == 0:
                logger.info(f"  OK {name}: No duplicates found")
            
            results['statistics'][f'{name}_duplicates'] = {
                'exact': int(exact_dupes),
                'near': int(near_dupes)
            }
    
    def _check_duplicates_across(self, datasets: dict, results: dict):
        """Check for duplicates across train/test/holdout (LEAKAGE)."""
        logger.info("\n[2] Checking for leakage across datasets...")
        
        # Normalize all URLs
        for name, df in datasets.items():
            if 'normalized' not in df.columns:
                df['normalized'] = df['url'].apply(normalize_url_for_dedup)
        
        dataset_names = list(datasets.keys())
        
        # Check each pair
        for i, name1 in enumerate(dataset_names):
            for name2 in dataset_names[i+1:]:
                df1 = datasets[name1]
                df2 = datasets[name2]
                
                # Find overlapping URLs
                overlap = set(df1['normalized']) & set(df2['normalized'])
                
                if len(overlap) > 0:
                    results['issues'].append(
                        f"CRITICAL: {len(overlap)} URLs overlap between {name1} and {name2}"
                    )
                    logger.error(f"  CRITICAL LEAKAGE: {len(overlap)} URLs in both {name1} and {name2}")
                    logger.error(f"     Examples: {list(overlap)[:3]}")
                else:
                    logger.info(f"  OK No overlap between {name1} and {name2}")
                
                results['statistics'][f'overlap_{name1}_{name2}'] = len(overlap)
    
    def _check_domain_overlap(self, datasets: dict, results: dict):
        """Check for domain-level overlap across datasets."""
        logger.info("\n[2b] Checking for domain-level leakage...")
        
        dataset_names = list(datasets.keys())
        
        # Check each pair for domain overlap
        for i, name1 in enumerate(dataset_names):
            for name2 in dataset_names[i+1:]:
                df1 = datasets[name1]
                df2 = datasets[name2]
                
                urls1 = df1['url'].tolist()
                urls2 = df2['url'].tolist()
                
                # Check domain overlap
                overlap_domains, overlap_count = check_domain_overlap(urls1, urls2)
                
                if overlap_count > 0:
                    results['issues'].append(
                        f"CRITICAL: {overlap_count} domains overlap between {name1} and {name2}"
                    )
                    logger.error(f"  CRITICAL DOMAIN LEAKAGE: {overlap_count} domains in both {name1} and {name2}")
                    logger.error(f"     Example domains: {list(overlap_domains)[:3]}")
                else:
                    logger.info(f"  OK No domain overlap between {name1} and {name2}")
                
                results['statistics'][f'domain_overlap_{name1}_{name2}'] = overlap_count
    
    def _check_label_distribution(self, datasets: dict, results: dict):
        """Check label distribution for imbalance."""
        logger.info("\n[3] Checking label distribution...")
        
        for name, df in datasets.items():
            if 'label' not in df.columns:
                continue
            
            label_counts = df['label'].value_counts()
            total = len(df)
            
            logger.info(f"\n  {name.upper()}:")
            for label, count in label_counts.items():
                pct = count / total * 100
                label_name = 'Phishing' if label == 1 else 'Legitimate'
                logger.info(f"    {label_name} (label={label}): {count} ({pct:.1f}%)")
            
            # Check for severe imbalance
            if len(label_counts) == 2:
                ratio = label_counts.max() / label_counts.min()
                if ratio > 3:
                    results['warnings'].append(
                        f"{name}: Imbalanced labels (ratio {ratio:.1f}:1)"
                    )
                    logger.warning(f"  WARNING Imbalanced: {ratio:.1f}:1 ratio")
            
            results['statistics'][f'{name}_labels'] = label_counts.to_dict()
    
    def _check_url_quality(self, datasets: dict, results: dict):
        """Check URL quality and potential issues."""
        logger.info("\n[4] Checking URL quality...")
        
        for name, df in datasets.items():
            issues_count = 0
            
            # Missing values
            missing = df['url'].isna().sum()
            if missing > 0:
                issues_count += missing
                logger.warning(f"  WARNING {name}: {missing} missing URLs")
            
            # Empty strings
            empty = (df['url'].str.strip() == '').sum()
            if empty > 0:
                issues_count += empty
                logger.warning(f"  WARNING {name}: {empty} empty URLs")
            
            # Very short URLs (likely invalid)
            short = (df['url'].str.len() < 10).sum()
            if short > 0:
                results['warnings'].append(f"{name}: {short} suspiciously short URLs")
                logger.warning(f"  WARNING {name}: {short} URLs shorter than 10 chars")
            
            # URLs without domain
            no_domain = (~df['url'].str.contains(r'\.')).sum()
            if no_domain > 0:
                results['warnings'].append(f"{name}: {no_domain} URLs without domain")
                logger.warning(f"  WARNING {name}: {no_domain} URLs without domain")
            
            if issues_count == 0 and short == 0 and no_domain == 0:
                logger.info(f"  OK {name}: URL quality good")
            
            results['statistics'][f'{name}_quality'] = {
                'missing': int(missing),
                'empty': int(empty),
                'short': int(short),
                'no_domain': int(no_domain)
            }
    
    def _check_feature_leakage(self, datasets: dict, results: dict):
        """Check for potential feature leakage patterns."""
        logger.info("\n[5] Checking for feature leakage patterns...")
        
        train_df = datasets.get('train')
        if train_df is None:
            return
        
        # Check if labels are too correlated with simple features
        if 'label' in train_df.columns:
            # Check HTTPS correlation
            train_df['has_https'] = train_df['url'].str.startswith('https')
            if train_df['has_https'].std() > 0:
                https_corr = train_df[['label', 'has_https']].corr().iloc[0, 1]
                if abs(https_corr) > 0.9:
                    results['warnings'].append(
                        f"High correlation between label and HTTPS: {https_corr:.3f}"
                    )
                    logger.warning(f"  WARNING HTTPS correlation: {https_corr:.3f} (may indicate overfitting)")
            
            # Check if certain TLDs are perfect predictors
            train_df['tld'] = train_df['url'].str.extract(r'\.([a-z]{2,})(?:/|$)', expand=False)
            tld_label_corr = train_df.groupby('tld')['label'].agg(['mean', 'count'])
            perfect_tlds = tld_label_corr[(tld_label_corr['mean'].isin([0.0, 1.0])) & 
                                         (tld_label_corr['count'] > 3)]
            
            if len(perfect_tlds) > 0:
                results['warnings'].append(
                    f"{len(perfect_tlds)} TLDs are perfect predictors (potential leakage)"
                )
                logger.warning(f"  WARNING {len(perfect_tlds)} TLDs perfectly predict labels")
                logger.warning(f"     Examples: {list(perfect_tlds.index)[:5]}")
        
        logger.info("  OK Feature leakage check complete")
    
    def _check_shortcut_features(self, datasets: dict, results: dict):
        """Check for features that are too predictive (potential shortcuts)."""
        logger.info("\n[6] Checking for shortcut features...")
        
        train_df = datasets.get('train')
        if train_df is None or 'label' not in train_df.columns:
            return
        
        shortcut_threshold = 0.85  # If a feature predicts >85%, it's a shortcut
        
        # Check various simple features
        checks = [
            ('HTTPS', train_df['url'].str.startswith('https')),
            ('HTTP', train_df['url'].str.startswith('http://')),
            ('Has_WWW', train_df['url'].str.contains('www')),
            ('Short_URL', train_df['url'].str.len() < 30),
            ('Long_URL', train_df['url'].str.len() > 100),
        ]
        
        shortcut_features = []
        
        for name, feature_series in checks:
            if feature_series.std() == 0:
                continue
            
            # Calculate how well this feature predicts the label
            # For binary features, check both directions
            accuracy_0 = (train_df[feature_series == False]['label'].mean() if (feature_series == False).sum() > 0 else 0.5)
            accuracy_1 = (train_df[feature_series == True]['label'].mean() if (feature_series == True).sum() > 0 else 0.5)
            
            max_accuracy = max(accuracy_0, 1 - accuracy_0, accuracy_1, 1 - accuracy_1)
            
            if max_accuracy > shortcut_threshold:
                shortcut_features.append((name, max_accuracy))
                results['warnings'].append(
                    f"Potential shortcut feature: {name} (accuracy: {max_accuracy:.3f})"
                )
                logger.warning(f"  WARNING Shortcut feature: {name} (accuracy: {max_accuracy:.3f})")
        
        if len(shortcut_features) == 0:
            logger.info("  OK No obvious shortcut features detected")
        
        results['statistics']['shortcut_features'] = [
            {'name': name, 'accuracy': float(acc)} for name, acc in shortcut_features
        ]
    
    def _print_summary(self, results: dict):
        """Print audit summary."""
        logger.info("\n" + "="*60)
        logger.info("AUDIT SUMMARY")
        logger.info("="*60)
        
        if len(results['issues']) == 0 and len(results['warnings']) == 0:
            logger.info("PASSED No critical issues found!")
        else:
            if len(results['issues']) > 0:
                logger.error(f"\nFAILED {len(results['issues'])} CRITICAL ISSUES:")
                for issue in results['issues']:
                    logger.error(f"   - {issue}")
            
            if len(results['warnings']) > 0:
                logger.warning(f"\nWARNING {len(results['warnings'])} WARNINGS:")
                for warning in results['warnings']:
                    logger.warning(f"   - {warning}")
        
        logger.info("\n" + "="*60)


def main():
    """Main entry point for audit script."""
    parser = argparse.ArgumentParser(description='Audit dataset for leakage and quality issues')
    parser.add_argument('--train', type=str, default='data/dataset.csv',
                       help='Path to training dataset')
    parser.add_argument('--test', type=str, default=None,
                       help='Path to test dataset (if separate file)')
    parser.add_argument('--holdout', type=str, default='data/holdout.csv',
                       help='Path to holdout dataset')
    parser.add_argument('--output', type=str, default=None,
                       help='Output JSON file for audit results')
    
    args = parser.parse_args()
    
    # Run audit
    auditor = DataAuditor()
    results = auditor.audit_dataset(
        train_path=args.train,
        test_path=args.test,
        holdout_path=args.holdout
    )
    
    # Save results if requested
    if args.output:
        import json
        with open(args.output, 'w') as f:
            json.dump(results, f, indent=2)
        logger.info(f"\nAudit results saved to {args.output}")
    
    # Exit with error code if critical issues found
    if len(results['issues']) > 0:
        exit(1)


if __name__ == '__main__':
    main()
