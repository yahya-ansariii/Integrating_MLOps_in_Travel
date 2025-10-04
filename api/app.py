"""
Flask REST API for Flight Price Prediction
This API serves the trained machine learning model for real-time price predictions.
"""

from flask import Flask, request, jsonify
import pandas as pd
import numpy as np
import joblib
import os
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Global variables for model and preprocessors
model = None
scaler = None
encoders = {}

def load_model():
    """Load the trained model and preprocessors"""
    global model, scaler, encoders
    
    try:
        # Load the model
        model = joblib.load('models/best_flight_price_model.pkl')
        scaler = joblib.load('models/price_scaler.pkl')
        
        # Load encoders
        encoders['flight_type'] = joblib.load('models/flight_type_encoder.pkl')
        encoders['agency'] = joblib.load('models/agency_encoder.pkl')
        encoders['from'] = joblib.load('models/from_encoder.pkl')
        encoders['to'] = joblib.load('models/to_encoder.pkl')
        encoders['route'] = joblib.load('models/route_encoder.pkl')
        encoders['day_of_week'] = joblib.load('models/day_of_week_encoder.pkl')
        
        logger.info("Model and preprocessors loaded successfully")
        return True
    except Exception as e:
        logger.error(f"Error loading model: {str(e)}")
        return False

def preprocess_input(data):
    """Preprocess input data for prediction"""
    try:
        # Create a DataFrame from input data
        df = pd.DataFrame([data])
        
        # Convert date to datetime and extract features
        df['date'] = pd.to_datetime(df['date'], format='%Y-%m-%d')
        df['year'] = df['date'].dt.year
        df['month'] = df['date'].dt.month
        df['day'] = df['date'].dt.day
        df['day_of_week'] = df['date'].dt.day_name()
        df['quarter'] = df['date'].dt.quarter
        
        # Create route feature
        df['route'] = df['from'] + ' to ' + df['to']
        
        # Create derived features
        df['price_per_km'] = df['price'] / df['distance'] if df['distance'].iloc[0] > 0 else 0
        df['price_per_hour'] = df['price'] / df['time'] if df['time'].iloc[0] > 0 else 0
        
        # Encode categorical variables
        df['flightType_encoded'] = encoders['flight_type'].transform(df['flightType'])
        df['agency_encoded'] = encoders['agency'].transform(df['agency'])
        df['from_encoded'] = encoders['from'].transform(df['from'])
        df['to_encoded'] = encoders['to'].transform(df['to'])
        df['route_encoded'] = encoders['route'].transform(df['route'])
        df['day_of_week_encoded'] = encoders['day_of_week'].transform(df['day_of_week'])
        
        # Select features for prediction
        feature_cols = [
            'flightType_encoded', 'agency_encoded', 'from_encoded', 'to_encoded',
            'time', 'distance', 'year', 'month', 'day', 'quarter',
            'day_of_week_encoded', 'route_encoded', 'price_per_km', 'price_per_hour'
        ]
        
        X = df[feature_cols]
        
        # Scale the features
        X_scaled = scaler.transform(X)
        
        return X_scaled
    except Exception as e:
        logger.error(f"Error preprocessing input: {str(e)}")
        raise e

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'model_loaded': model is not None
    })

@app.route('/predict', methods=['POST'])
def predict_price():
    """Predict flight price based on input features"""
    try:
        # Check if model is loaded
        if model is None:
            return jsonify({'error': 'Model not loaded'}), 500
        
        # Get input data
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['flightType', 'agency', 'from', 'to', 'time', 'distance', 'date']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Preprocess input
        X = preprocess_input(data)
        
        # Make prediction
        prediction = model.predict(X)[0]
        
        # Prepare response
        response = {
            'predicted_price': float(prediction),
            'input_features': {
                'flight_type': data['flightType'],
                'agency': data['agency'],
                'from': data['from'],
                'to': data['to'],
                'time': data['time'],
                'distance': data['distance'],
                'date': data['date']
            },
            'timestamp': datetime.now().isoformat()
        }
        
        logger.info(f"Prediction made: {prediction}")
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"Error making prediction: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/predict/batch', methods=['POST'])
def predict_batch():
    """Predict flight prices for multiple flights"""
    try:
        if model is None:
            return jsonify({'error': 'Model not loaded'}), 500
        
        data = request.get_json()
        flights = data.get('flights', [])
        
        if not flights:
            return jsonify({'error': 'No flights provided'}), 400
        
        predictions = []
        for i, flight in enumerate(flights):
            try:
                X = preprocess_input(flight)
                prediction = model.predict(X)[0]
                predictions.append({
                    'index': i,
                    'predicted_price': float(prediction),
                    'input_features': flight
                })
            except Exception as e:
                predictions.append({
                    'index': i,
                    'error': str(e),
                    'input_features': flight
                })
        
        response = {
            'predictions': predictions,
            'total_flights': len(flights),
            'successful_predictions': len([p for p in predictions if 'error' not in p]),
            'timestamp': datetime.now().isoformat()
        }
        
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"Error in batch prediction: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/model/info', methods=['GET'])
def model_info():
    """Get information about the loaded model"""
    if model is None:
        return jsonify({'error': 'Model not loaded'}), 500
    
    return jsonify({
        'model_type': type(model).__name__,
        'features': [
            'flightType_encoded', 'agency_encoded', 'from_encoded', 'to_encoded',
            'time', 'distance', 'year', 'month', 'day', 'quarter',
            'day_of_week_encoded', 'route_encoded', 'price_per_km', 'price_per_hour'
        ],
        'model_loaded_at': datetime.now().isoformat()
    })

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    # Load model on startup
    if load_model():
        logger.info("Starting Flask API server...")
        app.run(host='0.0.0.0', port=5000, debug=False)
    else:
        logger.error("Failed to load model. Exiting...")
        exit(1)
