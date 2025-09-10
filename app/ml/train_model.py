import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
import joblib
import logging
from typing import List, Dict

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FraudModelTrainer:
    def __init__(self, model_path: str = "fraud_model.pkl"):
        """
        Initialize the fraud model trainer.
        
        Args:
            model_path (str): Path to save/load the trained model
        """
        self.model_path = model_path
        self.model = IsolationForest(
            contamination=0.01,
            random_state=42,
            n_estimators=100,
            max_samples="auto"
        )

    def preprocess_data(self, transactions: List[Dict]) -> np.ndarray:
        """
        Preprocess transactions into features for training.
        
        Args:
            transactions (List[Dict]): List of transaction dictionaries
        
        Returns:
            np.ndarray: Feature matrix for training
        """
        try:
            df = pd.DataFrame(transactions)
            
            # Feature engineering
            features = [
                'amount',
                'hour',
                'day_of_week',
                'lat',
                'lon',
                'transaction_count'
            ]
            
            # Extract hour and day from timestamp
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            df['hour'] = df['timestamp'].dt.hour
            df['day_of_week'] = df['timestamp'].dt.dayofweek
            
            # Calculate transaction count per user
            df['transaction_count'] = df.groupby('user_id')['timestamp'].transform('count')
            
            # Extract location coordinates
            df['lat'] = df['location'].apply(lambda x: x.get('lat', 0.0))
            df['lon'] = df['location'].apply(lambda x: x.get('lon', 0.0))
            
            # Select features
            X = df[features].fillna(0).values
            return X
        except Exception as e:
            logger.error(f"Error preprocessing data: {e}")
            raise

    def train(self, transactions: List[Dict]) -> None:
        """
        Train the Isolation Forest model.
        
        Args:
            transactions (List[Dict]): List of transaction dictionaries
        """
        try:
            X = self.preprocess_data(transactions)
            self.model.fit(X)
            logger.info("Model training completed")
            self.save_model()
        except Exception as e:
            logger.error(f"Error training model: {e}")
            raise

    def save_model(self) -> None:
        """
        Save the trained model to disk.
        """
        try:
            joblib.dump(self.model, self.model_path)
            logger.info(f"Model saved to {self.model_path}")
        except Exception as e:
            logger.error(f"Error saving model: {e}")
            raise

    def load_model(self) -> None:
        """
        Load the trained model from disk.
        """
        try:
            self.model = joblib.load(self.model_path)
            logger.info(f"Model loaded from {self.model_path}")
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            raise

if __name__ == "__main__":
    # Sample transactions for testing
    sample_transactions = [
        {
            "transaction_id": "txn_001",
            "user_id": "user_001",
            "amount": 100.50,
            "merchant": "StoreA",
            "category": "Retail",
            "location": {"lat": 40.7128, "lon": -74.0060},
            "timestamp": "2025-09-10T10:00:00Z"
        },
        {
            "transaction_id": "txn_002",
            "user_id": "user_001",
            "amount": 5000.00,
            "merchant": "StoreB",
            "category": "Electronics",
            "location": {"lat": 34.0522, "lon": -118.2437},
            "timestamp": "2025-09-10T10:05:00Z"
        }
    ]

    # Initialize trainer
    trainer = FraudModelTrainer()

    # Train model
    trainer.train(sample_transactions)