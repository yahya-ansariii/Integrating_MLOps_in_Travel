#!/bin/bash

# Travel ML Project Setup Script
echo "Setting up Travel ML Project..."

# Create necessary directories
mkdir -p models
mkdir -p logs
mkdir -p data
mkdir -p api
mkdir -p k8s
mkdir -p airflow/dags
mkdir -p jenkins
mkdir -p mlflow
mkdir -p scripts

# Set permissions
chmod +x scripts/*.sh

# Install Python dependencies
echo "Installing Python dependencies..."
pip install -r requirements.txt

# Install additional dependencies for MLflow
pip install mlflow

# Install additional dependencies for Streamlit
pip install streamlit

# Install additional dependencies for Airflow
pip install apache-airflow

# Install additional dependencies for Jenkins
pip install jenkinsapi

# Create virtual environment (optional)
echo "Creating virtual environment..."
python -m venv venv
source venv/bin/activate

# Install dependencies in virtual environment
pip install -r requirements.txt

echo "Setup completed successfully!"
echo "To activate the virtual environment, run: source venv/bin/activate"
