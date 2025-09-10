from fastapi import APIRouter, HTTPException
from typing import List
from .schemas import Transaction, TransactionResponse, FraudScoreResponse
from kafka.producer import KafkaTransactionProducer
from db.mongo_client import MongoDBClient
from db.redis_client import RedisClient
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter()

# Initialize dependencies
kafka_producer = KafkaTransactionProducer(bootstrap_servers="localhost:9092", topic="transactions")
mongo_client = MongoDBClient(connection_string="mongodb://localhost:27017", database="fraud_detection")
redis_client = RedisClient(host="localhost", port=6379, db=0)

@router.post("/transaction", response_model=TransactionResponse)
async def create_transaction(transaction: Transaction):
    """
    Receive a transaction and send it to Kafka for processing.
    """
    try:
        # Convert Pydantic model to dict
        transaction_dict = transaction.dict()
        
        # Send to Kafka
        kafka_producer.send_transaction(transaction_dict)
        
        # Return response
        return TransactionResponse(transaction_id=transaction.transaction_id)
    except Exception as e:
        logger.error(f"Error processing transaction {transaction.transaction_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/fraud_score/{transaction_id}", response_model=FraudScoreResponse)
async def get_fraud_score(transaction_id: str):
    """
    Retrieve fraud score for a transaction from Redis or MongoDB.
    """
    try:
        # Check Redis first
        fraud_score = redis_client.get_fraud_score(transaction_id)
        if fraud_score is not None:
            # Assume is_fraud based on threshold
            is_fraud = fraud_score > 0.6
            return FraudScoreResponse(
                transaction_id=transaction_id,
                fraud_score=fraud_score,
                is_fraud=is_fraud
            )
        
        # Fallback to MongoDB
        transaction = mongo_client.get_transaction(transaction_id)
        if transaction is None:
            raise HTTPException(status_code=404, detail="Transaction not found")
        
        fraud_score = transaction.get("fraud_score", 0.0)
        is_fraud = transaction.get("is_fraud", False)
        
        return FraudScoreResponse(
            transaction_id=transaction_id,
            fraud_score=fraud_score,
            is_fraud=is_fraud
        )
    except Exception as e:
        logger.error(f"Error retrieving fraud score for transaction {transaction_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/user_transactions/{user_id}", response_model=List[TransactionResponse])
async def get_user_transactions(user_id: str, limit: int = 10):
    """
    Retrieve recent transactions for a user from Redis or MongoDB.
    """
    try:
        # Check Redis first
        transactions = redis_client.get_user_transactions(user_id)
        if transactions:
            return [
                TransactionResponse(
                    transaction_id=txn["transaction_id"],
                    fraud_score=txn.get("fraud_score"),
                    is_fraud=txn.get("is_fraud")
                ) for txn in transactions
            ]
        
        # Fallback to MongoDB
        transactions = mongo_client.get_user_transactions(user_id, limit=limit)
        return [
            TransactionResponse(
                transaction_id=txn["_id"],
                fraud_score=txn.get("fraud_score"),
                is_fraud=txn.get("is_fraud")
            ) for txn in transactions
        ]
    except Exception as e:
        logger.error(f"Error retrieving transactions for user {user_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))