from kafka import KafkaConsumer
import json
from typing import Dict
from ml.isolation_forest_model import FraudDetector
from db.mongo_client import MongoDBClient
from db.redis_client import RedisClient
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class KafkaTransactionConsumer:
    def __init__(
        self,
        bootstrap_servers: str = "localhost:9092",
        topic: str = "transactions",
        group_id: str = "fraud_detection_group",
        mongo_uri: str = "mongodb://localhost:27017",
        mongo_db: str = "fraud_detection",
        redis_host: str = "localhost",
        redis_port: int = 6379,
        redis_db: int = 0
    ):
        """
        Initialize Kafka consumer for processing transactions.
        
        Args:
            bootstrap_servers (str): Kafka bootstrap servers
            topic (str): Kafka topic for transactions
            group_id (str): Consumer group ID
            mongo_uri (str): MongoDB connection string
            mongo_db (str): MongoDB database name
            redis_host (str): Redis host
            redis_port (int): Redis port
            redis_db (int): Redis database number
        """
        try:
            self.consumer = KafkaConsumer(
                topic,
                bootstrap_servers=bootstrap_servers,
                group_id=group_id,
                value_deserializer=lambda x: json.loads(x.decode('utf-8')),
                auto_offset_reset='latest'
            )
            self.fraud_detector = FraudDetector()
            self.mongo_client = MongoDBClient(mongo_uri, mongo_db)
            self.redis_client = RedisClient(redis_host, redis_port, redis_db)
            logger.info("Kafka consumer initialized")
        except Exception as e:
            logger.error(f"Error initializing Kafka consumer: {e}")
            raise

    def process_transactions(self):
        """
        Consume transactions from Kafka, process with fraud detection, and store results.
        """
        try:
            for message in self.consumer:
                transaction = message.value
                transaction_id = transaction.get('transaction_id')
                user_id = transaction.get('user_id')
                
                logger.info(f"Processing transaction {transaction_id}")
                
                # Predict fraud score
                fraud_score, is_fraud = self.fraud_detector.predict(transaction)
                
                # Update transaction with fraud score and flag
                transaction['fraud_score'] = fraud_score
                transaction['is_fraud'] = is_fraud
                
                # Store in MongoDB
                self.mongo_client.insert_transaction(transaction)
                
                # Cache in Redis
                self.redis_client.cache_transaction(user_id, transaction)
                self.redis_client.cache_fraud_score(transaction_id, fraud_score)
                
                logger.info(f"Processed transaction {transaction_id}: score={fraud_score}, is_fraud={is_fraud}")
        except Exception as e:
            logger.error(f"Error processing transactions: {e}")
            raise

    def close(self):
        """
        Close the Kafka consumer and database connections.
        """
        try:
            self.consumer.close()
            self.mongo_client.close()
            self.redis_client.close()
            logger.info("Kafka consumer and database connections closed")
        except Exception as e:
            logger.error(f"Error closing Kafka consumer: {e}")
            raise

if __name__ == "__main__":
    # Initialize consumer
    consumer = KafkaTransactionConsumer(
        bootstrap_servers="localhost:9092",
        topic="transactions",
        group_id="fraud_detection_group",
        mongo_uri="mongodb://localhost:27017",
        mongo_db="fraud_detection",
        redis_host="localhost",
        redis_port=6379,
        redis_db=0
    )

    # Start processing transactions
    consumer.process_transactions()