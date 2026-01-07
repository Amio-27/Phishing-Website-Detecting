"""
Tests for training module.
"""
import pytest
import pandas as pd
from src.train import PhishingDetectorTrainer


def test_trainer_initialization():
    """Test trainer initialization."""
    trainer = PhishingDetectorTrainer(include_host=True, include_html=False)
    assert trainer.include_host is True
    assert trainer.include_html is False
    assert trainer.model is None


def test_load_dataset(temp_dataset_file):
    """Test dataset loading."""
    trainer = PhishingDetectorTrainer()
    urls, labels = trainer.load_dataset(temp_dataset_file)
    
    assert len(urls) == len(labels)
    assert len(urls) > 0
    assert all(isinstance(url, str) for url in urls)
    assert all(label in [0, 1] for label in labels)


def test_extract_features_from_urls(sample_dataset):
    """Test feature extraction from URLs."""
    trainer = PhishingDetectorTrainer(include_host=True, include_html=False)
    urls = sample_dataset['url']
    
    features_df = trainer.extract_features_from_urls(urls)
    
    assert len(features_df) == len(urls)
    assert len(features_df.columns) > 0
    assert trainer.feature_names is not None


def test_train_model(sample_dataset):
    """Test model training."""
    trainer = PhishingDetectorTrainer(include_host=True, include_html=False)
    
    # Extract features
    features_df = trainer.extract_features_from_urls(sample_dataset['url'])
    labels = sample_dataset['label']
    
    # Train model
    model = trainer.train_model(features_df, labels)
    
    assert model is not None
    assert trainer.model is not None


def test_evaluate_model(sample_dataset):
    """Test model evaluation."""
    trainer = PhishingDetectorTrainer(include_host=True, include_html=False)
    
    # Extract features and train
    features_df = trainer.extract_features_from_urls(sample_dataset['url'])
    labels = sample_dataset['label']
    trainer.train_model(features_df, labels)
    
    # Evaluate
    metrics = trainer.evaluate_model(features_df, labels)
    
    assert 'accuracy' in metrics
    assert 'precision' in metrics
    assert 'recall' in metrics
    assert 'f1_score' in metrics
    assert 'roc_auc' in metrics
    assert 'confusion_matrix' in metrics
    assert 0 <= metrics['accuracy'] <= 1


def test_get_feature_importance(sample_dataset):
    """Test feature importance extraction."""
    trainer = PhishingDetectorTrainer(include_host=True, include_html=False)
    
    # Extract features and train
    features_df = trainer.extract_features_from_urls(sample_dataset['url'])
    labels = sample_dataset['label']
    trainer.train_model(features_df, labels)
    
    # Get importance
    importance_df = trainer.get_feature_importance(top_n=5)
    
    assert len(importance_df) <= 5
    assert 'feature' in importance_df.columns
    assert 'importance' in importance_df.columns


def test_save_model(sample_dataset, tmp_path):
    """Test model saving."""
    trainer = PhishingDetectorTrainer(include_host=True, include_html=False)
    
    # Extract features and train
    features_df = trainer.extract_features_from_urls(sample_dataset['url'])
    labels = sample_dataset['label']
    trainer.train_model(features_df, labels)
    
    # Save model
    output_dir = tmp_path / "test_models"
    trainer.save_model(str(output_dir))
    
    # Check files exist
    assert (output_dir / 'model.joblib').exists()
    assert (output_dir / 'feature_names.json').exists()
    assert (output_dir / 'metadata.json').exists()


def test_train_and_evaluate_pipeline(temp_dataset_file, tmp_path):
    """Test complete training pipeline."""
    trainer = PhishingDetectorTrainer(include_host=True, include_html=False)
    
    output_dir = tmp_path / "test_models"
    
    # Run full pipeline
    trainer.train_and_evaluate(
        csv_path=temp_dataset_file,
        test_size=0.3,
        output_dir=str(output_dir)
    )
    
    # Verify model was saved
    assert (output_dir / 'model.joblib').exists()
    assert trainer.model is not None
    assert len(trainer.metadata) > 0
