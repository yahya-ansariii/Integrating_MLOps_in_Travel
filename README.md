# Travel Analytics & MLOps Project

A comprehensive MLOps solution for travel analytics featuring flight price prediction, gender classification, and travel recommendations.

## 🎯 Project Overview

This project demonstrates end-to-end MLOps practices with three core ML models:
- **Flight Price Prediction** (Regression)
- **Gender Classification** (Classification) 
- **Travel Recommendations** (Recommendation System)

## 🚀 Quick Start

```bash
# 1. Clone and setup
git clone https://github.com/yahya-ansariii/Integrating_MLOps_in_Travel.git
cd Integrating_MLOps_in_Travel
chmod +x scripts/*.sh
./scripts/setup.sh

# 2. Train models
jupyter notebook price_prediction.ipynb
jupyter notebook gender_classification.ipynb
jupyter notebook travel_recommendation.ipynb

# 3. Start services
./scripts/start_services.sh
```

## 📊 Services

| Service | URL | Description |
|---------|-----|-------------|
| **Streamlit Dashboard** | http://localhost:8501 | Interactive analytics dashboard |
| **Flask API** | http://localhost:5000 | Flight price prediction API |
| **MLflow UI** | http://localhost:5000 | Model tracking and experiments |
| **Airflow UI** | http://localhost:8080 | Data pipeline workflows |

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Data Sources  │───▶│  ML Pipeline    │───▶│   Deployment    │
│                 │    │                 │    │                 │
│ • flights.csv   │    │ • Airflow DAGs  │    │ • Kubernetes    │
│ • hotels.csv    │    │ • MLflow        │    │ • Docker        │
│ • users.csv     │    │ • Jenkins CI/CD │    │ • Flask API     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 📁 Project Structure

```
├── 📊 Data & Models
│   ├── flights.csv, hotels.csv, users.csv
│   ├── price_prediction.ipynb
│   ├── gender_classification.ipynb
│   └── travel_recommendation.ipynb
├── 🚀 Deployment
│   ├── api/ (Flask API)
│   ├── k8s/ (Kubernetes)
│   ├── scripts/ (Deployment scripts)
│   └── Dockerfile
├── 🔄 MLOps
│   ├── airflow/ (Data pipelines)
│   ├── jenkins/ (CI/CD)
│   └── mlflow/ (Model tracking)
└── 📱 Frontend
    └── streamlit_app.py
```

## 🛠️ Tech Stack

- **ML**: Scikit-learn, XGBoost, LightGBM, Surprise
- **API**: Flask, Streamlit
- **MLOps**: MLFlow, Airflow, Jenkins
- **Infrastructure**: Docker, Kubernetes
- **Data**: Pandas, NumPy, Plotly

## 📖 Documentation

For detailed setup, usage, and deployment instructions, see:
- **[SETUP_GUIDE.md](SETUP_GUIDE.md)** - Complete setup and installation guide
- **[API_DOCUMENTATION.md](API_DOCUMENTATION.md)** - API endpoints and usage
- **[DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)** - Production deployment guide

## 🎯 Key Features

- ✅ **3 ML Models** with comprehensive evaluation
- ✅ **REST API** for real-time predictions
- ✅ **Interactive Dashboard** with visualizations
- ✅ **Containerized** with Docker
- ✅ **Kubernetes** orchestration
- ✅ **CI/CD Pipeline** with Jenkins
- ✅ **Model Tracking** with MLFlow
- ✅ **Automated Workflows** with Airflow

## 🚀 Quick Commands

```bash
# Start all services
./scripts/start_services.sh

# Deploy to Kubernetes
./scripts/deploy.sh

# Stop all services
./scripts/stop_services.sh

# Test API
curl -X POST http://localhost:5000/predict_flight_price \
  -H "Content-Type: application/json" \
  -d '{"flightType":"Economy","agency":"Airline A","from":"NYC","to":"LAX","time":5.5,"distance":2500,"date":"12/25/2024"}'
```

## 📄 License

MIT License - see [LICENSE](LICENSE) for details.

## 🤝 Contributing

1. Fork the repository
2. Create feature branch: `git checkout -b feature/amazing-feature`
3. Commit changes: `git commit -m 'Add amazing feature'`
4. Push to branch: `git push origin feature/amazing-feature`
5. Open a Pull Request

---

**📚 Need help?** Check the detailed documentation in `SETUP_GUIDE.md` or create an issue.