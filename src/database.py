"""
SQLite database module for logging predictions and requests.
"""
import sqlite3
import json
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PredictionLogger:
    """SQLite logger for prediction history."""
    
    def __init__(self, db_path: str = 'data/predictions.db'):
        """
        Initialize database connection.
        
        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_database()
    
    def _init_database(self):
        """Create database tables if they don't exist."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create predictions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS predictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT NOT NULL,
                prediction INTEGER NOT NULL,
                confidence REAL NOT NULL,
                features TEXT,
                timestamp TEXT NOT NULL,
                source TEXT,
                execution_time REAL
            )
        ''')
        
        # Create index for faster queries
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_timestamp 
            ON predictions(timestamp)
        ''')
        
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_url 
            ON predictions(url)
        ''')
        
        conn.commit()
        conn.close()
        logger.info(f"Database initialized at {self.db_path}")
    
    def log_prediction(self, url: str, prediction: int, confidence: float,
                      features: Optional[Dict] = None, source: str = 'api',
                      execution_time: Optional[float] = None):
        """
        Log a prediction to the database.
        
        Args:
            url: URL that was analyzed
            prediction: Prediction result (0=legit, 1=phishing)
            confidence: Confidence score (probability)
            features: Extracted features dictionary
            source: Source of prediction (api, cli, batch)
            execution_time: Time taken for prediction in seconds
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        features_json = json.dumps(features) if features else None
        timestamp = datetime.now().isoformat()
        
        cursor.execute('''
            INSERT INTO predictions 
            (url, prediction, confidence, features, timestamp, source, execution_time)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (url, prediction, confidence, features_json, timestamp, source, execution_time))
        
        conn.commit()
        conn.close()
    
    def get_recent_predictions(self, limit: int = 100) -> List[Dict]:
        """
        Get recent predictions from database.
        
        Args:
            limit: Maximum number of records to return
        
        Returns:
            List of prediction dictionaries
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, url, prediction, confidence, timestamp, source, execution_time
            FROM predictions
            ORDER BY timestamp DESC
            LIMIT ?
        ''', (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def get_prediction_by_url(self, url: str, limit: int = 10) -> List[Dict]:
        """
        Get predictions for a specific URL.
        
        Args:
            url: URL to search for
            limit: Maximum number of records to return
        
        Returns:
            List of prediction dictionaries
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, url, prediction, confidence, timestamp, source, execution_time
            FROM predictions
            WHERE url = ?
            ORDER BY timestamp DESC
            LIMIT ?
        ''', (url, limit))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def get_statistics(self) -> Dict:
        """
        Get statistics about logged predictions.
        
        Returns:
            Dictionary with statistics
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Total predictions
        cursor.execute('SELECT COUNT(*) FROM predictions')
        total = cursor.fetchone()[0]
        
        # Predictions by label
        cursor.execute('''
            SELECT prediction, COUNT(*) as count
            FROM predictions
            GROUP BY prediction
        ''')
        by_label = dict(cursor.fetchall())
        
        # Average confidence
        cursor.execute('SELECT AVG(confidence) FROM predictions')
        avg_confidence = cursor.fetchone()[0] or 0
        
        # Average execution time
        cursor.execute('SELECT AVG(execution_time) FROM predictions WHERE execution_time IS NOT NULL')
        avg_time = cursor.fetchone()[0] or 0
        
        # Predictions by source
        cursor.execute('''
            SELECT source, COUNT(*) as count
            FROM predictions
            GROUP BY source
        ''')
        by_source = dict(cursor.fetchall())
        
        conn.close()
        
        return {
            'total_predictions': total,
            'phishing_count': by_label.get(1, 0),
            'legitimate_count': by_label.get(0, 0),
            'average_confidence': round(avg_confidence, 4),
            'average_execution_time': round(avg_time, 4),
            'by_source': by_source
        }
    
    def clear_old_records(self, days: int = 30):
        """
        Delete records older than specified days.
        
        Args:
            days: Number of days to keep
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            DELETE FROM predictions
            WHERE datetime(timestamp) < datetime('now', '-' || ? || ' days')
        ''', (days,))
        
        deleted = cursor.rowcount
        conn.commit()
        conn.close()
        
        logger.info(f"Deleted {deleted} records older than {days} days")
        return deleted
