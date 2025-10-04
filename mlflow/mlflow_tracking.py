import mlflow
import mlflow.sklearn
import mlflow.pyfunc
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
from sklearn.preprocessing import LabelEncoder, StandardScaler
import joblib
import os
from datetime import datetime

class MLflowTracker:
    def __init__(self, experiment_name="travel_ml_experiments"):
        self.experiment_name = experiment_name
        mlflow.set_experiment(experiment_name)
    
    def log_model_training(self, model, X_train, X_test, y_train, y_test, 
                          model_name, model_params, feature_names):
        """Log model training to MLflow"""
        with mlflow.start_run(run_name=f"{model_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"):
            # Log parameters
            mlflow.log_params(model_params)
            
            # Log model
            mlflow.sklearn.log_model(model, "model")
            
            # Make predictions
            y_pred = model.predict(X_test)
            
            # Calculate metrics
            mse = mean_squared_error(y_test, y_pred)
            rmse = np.sqrt(mse)
            mae = mean_absolute_error(y_test, y_pred)
            r2 = r2_score(y_test, y_pred)
            
            # Log metrics
            mlflow.log_metric("mse", mse)
            mlflow.log_metric("rmse", rmse)
            mlflow.log_metric("mae", mae)
            mlflow.log_metric("r2", r2)
            
            # Log feature importance
            if hasattr(model, 'feature_importances_'):
                feature_importance = pd.DataFrame({
                    'feature': feature_names,
                    'importance': model.feature_importances_
                }).sort_values('importance', ascending=False)
                
                mlflow.log_text(
                    feature_importance.to_string(index=False),
                    "feature_importance.txt"
                )
            
            # Log model signature
            from mlflow.models.signature import infer_signature
            signature = infer_signature(X_train, y_pred)
            mlflow.sklearn.log_model(model, "model", signature=signature)
            
            return mlflow.active_run().info.run_id
    
    def log_data_info(self, df, data_name):
        """Log data information to MLflow"""
        with mlflow.start_run(run_name=f"data_info_{data_name}"):
            # Log data shape
            mlflow.log_metric("rows", len(df))
            mlflow.log_metric("columns", len(df.columns))
            
            # Log missing values
            missing_values = df.isnull().sum()
            mlflow.log_text(
                missing_values.to_string(),
                f"{data_name}_missing_values.txt"
            )
            
            # Log data types
            data_types = df.dtypes
            mlflow.log_text(
                data_types.to_string(),
                f"{data_name}_data_types.txt"
            )
    
    def register_model(self, run_id, model_name, stage="Production"):
        """Register model in MLflow Model Registry"""
        model_uri = f"runs:/{run_id}/model"
        model_version = mlflow.register_model(model_uri, model_name)
        
        # Transition to specified stage
        client = mlflow.tracking.MlflowClient()
        client.transition_model_version_stage(
            name=model_name,
            version=model_version.version,
            stage=stage
        )
        
        return model_version

def train_and_log_model():
    """Example function to train and log a model using MLflow"""
    # Load data
    flights_df = pd.read_csv('flights.csv')
    users_df = pd.read_csv('users.csv')
    hotels_df = pd.read_csv('hotels.csv')
    
    # Initialize MLflow tracker
    tracker = MLflowTracker()
    
    # Log data information
    tracker.log_data_info(flights_df, "flights")
    tracker.log_data_info(users_df, "users")
    tracker.log_data_info(hotels_df, "hotels")
    
    # Feature engineering
    flights_df['date'] = pd.to_datetime(flights_df['date'])
    flights_df['year'] = flights_df['date'].dt.year
    flights_df['month'] = flights_df['date'].dt.month
    flights_df['day'] = flights_df['date'].dt.day
    flights_df['day_of_week'] = flights_df['date'].dt.day_name()
    flights_df['quarter'] = flights_df['date'].dt.quarter
    flights_df['route'] = flights_df['from'] + ' to ' + flights_df['to']
    flights_df['price_per_km'] = flights_df['price'] / flights_df['distance']
    flights_df['price_per_hour'] = flights_df['price'] / flights_df['time']
    
    # Merge with user data
    flights_df = flights_df.merge(users_df, left_on='userCode', right_on='code', how='left')
    
    # Prepare features
    categorical_features = ['flightType', 'agency', 'from', 'to', 'route', 'day_of_week']
    numerical_features = ['time', 'distance', 'year', 'month', 'day', 'quarter', 'price_per_km', 'price_per_hour']
    
    # Encode categorical features
    label_encoders = {}
    for feature in categorical_features:
        le = LabelEncoder()
        flights_df[f'{feature}_encoded'] = le.fit_transform(flights_df[feature].astype(str))
        label_encoders[feature] = le
    
    # Prepare training data
    feature_columns = [f'{f}_encoded' for f in categorical_features] + numerical_features
    X = flights_df[feature_columns]
    y = flights_df['price']
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Train model
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    
    # Log model training
    run_id = tracker.log_model_training(
        model=model,
        X_train=X_train,
        X_test=X_test,
        y_train=y_train,
        y_test=y_test,
        model_name="flight_price_prediction",
        model_params={"n_estimators": 100, "random_state": 42},
        feature_names=feature_columns
    )
    
    # Register model
    model_version = tracker.register_model(run_id, "flight_price_prediction")
    
    print(f"Model logged with run ID: {run_id}")
    print(f"Model registered with version: {model_version.version}")
    
    return model, label_encoders, feature_columns

if __name__ == "__main__":
    train_and_log_model()
