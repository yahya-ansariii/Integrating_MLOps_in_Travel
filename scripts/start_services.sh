#!/bin/bash

# Start all services for Travel ML Project
echo "Starting Travel ML Services..."

# Start MLflow server
echo "Starting MLflow server..."
mlflow server --backend-store-uri sqlite:///mlflow.db --default-artifact-root ./mlruns --host 0.0.0.0 --port 5000 &

# Start Airflow webserver
echo "Starting Airflow webserver..."
airflow webserver --port 8080 &

# Start Airflow scheduler
echo "Starting Airflow scheduler..."
airflow scheduler &

# Start Streamlit app
echo "Starting Streamlit app..."
streamlit run streamlit_app.py --server.port 8501 &

# Start Flask API
echo "Starting Flask API..."
cd api
python app.py &

echo "All services started!"
echo "MLflow UI: http://localhost:5000"
echo "Airflow UI: http://localhost:8080"
echo "Streamlit App: http://localhost:8501"
echo "Flask API: http://localhost:5000"
