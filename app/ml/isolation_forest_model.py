import pandas as pd
import numpy as np
import joblib
from typing import Dict, Tuple
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FraudDetector:
    def __init__(self, model_path: str = "fraud_model.pkl"):
        """
        Initialize the fraud detector with a trained Isolation Forest model.
        
        Args:
            model_path (str): Path to the trained model
        """
        self.model_path = model_path
        self.model = None
        self.load_model()

    def load_model(self) -> None:
        """
        Load the trained Isolation Forest model from disk.
        """
        try:
            self.model = joblib.load(self.model_path)
            logger.info(f"Model loaded from {self.model_path}")
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            raise

    def preprocess_transaction(self, transaction: Dict) -> np.ndarray:
        """
        Preprocess a single transaction into features for prediction.
        
        Args:
            transaction (Dict): Transaction data
        
        Returns:
            np.ndarray: Feature vector for prediction
        """
        try:
            # Create DataFrame for a single transaction
            df = pd.DataFrame([transaction])
            
            # Extract hour and day from timestamp
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            df['hour'] = df['timestamp'].dt.hour
            df['day_of_week'] = df['timestamp'].dt.dayofweek
            
            # Set transaction count (default to 1 for single transaction)
            df['transaction_count'] = 1
            
            # Extract location coordinates
            df['lat'] = df['location'].apply(lambda x: x.get('lat', 0.0))
            df['lon'] = df['location'].apply(lambda x: x.get('lon', 0.0))
            
            # Select features
            features = ['amount', 'hour', 'day_of_week', 'lat', 'lon', 'transaction_count']
            X = df[features].fillna(0).values
            return X
        except Exception as e:
            logger.error(f"Error preprocessing transaction: {e}")
            raise

    def predict(self, transaction: Dict) -> Tuple[float, bool]:
        """
        Predict fraud score and flag for a transaction.
        
        Args:
            transaction (Dict): Transaction data
        
        Returns:
            Tuple[float, bool]: Fraud score (0 to 1) and fraud flag
        """
        try:
            X = self.preprocess_transaction(transaction)
            # Isolation Forest returns -1 for anomalies, 1 for normal
            prediction = self.model.predict(X)
            # Convert to score: anomalies have lower decision function values
            score = -self.model.decision_function(X)[0]
            # Normalize score to 0-1 range
            score = (score - min(-1, score)) / (max(1, score) - min(-1, score))
            is_fraud = prediction[0] == -1 or score > 0.6
            logger.info(f"Predicted fraud score: {score}, is_fraud: {is_fraud}")
            return score, is_fraud
        except Exception as e:
            logger.error(f"Error predicting fraud: {e}")
            raise

if __name__ == "__main__":
    # Sample transaction for testing
    sample_transaction = {
        "transaction_id": "txn_001",
        "user_id": "user_001",
        "amount": 5000.00,
        "merchant": "StoreB",
        "category": "Electronics",
        "location": {"lat": 34.0522, "lon": -118.2437},
        "timestamp": "2025-09-10T10:05:00Z"
    }

    # Initialize detector
    detector = FraudDetector()

    # Predict fraud
    score, is_fraud = detector.predict(sample_transaction)
    print(f"Fraud score: {score}, Is fraud: {is_fraud}")