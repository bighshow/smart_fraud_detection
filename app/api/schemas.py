from pydantic import BaseModel
from typing import Dict, Optional
from datetime import datetime

class Transaction(BaseModel):
    transaction_id: str
    user_id: str
    amount: float
    merchant: str
    category: str
    location: Dict[str, float]  # {lat: float, lon: float}
    timestamp: str

class TransactionResponse(BaseModel):
    transaction_id: str
    fraud_score: Optional[float] = None
    is_fraud: Optional[bool] = None

class FraudScoreResponse(BaseModel):
    transaction_id: str
    fraud_score: float
    is_fraud: bool