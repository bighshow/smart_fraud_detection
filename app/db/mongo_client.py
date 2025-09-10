from pymongo import MongoClient
from pymongo.errors import ConnectionFailure
from typing import Dict, List
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MongoDBClient:
    def __init__(self, connection_string: str, database: str):
        """
        Initialize MongoDB client with connection string and database name.
        
        Args:
            connection_string (str): MongoDB connection string (e.g., "mongodb://localhost:27017")
            database (str): Name of the database
        """
        try:
            self.client = MongoClient(connection_string)
            # Test connection
            self.client.admin.command('ping')
            self.db = self.client[database]
            self.transactions_collection = self.db['transactions']
            logger.info("Successfully connected to MongoDB")
        except ConnectionFailure as e:
            logger.error(f"Failed to connect to MongoDB: {e}")
            raise

    def insert_transaction(self, transaction: Dict) -> str:
        """
        Insert a transaction into the transactions collection.
        
        Args:
            transaction (Dict): Transaction data with fraud score and flag
        
        Returns:
            str: Inserted document ID
        """
        try:
            result = self.transactions_collection.insert_one(transaction)
            logger.info(f"Inserted transaction with ID: {result.inserted_id}")
            return str(result.inserted_id)
        except Exception as e:
            logger.error(f"Error inserting transaction: {e}")
            raise

    def get_transaction(self, transaction_id: str) -> Dict:
        """
        Retrieve a transaction by its ID.
        
        Args:
            transaction_id (str): Transaction ID
        
        Returns:
            Dict: Transaction document or None if not found
        """
        try:
            transaction = self.transactions_collection.find_one({"_id": transaction_id})
            return transaction
        except Exception as e:
            logger.error(f"Error retrieving transaction {transaction_id}: {e}")
            raise

    def get_user_transactions(self, user_id: str, limit: int = 100) -> List[Dict]:
        """
        Retrieve recent transactions for a user, sorted by timestamp (descending).
        
        Args:
            user_id (str): User ID
            limit (int): Maximum number of transactions to return
        
        Returns:
            List[Dict]: List of transaction documents
        """
        try:
            transactions = self.transactions_collection.find({"user_id": user_id}).sort("timestamp", -1).limit(limit)
            return list(transactions)
        except Exception as e:
            logger.error(f"Error retrieving transactions for user {user_id}: {e}")
            raise

    def update_fraud_score(self, transaction_id: str, fraud_score: float, is_fraud: bool) -> None:
        """
        Update a transaction with fraud score and fraud flag.
        
        Args:
            transaction_id (str): Transaction ID
            fraud_score (float): Fraud score from Isolation Forest
            is_fraud (bool): Whether transaction is flagged as fraud
        """
        try:
            self.transactions_collection.update_one(
                {"_id": transaction_id},
                {"$set": {"fraud_score": fraud_score, "is_fraud": is_fraud}}
            )
            logger.info(f"Updated fraud score for transaction {transaction_id}")
        except Exception as e:
            logger.error(f"Error updating fraud score for transaction {transaction_id}: {e}")
            raise

    def close(self):
        """Close the MongoDB connection."""
        try:
            self.client.close()
            logger.info("MongoDB connection closed")
        except Exception as e:
            logger.error(f"Error closing MongoDB connection: {e}")
            raise

# Example usage (for testing)
if __name__ == "__main__":
    # Example configuration
    MONGO_URI = "mongodb://localhost:27017"
    DATABASE_NAME = "fraud_detection"

    # Initialize client
    mongo_client = MongoDBClient(MONGO_URI, DATABASE_NAME)

    # Example transaction
    sample_transaction = {
        "_id": "txn_123",
        "user_id": "user_001",
        "amount": 150.75,
        "merchant": "OnlineStore",
        "category": "Electronics",
        "location": {"lat": 40.7128, "lon": -74.0060},
        "timestamp": "2025-09-10T15:30:00Z",
        "fraud_score": 0.0,
        "is_fraud": False
    }

    # Insert transaction
    txn_id = mongo_client.insert_transaction(sample_transaction)

    # Update fraud score
    mongo_client.update_fraud_score(txn_id, 0.65, True)

    # Retrieve transaction
    retrieved_txn = mongo_client.get_transaction(txn_id)
    print(f"Retrieved transaction: {retrieved_txn}")

    # Get user transactions
    user_txns = mongo_client.get_user_transactions("user_001", limit=10)
    print(f"User transactions: {user_txns}")

    # Close connection
    mongo_client.close()