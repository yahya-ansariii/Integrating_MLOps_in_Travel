# API Documentation - Travel Analytics & MLOps Project

This document provides comprehensive API documentation for the Travel Analytics project.

## 🌐 Base URL

- **Local Development**: `http://localhost:5000`
- **Production**: `https://your-domain.com`

## 🔐 Authentication

Currently, the API does not require authentication. For production deployment, consider implementing:
- API Key authentication
- JWT tokens
- OAuth 2.0

## 📊 Endpoints

### 1. Health Check

Check if the API service is running and healthy.

```http
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:00Z",
  "version": "1.0.0"
}
```

**Status Codes:**
- `200 OK`: Service is healthy
- `500 Internal Server Error`: Service is unhealthy

---

### 2. Flight Price Prediction

Predict flight prices based on various features.

```http
POST /predict_flight_price
Content-Type: application/json
```

**Request Body:**
```json
{
  "flightType": "Economy",
  "agency": "Airline A",
  "from": "New York",
  "to": "Los Angeles",
  "time": 5.5,
  "distance": 2500,
  "date": "12/25/2024"
}
```

**Request Parameters:**

| Parameter | Type | Required | Description | Example |
|-----------|------|----------|-------------|---------|
| `flightType` | string | Yes | Type of flight class | "Economy", "Business", "First Class" |
| `agency` | string | Yes | Airline or agency name | "Airline A", "Airline B" |
| `from` | string | Yes | Departure city | "New York", "Los Angeles" |
| `to` | string | Yes | Destination city | "Los Angeles", "Chicago" |
| `time` | number | Yes | Flight duration in hours | 5.5, 3.2 |
| `distance` | number | Yes | Distance in kilometers | 2500, 1500 |
| `date` | string | Yes | Flight date (MM/DD/YYYY) | "12/25/2024", "01/15/2024" |

**Response:**
```json
{
  "predicted_price": 450.75,
  "confidence": 0.85,
  "model_version": "1.0.0",
  "prediction_time": "2024-01-15T10:30:00Z"
}
```

**Response Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `predicted_price` | number | Predicted flight price in USD |
| `confidence` | number | Model confidence score (0-1) |
| `model_version` | string | Version of the model used |
| `prediction_time` | string | Timestamp of prediction |

**Status Codes:**
- `200 OK`: Prediction successful
- `400 Bad Request`: Invalid input parameters
- `500 Internal Server Error`: Model prediction failed

**Error Response:**
```json
{
  "error": "Missing required parameters",
  "details": "The following parameters are required: flightType, agency, from, to, time, distance, date"
}
```

---

### 3. Gender Classification

Classify user gender based on demographic and behavioral data.

```http
POST /classify_gender
Content-Type: application/json
```

**Request Body:**
```json
{
  "age": 28,
  "company": "Tech Corp",
  "total_spent": 2500.50,
  "travel_frequency": 12,
  "avg_flight_duration": 4.2,
  "preferred_hotel_type": "Luxury"
}
```

**Request Parameters:**

| Parameter | Type | Required | Description | Example |
|-----------|------|----------|-------------|---------|
| `age` | number | Yes | User age | 25, 35, 45 |
| `company` | string | Yes | Company name | "Tech Corp", "Finance Inc" |
| `total_spent` | number | Yes | Total travel spending | 2500.50, 1500.00 |
| `travel_frequency` | number | Yes | Number of trips per year | 12, 6, 24 |
| `avg_flight_duration` | number | Yes | Average flight duration | 4.2, 2.5 |
| `preferred_hotel_type` | string | Yes | Preferred hotel category | "Luxury", "Budget", "Business" |

**Response:**
```json
{
  "predicted_gender": "Female",
  "confidence": 0.78,
  "probabilities": {
    "Male": 0.22,
    "Female": 0.78
  },
  "model_version": "1.0.0"
}
```

**Status Codes:**
- `200 OK`: Classification successful
- `400 Bad Request`: Invalid input parameters
- `500 Internal Server Error`: Classification failed

---

### 4. Hotel Recommendations

Get personalized hotel recommendations for a user.

```http
POST /recommend_hotels
Content-Type: application/json
```

