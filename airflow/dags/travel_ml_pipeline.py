from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
from airflow.operators.dummy import DummyOperator
from airflow.sensors.filesystem import FileSensor
from airflow.models import Variable
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, r2_score
import joblib
import os

# Default arguments
default_args = {
    'owner': 'travel-ml-team',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

# Define the DAG
dag = DAG(
    'travel_ml_pipeline',
    default_args=default_args,
    description='Travel ML Pipeline for Flight Price Prediction',
    schedule_interval=timedelta(days=1),
    catchup=False,
    tags=['ml', 'travel', 'prediction']
)

def data_validation():
    """Validate input data quality"""
    print("Starting data validation...")
    
    # Check if data files exist
    data_files = ['flights.csv', 'users.csv', 'hotels.csv']
    for file in data_files:
        if not os.path.exists(f'/opt/airflow/data/{file}'):
            raise FileNotFoundError(f"Data file {file} not found")
    
    # Load and validate flights data
    flights_df = pd.read_csv('/opt/airflow/data/flights.csv')
    
    # Check for required columns
    required_columns = ['travelCode', 'userCode', 'from', 'to', 'flightType', 'price', 'time', 'distance', 'agency', 'date']
    missing_columns = [col for col in required_columns if col not in flights_df.columns]
    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")
    
    # Check for missing values in critical columns
    critical_columns = ['price', 'time', 'distance']
    for col in critical_columns:
        if flights_df[col].isnull().sum() > 0:
            print(f"Warning: {col} has {flights_df[col].isnull().sum()} missing values")
    
    # Check for negative prices
    if (flights_df['price'] <= 0).any():
        print("Warning: Found non-positive prices")
    
    print("Data validation completed successfully")
    return True

def feature_engineering():
    """Perform feature engineering on the dataset"""
    print("Starting feature engineering...")
    
    # Load data
    flights_df = pd.read_csv('/opt/airflow/data/flights.csv')
    users_df = pd.read_csv('/opt/airflow/data/users.csv')
    hotels_df = pd.read_csv('/opt/airflow/data/hotels.csv')
    
    # Convert date column
    flights_df['date'] = pd.to_datetime(flights_df['date'])
    
    # Extract temporal features
    flights_df['year'] = flights_df['date'].dt.year
    flights_df['month'] = flights_df['date'].dt.month
    flights_df['day'] = flights_df['date'].dt.day
    flights_df['day_of_week'] = flights_df['date'].dt.day_name()
    flights_df['quarter'] = flights_df['date'].dt.quarter
    
    # Create route feature
    flights_df['route'] = flights_df['from'] + ' to ' + flights_df['to']
    
    # Calculate derived features
    flights_df['price_per_km'] = flights_df['price'] / flights_df['distance']
    flights_df['price_per_hour'] = flights_df['price'] / flights_df['time']
    
    # Merge with user data for additional features
    flights_df = flights_df.merge(users_df, left_on='userCode', right_on='code', how='left')
    
    # Save processed data
    flights_df.to_csv('/opt/airflow/data/processed_flights.csv', index=False)
    
    print("Feature engineering completed successfully")
    return True

def model_training():
    """Train the flight price prediction model"""
    print("Starting model training...")
    
    # Load processed data
    df = pd.read_csv('/opt/airflow/data/processed_flights.csv')
    
    # Prepare features
    categorical_features = ['flightType', 'agency', 'from', 'to', 'route', 'day_of_week']
    numerical_features = ['time', 'distance', 'year', 'month', 'day', 'quarter', 'price_per_km', 'price_per_hour']
    
    # Encode categorical features
    from sklearn.preprocessing import LabelEncoder
    label_encoders = {}
    
    for feature in categorical_features:
        le = LabelEncoder()
        df[f'{feature}_encoded'] = le.fit_transform(df[feature].astype(str))
        label_encoders[feature] = le
    
    # Prepare training data
    feature_columns = [f'{f}_encoded' for f in categorical_features] + numerical_features
    X = df[feature_columns]
    y = df['price']
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Train model
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    
    # Evaluate model
    y_pred = model.predict(X_test)
    mse = mean_squared_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)
    
    print(f"Model performance - MSE: {mse:.2f}, R²: {r2:.2f}")
    
    # Save model and encoders
    os.makedirs('/opt/airflow/models', exist_ok=True)
    joblib.dump(model, '/opt/airflow/models/flight_price_model.pkl')
    
    for feature, encoder in label_encoders.items():
        joblib.dump(encoder, f'/opt/airflow/models/{feature}_encoder.pkl')
    
    print("Model training completed successfully")
    return True

def model_validation():
    """Validate the trained model"""
    print("Starting model validation...")
    
    # Load model
    model = joblib.load('/opt/airflow/models/flight_price_model.pkl')
    
    # Load test data
    df = pd.read_csv('/opt/airflow/data/processed_flights.csv')
    
    # Prepare features (same as training)
    categorical_features = ['flightType', 'agency', 'from', 'to', 'route', 'day_of_week']
    numerical_features = ['time', 'distance', 'year', 'month', 'day', 'quarter', 'price_per_km', 'price_per_hour']
    
    # Load encoders
    label_encoders = {}
    for feature in categorical_features:
        label_encoders[feature] = joblib.load(f'/opt/airflow/models/{feature}_encoder.pkl')
        df[f'{feature}_encoded'] = label_encoders[feature].transform(df[feature].astype(str))
    
    # Prepare features
    feature_columns = [f'{f}_encoded' for f in categorical_features] + numerical_features
    X = df[feature_columns]
    y = df['price']
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Evaluate model
    y_pred = model.predict(X_test)
    mse = mean_squared_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)
    
    # Set performance thresholds
    min_r2 = 0.7
    max_mse = 1000000
    
    if r2 < min_r2:
        raise ValueError(f"Model R² score {r2:.2f} is below threshold {min_r2}")
    
    if mse > max_mse:
        raise ValueError(f"Model MSE {mse:.2f} is above threshold {max_mse}")
    
    print(f"Model validation passed - MSE: {mse:.2f}, R²: {r2:.2f}")
    return True

# Define tasks
start_task = DummyOperator(
    task_id='start',
    dag=dag
)

data_validation_task = PythonOperator(
    task_id='data_validation',
    python_callable=data_validation,
    dag=dag
)

feature_engineering_task = PythonOperator(
    task_id='feature_engineering',
    python_callable=feature_engineering,
    dag=dag
)

model_training_task = PythonOperator(
    task_id='model_training',
    python_callable=model_training,
    dag=dag
)

model_validation_task = PythonOperator(
    task_id='model_validation',
    python_callable=model_validation,
    dag=dag
)

end_task = DummyOperator(
    task_id='end',
    dag=dag
)

# Define task dependencies
start_task >> data_validation_task >> feature_engineering_task >> model_training_task >> model_validation_task >> end_task
