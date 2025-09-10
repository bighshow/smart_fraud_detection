from kafka import KafkaProducer
import json
from typing import Dict
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class KafkaTransactionProducer:
    def __init__(self, bootstrap_servers: str = "localhost:9092", topic: str = "transactions"):
        """
        Initialize Kafka producer for transactions.
        
        Args:
            bootstrap_servers (str): Kafka bootstrap servers
            topic (str): Kafka topic for transactions
        """
        try:
            self.producer = KafkaProducer(
                bootstrap_servers=bootstrap_servers,
                value_serializer=lambda v: json.dumps(v).encode('utf-8')
            )
            self.topic = topic
            logger.info("Kafka producer initialized")
        except Exception as e:
            logger.error(f"Error initializing Kafka producer: {e}")
            raise

    def send_transaction(self, transaction: Dict) -> None:
        """
        Send a transaction to the Kafka topic.
        
        Args:
            transaction (Dict): Transaction data
        """
        try:
            self.producer.send(self.topic, transaction)
            self.producer.flush()
            logger.info(f"Sent transaction {transaction.get('transaction_id')} to topic {self.topic}")
        except Exception as e:
            logger.error(f"Error sending transaction: {e}")
            raise

    def close(self):
        """
        Close the Kafka producer.
        """
        try:
            self.producer.close()
            logger.info("Kafka producer closed")
        except Exception as e:
            logger.error(f"Error closing Kafka producer: {e}")
            raise

if __name__ == "__main__":
    # Example configuration
    producer = KafkaTransactionProducer(bootstrap_servers="localhost:9092", topic="transactions")

    # Sample transaction
    sample_transaction = {
        "transaction_id": "txn_001",
        "user_id": "user_001",
        "amount": 150.75,
        "merchant": "OnlineStore",
        "category": "Electronics",
        "location": {"lat": 40.7128, "lon": -74.0060},
        "timestamp": "2025-09-10T15:30:00Z"
    }

    # Send transaction
    producer.send_transaction(sample_transaction)

    # Close producer
    producer.close()