**Request Body:**
```json
{
  "user_id": "user_123",
  "destination": "New York",
  "budget_range": {
    "min": 100,
    "max": 300
  },
  "preferred_amenities": ["WiFi", "Pool", "Gym"],
  "trip_duration": 3
}
```

**Request Parameters:**

| Parameter | Type | Required | Description | Example |
|-----------|------|----------|-------------|---------|
| `user_id` | string | Yes | Unique user identifier | "user_123" |
| `destination` | string | Yes | Travel destination | "New York", "Los Angeles" |
| `budget_range` | object | Yes | Price range for hotels | `{"min": 100, "max": 300}` |
| `preferred_amenities` | array | No | List of preferred amenities | `["WiFi", "Pool", "Gym"]` |
| `trip_duration` | number | No | Number of nights | 3, 7 |

**Response:**
```json
{
  "recommendations": [
    {
      "hotel_id": "hotel_456",
      "hotel_name": "Grand Plaza Hotel",
      "location": "New York",
      "price_per_night": 250.00,
      "rating": 4.5,
      "match_score": 0.92,
      "amenities": ["WiFi", "Pool", "Gym", "Spa"]
    },
    {
      "hotel_id": "hotel_789",
      "hotel_name": "Business Center Hotel",
      "location": "New York",
      "price_per_night": 180.00,
      "rating": 4.2,
      "match_score": 0.85,
      "amenities": ["WiFi", "Gym", "Conference Room"]
    }
  ],
  "total_recommendations": 2,
  "model_version": "1.0.0"
}
```

**Status Codes:**
- `200 OK`: Recommendations generated successfully
- `400 Bad Request`: Invalid input parameters
- `404 Not Found`: User not found
- `500 Internal Server Error`: Recommendation generation failed

---

## 🧪 Testing the API

### Using cURL

#### Health Check
```bash
curl -X GET http://localhost:5000/health
```

#### Flight Price Prediction
```bash
curl -X POST http://localhost:5000/predict_flight_price \
  -H "Content-Type: application/json" \
  -d '{
    "flightType": "Economy",
    "agency": "Airline A",
    "from": "New York",
    "to": "Los Angeles",
    "time": 5.5,
    "distance": 2500,
    "date": "12/25/2024"
  }'
```

#### Gender Classification
```bash
curl -X POST http://localhost:5000/classify_gender \
  -H "Content-Type: application/json" \
  -d '{
    "age": 28,
    "company": "Tech Corp",
    "total_spent": 2500.50,
    "travel_frequency": 12,
    "avg_flight_duration": 4.2,
    "preferred_hotel_type": "Luxury"
  }'
```

#### Hotel Recommendations
```bash
curl -X POST http://localhost:5000/recommend_hotels \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user_123",
    "destination": "New York",
    "budget_range": {"min": 100, "max": 300},
    "preferred_amenities": ["WiFi", "Pool", "Gym"],
    "trip_duration": 3
  }'
```

### Using Python

```python
import requests
import json

# Base URL
base_url = "http://localhost:5000"

# Health check
response = requests.get(f"{base_url}/health")
print("Health Status:", response.json())

# Flight price prediction
flight_data = {
    "flightType": "Economy",
    "agency": "Airline A",
    "from": "New York",
    "to": "Los Angeles",
    "time": 5.5,
    "distance": 2500,
    "date": "12/25/2024"
}

response = requests.post(
    f"{base_url}/predict_flight_price",
    json=flight_data
)
print("Predicted Price:", response.json())
```

### Using Postman

1. **Import Collection**: Import the provided Postman collection
2. **Set Environment**: Configure the base URL variable
3. **Run Tests**: Execute individual requests or the entire collection

## 📊 Response Codes

| Code | Description | When to Use |
|------|-------------|-------------|
| `200 OK` | Request successful | Successful GET/POST requests |
| `201 Created` | Resource created | Successful resource creation |
| `400 Bad Request` | Invalid request | Missing or invalid parameters |
| `401 Unauthorized` | Authentication required | Missing or invalid authentication |
| `403 Forbidden` | Access denied | Insufficient permissions |
| `404 Not Found` | Resource not found | Endpoint or resource doesn't exist |
| `422 Unprocessable Entity` | Validation error | Data validation failed |
| `500 Internal Server Error` | Server error | Unexpected server error |
| `503 Service Unavailable` | Service unavailable | Service temporarily down |

