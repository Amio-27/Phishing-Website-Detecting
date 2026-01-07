"""
Probability calibration for phishing detection model.
Calibrates model predictions to improve probability estimates.
"""
import logging
from typing import Tuple, Dict, Optional
import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV, calibration_curve
from sklearn.metrics import brier_score_loss
from sklearn.model_selection import train_test_split
import joblib
from pathlib import Path

logger = logging.getLogger(__name__)


class ProbabilityCalibrator:
    """
    Calibrate model probabilities using validation data.
    Supports sigmoid and isotonic calibration methods.
    """
    
    def __init__(self, method: str = 'sigmoid'):
        """
        Initialize calibrator.
        
        Args:
            method: Calibration method - 'sigmoid' or 'isotonic'
        """
        if method not in ['sigmoid', 'isotonic']:
            raise ValueError("Method must be 'sigmoid' or 'isotonic'")
        
        self.method = method
        self.calibrated_model = None
        self.calibration_metrics = {}
    
    def calibrate(
        self,
        model,
        X_train: pd.DataFrame,
        y_train: np.ndarray,
        validation_size: float = 0.2
    ) -> Tuple[object, Dict]:
        """
        Calibrate model using validation split.
        
        Args:
            model: Trained sklearn model
            X_train: Training features
            y_train: Training labels
            validation_size: Fraction for validation split
            
        Returns:
            Tuple of (calibrated_model, metrics_dict)
        """
        logger.info(f"Calibrating model using {self.method} method...")
        
        # Split for calibration (never use test/holdout)
        X_cal_train, X_cal_val, y_cal_train, y_cal_val = train_test_split(
            X_train, y_train,
            test_size=validation_size,
            random_state=42,
            stratify=y_train
        )
        
        logger.info(f"Calibration train: {len(X_cal_train)}, validation: {len(X_cal_val)}")
        
        # Train model on calibration training set first
        model.fit(X_cal_train, y_cal_train)
        
        # Calibrate using validation data with cv=2 (minimum allowed in sklearn 1.8+)
        self.calibrated_model = CalibratedClassifierCV(
            model,
            method=self.method,
            cv=2
        )
        
        # Fit calibration on validation split
        self.calibrated_model.fit(X_cal_val, y_cal_val)
        
        # Compute calibration metrics
        y_pred_proba_uncal = model.predict_proba(X_cal_val)[:, 1]
        y_pred_proba_cal = self.calibrated_model.predict_proba(X_cal_val)[:, 1]
        
        # Brier score (lower is better)
        brier_uncalibrated = brier_score_loss(y_cal_val, y_pred_proba_uncal)
        brier_calibrated = brier_score_loss(y_cal_val, y_pred_proba_cal)
        
        # Calibration curve
        fraction_pos_uncal, mean_pred_uncal = calibration_curve(
            y_cal_val, y_pred_proba_uncal, n_bins=10
        )
        fraction_pos_cal, mean_pred_cal = calibration_curve(
            y_cal_val, y_pred_proba_cal, n_bins=10
        )
        
        self.calibration_metrics = {
            'method': self.method,
            'brier_score_uncalibrated': float(brier_uncalibrated),
            'brier_score_calibrated': float(brier_calibrated),
            'improvement': float(brier_uncalibrated - brier_calibrated),
            'calibration_curve_uncalibrated': {
                'fraction_positives': fraction_pos_uncal.tolist(),
                'mean_predicted': mean_pred_uncal.tolist()
            },
            'calibration_curve_calibrated': {
                'fraction_positives': fraction_pos_cal.tolist(),
                'mean_predicted': mean_pred_cal.tolist()
            },
            'validation_size': len(X_cal_val)
        }
        
        logger.info(f"Brier score - Uncalibrated: {brier_uncalibrated:.4f}, "
                   f"Calibrated: {brier_calibrated:.4f} "
                   f"(improvement: {brier_uncalibrated - brier_calibrated:.4f})")
        
        return self.calibrated_model, self.calibration_metrics
    
    def select_best_method(
        self,
        model,
        X_train: pd.DataFrame,
        y_train: np.ndarray,
        validation_size: float = 0.2
    ) -> Tuple[object, Dict]:
        """
        Try both methods and select the best based on Brier score.
        
        Args:
            model: Trained sklearn model
            X_train: Training features
            y_train: Training labels
            validation_size: Fraction for validation split
            
        Returns:
            Tuple of (best_calibrated_model, best_metrics)
        """
        logger.info("Trying both calibration methods to select best...")
        
        results = {}
        
        for method in ['sigmoid', 'isotonic']:
            calibrator = ProbabilityCalibrator(method=method)
            cal_model, metrics = calibrator.calibrate(
                model, X_train, y_train, validation_size
            )
            results[method] = {
                'model': cal_model,
                'metrics': metrics
            }
        
        # Select best based on calibrated Brier score
        best_method = min(
            results.keys(),
            key=lambda m: results[m]['metrics']['brier_score_calibrated']
        )
        
        logger.info(f"Best calibration method: {best_method}")
        
        best_result = results[best_method]
        best_result['metrics']['selected_method'] = best_method
        
        return best_result['model'], best_result['metrics']
    
    def save_calibrated_model(
        self,
        model,
        metrics: Dict,
        output_path: str
    ):
        """
        Save calibrated model and metrics.
        
        Args:
            model: Calibrated model
            metrics: Calibration metrics
            output_path: Directory to save files
        """
        output_dir = Path(output_path)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Save calibrated model
        model_path = output_dir / 'model_calibrated.joblib'
        joblib.dump(model, model_path)
        logger.info(f"Saved calibrated model to {model_path}")
        
        # Metrics are saved separately by caller
        
    @staticmethod
    def load_calibrated_model(model_path: str):
        """
        Load calibrated model.
        
        Args:
            model_path: Path to calibrated model
            
        Returns:
            Loaded calibrated model
        """
        return joblib.load(model_path)
