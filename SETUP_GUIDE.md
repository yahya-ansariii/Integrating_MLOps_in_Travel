# Complete Setup Guide - Travel Analytics & MLOps Project

This comprehensive guide will walk you through setting up the entire Travel Analytics & MLOps project on your system.

## 📋 Prerequisites

### System Requirements
- **OS**: Windows 10/11, macOS 10.15+, or Linux (Ubuntu 18.04+)
- **RAM**: Minimum 8GB (16GB recommended)
- **Storage**: At least 10GB free space
- **CPU**: Multi-core processor (4+ cores recommended)

### Required Software
- **Python 3.9+** ([Download](https://www.python.org/downloads/))
- **Git** ([Download](https://git-scm.com/downloads))
- **Docker Desktop** ([Download](https://www.docker.com/products/docker-desktop))
- **Kubernetes** (for production deployment)
- **Jupyter Notebook** (included with Anaconda)

### Optional but Recommended
- **Anaconda/Miniconda** for Python environment management
- **VS Code** with Python extension
- **Postman** for API testing

## 🚀 Installation Steps

### Step 1: Clone the Repository

```bash
# Clone the repository
git clone https://github.com/yahya-ansariii/Integrating_MLOps_in_Travel.git
cd Integrating_MLOps_in_Travel

# Verify files are present
ls -la
```

### Step 2: Python Environment Setup

#### Option A: Using Anaconda (Recommended)
```bash
# Create conda environment
conda create -n travel-ml python=3.9
conda activate travel-ml

# Install dependencies
pip install -r requirements.txt
```

#### Option B: Using Virtual Environment
```bash
# Create virtual environment
python -m venv venv

# Activate environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 3: Verify Installation

```bash
# Check Python version
python --version

# Check installed packages
pip list

# Test imports
python -c "import pandas, numpy, sklearn, flask, streamlit; print('All packages imported successfully!')"
```

## 📊 Data Setup

### Step 1: Verify Data Files
Ensure these files are in your project root:
- `flights.csv` (271,888 records)
- `hotels.csv` (40,553 records)  
- `users.csv` (1,341 records)

### Step 2: Data Validation
```bash
# Check data file sizes
python -c "
import pandas as pd
print('Flights:', len(pd.read_csv('flights.csv')))
print('Hotels:', len(pd.read_csv('hotels.csv')))
print('Users:', len(pd.read_csv('users.csv')))
"
```

## 🤖 Model Training

### Step 1: Train Flight Price Prediction Model
```bash
# Start Jupyter Notebook
jupyter notebook

# Open and run: price_prediction.ipynb
# This will create: best_flight_price_model.pkl and encoders
```

### Step 2: Train Gender Classification Model
```bash
# In Jupyter, open and run: gender_classification.ipynb
# This will create: best_gender_classification_model.pkl
```

### Step 3: Train Travel Recommendation System
```bash
# In Jupyter, open and run: travel_recommendation.ipynb
# This will create recommendation system components
```

### Step 4: Verify Model Files
```bash
# Check if model files are created
ls -la *.pkl
ls -la models/
```

## 🚀 Service Deployment

### Option 1: Local Development (Recommended for testing)

#### Start All Services
```bash
# Make scripts executable
chmod +x scripts/*.sh

# Start all services
./scripts/start_services.sh
```

#### Individual Service Commands
```bash
# 1. MLflow Server
mlflow server --backend-store-uri sqlite:///mlflow.db --default-artifact-root ./mlruns --host 0.0.0.0 --port 5000 &

# 2. Airflow (requires initialization)
airflow db init
airflow users create --username admin --firstname Admin --lastname User --role Admin --email admin@example.com --password admin
airflow webserver --port 8080 &
airflow scheduler &

# 3. Streamlit App
streamlit run streamlit_app.py --server.port 8501 &

# 4. Flask API
cd api
python app.py &
```

### Option 2: Docker Deployment

#### Build and Run with Docker Compose
```bash
# Build and start all services
docker-compose up --build

# Run in background
docker-compose up -d --build
```

#### Individual Docker Commands
```bash
# Build API image
docker build -t travel-ml-api .

# Run API container
docker run -p 5000:5000 travel-ml-api

# Check running containers
docker ps
```

### Option 3: Kubernetes Deployment (Production)

#### Prerequisites
- Kubernetes cluster (local: minikube, cloud: GKE/EKS/AKS)
- kubectl configured

#### Deploy to Kubernetes
```bash
# Deploy all components
./scripts/deploy.sh

# Check deployment status
kubectl get pods -n travel-ml
kubectl get services -n travel-ml

# Get service URL
kubectl get service flight-price-service -n travel-ml
```

## 🔧 Configuration

### Environment Variables
Create a `.env` file in the project root:
```bash
# Flask Configuration
FLASK_ENV=development
FLASK_DEBUG=True

# MLflow Configuration
MLFLOW_TRACKING_URI=http://localhost:5000

# Database Configuration
DATABASE_URL=sqlite:///travel_ml.db

# API Configuration
API_HOST=0.0.0.0
API_PORT=5000
```

### Service Ports
| Service | Default Port | Configuration |
|---------|-------------|---------------|
| Flask API | 5000 | `api/app.py` |
| Streamlit | 8501 | `streamlit_app.py` |
| MLflow | 5000 | `mlflow server` |
| Airflow | 8080 | `airflow webserver` |

## 🧪 Testing the Setup

### Step 1: Test API Endpoints
```bash
# Health check
curl http://localhost:5000/health

# Flight price prediction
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

### Step 2: Test Streamlit Dashboard
1. Open browser to `http://localhost:8501`
2. Navigate through different pages
3. Test price prediction form
4. Check visualizations

### Step 3: Test MLflow UI
1. Open browser to `http://localhost:5000`
2. Check experiments and runs
3. View model registry

### Step 4: Test Airflow UI
1. Open browser to `http://localhost:8080`
2. Login with admin/admin
3. Check DAG status and runs

## 🐛 Troubleshooting

### Common Issues

#### 1. Port Already in Use
```bash
# Find process using port
lsof -i :5000  # macOS/Linux
netstat -ano | findstr :5000  # Windows

# Kill process
kill -9 <PID>  # macOS/Linux
taskkill /PID <PID> /F  # Windows
```

#### 2. Model Files Not Found
```bash
# Ensure models are trained first
jupyter notebook price_prediction.ipynb
# Run all cells to generate model files
```

#### 3. Docker Build Fails
```bash
# Clean Docker cache
docker system prune -a

# Rebuild without cache
docker build --no-cache -t travel-ml-api .
```

#### 4. Kubernetes Deployment Issues
```bash
# Check pod logs
kubectl logs -f deployment/flight-price-api -n travel-ml

# Check pod status
kubectl describe pod <pod-name> -n travel-ml

# Restart deployment
kubectl rollout restart deployment/flight-price-api -n travel-ml
```

#### 5. Airflow Database Issues
```bash
# Reset Airflow database
airflow db reset

# Recreate admin user
airflow users create --username admin --firstname Admin --lastname User --role Admin --email admin@example.com --password admin
```

### Log Files
Check these locations for detailed error logs:
- **Flask API**: Console output or `logs/api.log`
- **Streamlit**: Console output
- **MLflow**: Console output
- **Airflow**: `~/airflow/logs/`
- **Docker**: `docker logs <container-name>`
- **Kubernetes**: `kubectl logs <pod-name> -n travel-ml`

## 📊 Performance Optimization

### For Large Datasets
```python
# Increase memory limits
import pandas as pd
pd.set_option('display.max_columns', None)
pd.set_option('display.max_rows', None)

# Use chunking for large files
chunk_size = 10000
for chunk in pd.read_csv('flights.csv', chunksize=chunk_size):
    # Process chunk
    pass
```

### For Production Deployment
```yaml
# Kubernetes resource limits
resources:
  requests:
    memory: "1Gi"
    cpu: "500m"
  limits:
    memory: "2Gi"
    cpu: "1000m"
```

## 🔒 Security Considerations

### API Security
```python
# Add authentication to Flask API
from flask_httpauth import HTTPBasicAuth
auth = HTTPBasicAuth()

@auth.verify_password
def verify_password(username, password):
    return username == 'admin' and password == 'secret'
```

### Data Privacy
```python
# Anonymize sensitive data
def anonymize_data(df):
    df['user_id'] = df['user_id'].apply(lambda x: hash(x) % 10000)
    return df
```

## 📈 Monitoring Setup

### Health Checks
```bash
# API health check
curl http://localhost:5000/health

# Service status check
./scripts/check_services.sh
```

### Logging Configuration
```python
# Configure logging
import logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/app.log'),
        logging.StreamHandler()
    ]
)
```

## 🚀 Next Steps

1. **Explore the Dashboard**: Use the Streamlit app to explore data insights
2. **Test API Endpoints**: Use Postman or curl to test all API endpoints
3. **Run Airflow DAGs**: Execute the data pipeline workflows
4. **Experiment with MLflow**: Track new model experiments
5. **Deploy to Cloud**: Use cloud providers for production deployment

## 📞 Support

If you encounter issues:
1. Check the troubleshooting section above
2. Review log files for error details
3. Create an issue on GitHub with:
   - Operating system and version
   - Python version
   - Error messages and logs
   - Steps to reproduce the issue

## 📚 Additional Resources

- [Flask Documentation](https://flask.palletsprojects.com/)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [MLflow Documentation](https://mlflow.org/docs/)
- [Airflow Documentation](https://airflow.apache.org/docs/)
- [Kubernetes Documentation](https://kubernetes.io/docs/)
- [Docker Documentation](https://docs.docker.com/)

---

**Happy coding! 🚀** If you find this guide helpful, please star the repository!
