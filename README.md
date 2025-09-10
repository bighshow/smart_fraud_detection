# Smart Real-Time Fraud Detection System

A beginner-friendly, fully functional system for detecting fraudulent transactions in real-time using a modern tech stack.

## Overview

This project implements a real-time fraud detection system that processes transactions, scores them for fraud risk using an Isolation Forest model, and provides a simple dashboard to view results. It leverages FastAPI, Kafka, Redis, MongoDB, and a minimal HTML frontend.

## Tech Stack

- **FastAPI**: REST API for receiving transactions and querying fraud scores.
- **Kafka**: Streams transactions for real-time processing.
- **Redis**: Caches recent transactions and fraud scores for fast lookups.
- **MongoDB**: Stores historical transactions and fraud data.
- **Isolation Forest**: Unsupervised ML model for anomaly detection.
- **HTML/CSS/JS**: Minimal frontend dashboard for viewing flagged transactions.

## Directory Structure

```
smart_fraud_detection/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── api/
│   │   ├── endpoints.py
│   │   └── schemas.py
│   ├── ml/
│   │   ├── isolation_forest_model.py
│   │   └── train_model.py
│   ├── db/
│   │   ├── mongo_client.py
│   │   └── redis_client.py
│   └── kafka/
│       ├── producer.py
│       └── consumer.py
│
├── data/
│   └── sample_transactions.csv
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
├── requirements.txt
├── README.md
```

## Setup Instructions

1. **Prerequisites**:
   - Python 3.8+
   - MongoDB (running on `localhost:27017`)
   - Redis (running on `localhost:6379`)
   - Kafka (running on `localhost:9092`)
   - Install dependencies: `pip install -r requirements.txt`

2. **Install Dependencies**:
   ```bash
   pip install fastapi uvicorn pymongo redis kafka-python pandas numpy scikit-learn joblib
   ```

3. **Start Services**:
   - Ensure MongoDB, Redis, and Kafka are running locally.
   - Start the FastAPI server:
     ```bash
     python app/main.py
     ```
   - Start the Kafka consumer:
     ```bash
     python app/kafka/consumer.py
     ```

4. **Train the Model**:
   - Run the model training script:
     ```bash
     python app/ml/train_model.py
     ```

5. **Access the Dashboard**:
   - Open `frontend/index.html` in a browser.
   - Enter a user ID to fetch and display recent transactions.

## Usage

1. **Submit a Transaction**:
   - Send a POST request to `http://localhost:8000/transaction` with a JSON payload:
     ```json
     {
         "transaction_id": "txn_001",
         "user_id": "user_001",
         "amount": 150.75,
         "merchant": "OnlineStore",
         "category": "Electronics",
         "location": {"lat": 40.7128, "lon": -74.0060},
         "timestamp": "2025-09-10T15:30:00Z"
     }
     ```

2. **Check Fraud Score**:
   - Query the fraud score via GET request:
     ```bash
     curl http://localhost:8000/fraud_score/txn_001
     ```

3. **View User Transactions**:
   - Fetch recent transactions for a user:
     ```bash
     curl http://localhost:8000/user_transactions/user_001
     ```

## Features

- **Real-Time Processing**: Transactions are streamed via Kafka and scored instantly.
- **Fraud Detection**: Uses Isolation Forest to detect anomalies based on amount, time, location, and frequency.
- **Caching**: Redis stores recent transactions for fast anomaly checks.
- **Persistence**: MongoDB stores historical data for audits and analysis.
- **Dashboard**: Simple HTML interface to view flagged transactions.

## Notes

- The system assumes Kafka, Redis, and MongoDB are running locally with default configurations.
- The Isolation Forest model is pre-trained and saved as `fraud_model.pkl`.
- The frontend is minimal and can be tested with Postman or curl if preferred.