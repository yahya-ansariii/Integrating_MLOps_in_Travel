#!/bin/bash

# Stop all services for Travel ML Project
echo "Stopping Travel ML Services..."

# Stop MLflow server
pkill -f "mlflow server"

# Stop Airflow webserver
pkill -f "airflow webserver"

# Stop Airflow scheduler
pkill -f "airflow scheduler"

# Stop Streamlit app
pkill -f "streamlit run"

# Stop Flask API
pkill -f "python app.py"

echo "All services stopped!"