## 🔧 Error Handling

### Error Response Format
```json
{
  "error": "Error type",
  "message": "Human-readable error message",
  "details": "Additional error details",
  "timestamp": "2024-01-15T10:30:00Z",
  "request_id": "req_123456789"
}
```

### Common Error Types

#### Validation Errors
```json
{
  "error": "ValidationError",
  "message": "Invalid input parameters",
  "details": {
    "flightType": "This field is required",
    "time": "Must be a positive number"
  }
}
```

#### Model Errors
```json
{
  "error": "ModelError",
  "message": "Model prediction failed",
  "details": "Unable to load model or make prediction"
}
```

#### Service Errors
```json
{
  "error": "ServiceError",
  "message": "Service temporarily unavailable",
  "details": "Please try again later"
}
```

## 📈 Rate Limiting

Currently, no rate limiting is implemented. For production deployment, consider:

```python
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    app,
    key_func=get_remote_address,
    default_limits=["1000 per hour"]
)

@app.route('/predict_flight_price', methods=['POST'])
@limiter.limit("100 per hour")
def predict_flight_price():
    # Implementation
    pass
```

## 🔒 Security Headers

For production deployment, add security headers:

```python
from flask_talisman import Talisman

Talisman(app, force_https=True)
```

## 📊 Monitoring and Logging

### Request Logging
```python
import logging
from flask import request
import time

@app.before_request
def log_request_info():
    logging.info(f"Request: {request.method} {request.url}")
    logging.info(f"Headers: {dict(request.headers)}")
    logging.info(f"Body: {request.get_json()}")

@app.after_request
def log_response_info(response):
    logging.info(f"Response: {response.status_code}")
    return response
```

### Performance Metrics
```python
from prometheus_client import Counter, Histogram, generate_latest

REQUEST_COUNT = Counter('api_requests_total', 'Total API requests', ['method', 'endpoint'])
REQUEST_DURATION = Histogram('api_request_duration_seconds', 'API request duration')

@app.before_request
def before_request():
    request.start_time = time.time()

@app.after_request
def after_request(response):
    REQUEST_COUNT.labels(method=request.method, endpoint=request.endpoint).inc()
    REQUEST_DURATION.observe(time.time() - request.start_time)
    return response
```

## 🚀 Deployment Considerations

### Environment Variables
```bash
# Production environment
export FLASK_ENV=production
export FLASK_DEBUG=False
export MODEL_PATH=/app/models
export LOG_LEVEL=INFO
```

### Health Checks
```python
@app.route('/health')
def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0",
        "models_loaded": check_models_loaded()
    }
```

### Graceful Shutdown
```python
import signal
import sys

def signal_handler(sig, frame):
    print('Gracefully shutting down...')
    sys.exit(0)

signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)
```

## 📚 SDK Examples

### Python SDK
```python
from travel_ml_client import TravelMLClient

client = TravelMLClient(base_url="http://localhost:5000")

# Predict flight price
price = client.predict_flight_price(
    flight_type="Economy",
    agency="Airline A",
    from_city="New York",
    to_city="Los Angeles",
    time=5.5,
    distance=2500,
    date="12/25/2024"
)

# Classify gender
gender = client.classify_gender(
    age=28,
    company="Tech Corp",
    total_spent=2500.50
)

# Get hotel recommendations
hotels = client.recommend_hotels(
    user_id="user_123",
    destination="New York",
    budget_range={"min": 100, "max": 300}
)
```

### JavaScript SDK
```javascript
const TravelMLClient = require('travel-ml-client');

const client = new TravelMLClient('http://localhost:5000');

// Predict flight price
const price = await client.predictFlightPrice({
  flightType: 'Economy',
  agency: 'Airline A',
  from: 'New York',
  to: 'Los Angeles',
  time: 5.5,
  distance: 2500,
  date: '12/25/2024'
});

// Classify gender
const gender = await client.classifyGender({
  age: 28,
  company: 'Tech Corp',
  totalSpent: 2500.50
});
```

---

**📞 Support**: For API support, create an issue on GitHub or contact the development team.
