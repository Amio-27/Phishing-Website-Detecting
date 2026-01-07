"""
Domain-disjoint data splitting.
Ensures that URLs from the same registrable domain never appear across train/test/holdout splits.
"""
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Tuple, List
import logging
from sklearn.model_selection import train_test_split

from .domain_utils import extract_registrable_domain, get_domain_set

logger = logging.getLogger(__name__)


class DomainDisjointSplitter:
    """
    Split dataset ensuring no domain overlap between train/test/holdout sets.
    """
    
    def __init__(self, random_state: int = 42):
        """
        Initialize the splitter.
        
        Args:
            random_state: Random seed for reproducibility
        """
        self.random_state = random_state
        
    def split_by_domain(
        self,
        df: pd.DataFrame,
        test_size: float = 0.2,
        holdout_size: float = 0.1,
        url_column: str = 'url',
        label_column: str = 'label'
    ) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """
        Split dataframe by domain ensuring no domain overlap.
        
        Args:
            df: DataFrame with URL and label columns
            test_size: Fraction of domains for test set
            holdout_size: Fraction of domains for holdout set
            url_column: Name of URL column
            label_column: Name of label column
            
        Returns:
            Tuple of (train_df, test_df, holdout_df)
        """
        logger.info(f"Starting domain-disjoint split on {len(df)} samples")
        
        # Extract domains for all URLs
        df['_domain'] = df[url_column].apply(extract_registrable_domain)
        
        # Remove URLs without valid domains
        df_valid = df[df['_domain'].notna()].copy()
        if len(df_valid) < len(df):
            logger.warning(f"Removed {len(df) - len(df_valid)} URLs without valid domains")
        
        # Group by domain
        domain_groups = df_valid.groupby('_domain')
        
        # Create domain-level dataset for splitting
        domain_data = []
        for domain, group in domain_groups:
            # Calculate label distribution for this domain
            label_counts = group[label_column].value_counts()
            # Use majority label for domain (for stratification)
            majority_label = label_counts.idxmax()
            domain_data.append({
                'domain': domain,
                'url_count': len(group),
                'label': majority_label,
                'urls': group[url_column].tolist(),
                'labels': group[label_column].tolist()
            })
        
        domain_df = pd.DataFrame(domain_data)
        logger.info(f"Created {len(domain_df)} unique domains")
        
        # Check if we have enough domains for stratified split
        min_domains = int(1 / min(test_size, holdout_size)) + 2
        if len(domain_df) < min_domains:
            logger.warning(f"Dataset has only {len(domain_df)} domains, may not support stratified splitting")
            # Fall back to simple split without stratification
            return self._simple_split(domain_df, test_size, holdout_size, url_column, label_column)
        
        # First split: separate holdout domains
        try:
            train_val_domains, holdout_domains = train_test_split(
                domain_df,
                test_size=holdout_size,
                random_state=self.random_state,
                stratify=domain_df['label']
            )
        except ValueError:
            logger.warning("Stratified split failed, falling back to non-stratified split")
            train_val_domains, holdout_domains = train_test_split(
                domain_df,
                test_size=holdout_size,
                random_state=self.random_state
            )
        
        # Second split: separate test domains from train
        test_size_adjusted = test_size / (1 - holdout_size)
        try:
            train_domains, test_domains = train_test_split(
                train_val_domains,
                test_size=test_size_adjusted,
                random_state=self.random_state,
                stratify=train_val_domains['label']
            )
        except ValueError:
            logger.warning("Stratified split failed, falling back to non-stratified split")
            train_domains, test_domains = train_test_split(
                train_val_domains,
                test_size=test_size_adjusted,
                random_state=self.random_state
            )
        
        # Convert domain splits back to URL-level dataframes
        train_df = self._domains_to_dataframe(train_domains, url_column, label_column)
        test_df = self._domains_to_dataframe(test_domains, url_column, label_column)
        holdout_df = self._domains_to_dataframe(holdout_domains, url_column, label_column)
        
        # Log split statistics
        logger.info(f"Split complete:")
        logger.info(f"  Train: {len(train_df)} URLs from {len(train_domains)} domains")
        logger.info(f"  Test: {len(test_df)} URLs from {len(test_domains)} domains")
        logger.info(f"  Holdout: {len(holdout_df)} URLs from {len(holdout_domains)} domains")
        
        # Verify no domain overlap
        train_domain_set = get_domain_set(train_df[url_column].tolist())
        test_domain_set = get_domain_set(test_df[url_column].tolist())
        holdout_domain_set = get_domain_set(holdout_df[url_column].tolist())
        
        train_test_overlap = train_domain_set & test_domain_set
        train_holdout_overlap = train_domain_set & holdout_domain_set
        test_holdout_overlap = test_domain_set & holdout_domain_set
        
        if train_test_overlap or train_holdout_overlap or test_holdout_overlap:
            logger.error("Domain overlap detected!")
            logger.error(f"  Train-Test overlap: {train_test_overlap}")
            logger.error(f"  Train-Holdout overlap: {train_holdout_overlap}")
            logger.error(f"  Test-Holdout overlap: {test_holdout_overlap}")
            raise ValueError("Domain overlap detected in splits")
        
        logger.info("✓ Verified: Zero domain overlap across all splits")
        
        return train_df, test_df, holdout_df
    
    def _simple_split(
        self,
        domain_df: pd.DataFrame,
        test_size: float,
        holdout_size: float,
        url_column: str,
        label_column: str
    ) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """
        Simple non-stratified domain split for small datasets.
        
        Args:
            domain_df: DataFrame with domain-level data
            test_size: Fraction for test set
            holdout_size: Fraction for holdout set
            url_column: Name of URL column
            label_column: Name of label column
            
        Returns:
            Tuple of (train_df, test_df, holdout_df)
        """
        # Simple random split without stratification
        train_val_domains, holdout_domains = train_test_split(
            domain_df,
            test_size=holdout_size,
            random_state=self.random_state
        )
        
        test_size_adjusted = test_size / (1 - holdout_size)
        train_domains, test_domains = train_test_split(
            train_val_domains,
            test_size=test_size_adjusted,
            random_state=self.random_state
        )
        
        # Convert to URL-level dataframes
        train_df = self._domains_to_dataframe(train_domains, url_column, label_column)
        test_df = self._domains_to_dataframe(test_domains, url_column, label_column)
        holdout_df = self._domains_to_dataframe(holdout_domains, url_column, label_column)
        
        logger.info(f"Simple split complete:")
        logger.info(f"  Train: {len(train_df)} URLs from {len(train_domains)} domains")
        logger.info(f"  Test: {len(test_df)} URLs from {len(test_domains)} domains")
        logger.info(f"  Holdout: {len(holdout_df)} URLs from {len(holdout_domains)} domains")
        
        return train_df, test_df, holdout_df
    
    def _domains_to_dataframe(
        self,
        domain_df: pd.DataFrame,
        url_column: str,
        label_column: str
    ) -> pd.DataFrame:
        """
        Convert domain-level dataframe back to URL-level dataframe.
        
        Args:
            domain_df: DataFrame with 'urls' and 'labels' columns
            url_column: Name for URL column in output
            label_column: Name for label column in output
            
        Returns:
            URL-level DataFrame
        """
        urls = []
        labels = []
        
        for _, row in domain_df.iterrows():
            urls.extend(row['urls'])
            labels.extend(row['labels'])
        
        return pd.DataFrame({
            url_column: urls,
            label_column: labels
        })
    
    def save_splits(
        self,
        train_df: pd.DataFrame,
        test_df: pd.DataFrame,
        holdout_df: pd.DataFrame,
        output_dir: str = 'data/processed'
    ):
        """
        Save train/test/holdout splits to CSV files.
        
        Args:
            train_df: Training dataframe
            test_df: Test dataframe
            holdout_df: Holdout dataframe
            output_dir: Directory to save files
        """
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        train_path = output_path / 'train_domain.csv'
        test_path = output_path / 'test_domain.csv'
        holdout_path = output_path / 'holdout_domain.csv'
        
        train_df.to_csv(train_path, index=False)
        test_df.to_csv(test_path, index=False)
        holdout_df.to_csv(holdout_path, index=False)
        
        logger.info(f"Saved domain-disjoint splits to {output_dir}/")
        logger.info(f"  {train_path}: {len(train_df)} samples")
        logger.info(f"  {test_path}: {len(test_df)} samples")
        logger.info(f"  {holdout_path}: {len(holdout_df)} samples")
