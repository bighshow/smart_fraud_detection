import redis
import json
from typing import Dict, List
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RedisClient:
    def __init__(self, host: str = "localhost", port: int = 6379, db: int = 0):
        """
        Initialize Redis client with connection parameters.
        
        Args:
            host (str): Redis host
            port (int): Redis port
            db (int): Redis database number
        """
        try:
            self.client = redis.Redis(host=host, port=port, db=db, decode_responses=True)
            self.client.ping()
            logger.info("Successfully connected to Redis")
        except redis.ConnectionError as e:
            logger.error(f"Failed to connect to Redis: {e}")
            raise

    def cache_transaction(self, user_id: str, transaction: Dict) -> None:
        """
        Cache a transaction for a user in Redis with a sliding window.
        
        Args:
            user_id (str): User ID
            transaction (Dict): Transaction data
        """
        try:
            key = f"user:{user_id}:transactions"
            self.client.lpush(key, json.dumps(transaction))
            # Keep only the last 10 transactions
            self.client.ltrim(key, 0, 9)
            # Set expiration to 1 hour
            self.client.expire(key, 3600)
            logger.info(f"Cached transaction for user {user_id}")
        except Exception as e:
            logger.error(f"Error caching transaction for user {user_id}: {e}")
            raise

    def get_user_transactions(self, user_id: str) -> List[Dict]:
        """
        Retrieve cached transactions for a user.
        
        Args:
            user_id (str): User ID
        
        Returns:
            List[Dict]: List of cached transaction dictionaries
        """
        try:
            key = f"user:{user_id}:transactions"
            transactions = self.client.lrange(key, 0, -1)
            return [json.loads(txn) for txn in transactions]
        except Exception as e:
            logger.error(f"Error retrieving transactions for user {user_id}: {e}")
            raise

    def cache_fraud_score(self, transaction_id: str, fraud_score: float) -> None:
        """
        Cache fraud score for a transaction.
        
        Args:
            transaction_id (str): Transaction ID
            fraud_score (float): Fraud score
        """
        try:
            key = f"txn:{transaction_id}:fraud_score"
            self.client.setex(key, 3600, fraud_score)
            logger.info(f"Cached fraud score for transaction {transaction_id}")
        except Exception as e:
            logger.error(f"Error caching fraud score for transaction {transaction_id}: {e}")
            raise

    def get_fraud_score(self, transaction_id: str) -> float:
        """
        Retrieve cached fraud score for a transaction.
        
        Args:
            transaction_id (str): Transaction ID
        
        Returns:
            float: Fraud score or None if not found
        """
        try:
            key = f"txn:{transaction_id}:fraud_score"
            score = self.client.get(key)
            return float(score) if score else None
        except Exception as e:
            logger.error(f"Error retrieving fraud score for transaction {transaction_id}: {e}")
            raise

    def close(self):
        """
        Close the Redis connection.
        """
        try:
            self.client.close()
            logger.info("Redis connection closed")
        except Exception as e:
            logger.error(f"Error closing Redis connection: {e}")
            raise

if __name__ == "__main__":
    # Example configuration
    redis_client = RedisClient(host="localhost", port=6379, db=0)

    # Example transaction
    sample_transaction = {
        "transaction_id": "txn_123",
        "user_id": "user_001",
        "amount": 150.75,
        "merchant": "OnlineStore",
        "category": "Electronics",
        "timestamp": "2025-09-10T15:30:00Z"
    }

    # Cache transaction
    redis_client.cache_transaction("user_001", sample_transaction)

    # Cache fraud score
    redis_client.cache_fraud_score("txn_123", 0.65)

    # Retrieve transactions
    transactions = redis_client.get_user_transactions("user_001")
    print(f"Cached transactions: {transactions}")

    # Retrieve fraud score
    score = redis_client.get_fraud_score("txn_123")
    print(f"Cached fraud score: {score}")

    # Close connection
    redis_client.close()