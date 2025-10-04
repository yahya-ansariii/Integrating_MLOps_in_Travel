# Deployment Guide - Travel Analytics & MLOps Project

This guide covers production deployment strategies for the Travel Analytics project.

## 🚀 Deployment Options

### 1. Local Development
- **Best for**: Development and testing
- **Requirements**: Python, Docker Desktop
- **Setup time**: 5-10 minutes

### 2. Docker Deployment
- **Best for**: Staging and small production
- **Requirements**: Docker, Docker Compose
- **Setup time**: 10-15 minutes

### 3. Kubernetes Deployment
- **Best for**: Production and scaling
- **Requirements**: Kubernetes cluster
- **Setup time**: 30-60 minutes

### 4. Cloud Deployment
- **Best for**: Enterprise production
- **Requirements**: Cloud provider account
- **Setup time**: 1-2 hours

## 🐳 Docker Deployment

### Prerequisites
```bash
# Install Docker Desktop
# Download from: https://www.docker.com/products/docker-desktop

# Verify installation
docker --version
docker-compose --version
```

### Step 1: Build Images
```bash
# Build API image
docker build -t travel-ml-api:latest .

# Build all services
docker-compose build
```

### Step 2: Run Services
```bash
# Start all services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f
```

### Step 3: Verify Deployment
```bash
# Test API
curl http://localhost:5000/health

# Test Streamlit
open http://localhost:8501

# Test MLflow
open http://localhost:5000
```

### Step 4: Stop Services
```bash
# Stop all services
docker-compose down

# Remove volumes
docker-compose down -v
```

## ☸️ Kubernetes Deployment

### Prerequisites
```bash
# Install kubectl
# Download from: https://kubernetes.io/docs/tasks/tools/

# Install minikube (for local testing)
# Download from: https://minikube.sigs.k8s.io/docs/start/

# Start minikube
minikube start

# Enable ingress
minikube addons enable ingress
```

### Step 1: Create Namespace
```bash
kubectl apply -f k8s/namespace.yaml
```

### Step 2: Deploy Configurations
```bash
# Deploy ConfigMap
kubectl apply -f k8s/configmap.yaml

# Deploy PVC
kubectl apply -f k8s/pvc.yaml
```

### Step 3: Deploy Application
```bash
# Deploy API
kubectl apply -f k8s/deployment.yaml

# Deploy Service
kubectl apply -f k8s/service.yaml

# Deploy HPA
kubectl apply -f k8s/hpa.yaml
```

### Step 4: Verify Deployment
```bash
# Check pods
kubectl get pods -n travel-ml

# Check services
kubectl get services -n travel-ml

# Check logs
kubectl logs -f deployment/flight-price-api -n travel-ml
```

### Step 5: Access Services
```bash
# Get service URL
minikube service flight-price-service -n travel-ml

# Port forward for local access
kubectl port-forward service/flight-price-service 5000:80 -n travel-ml
```

## ☁️ Cloud Deployment

### AWS EKS Deployment

#### Prerequisites
```bash
# Install AWS CLI
aws --version

# Install eksctl
# Download from: https://eksctl.io/

# Configure AWS credentials
aws configure
```

#### Step 1: Create EKS Cluster
```bash
# Create cluster
eksctl create cluster --name travel-ml-cluster --region us-west-2 --nodegroup-name workers --node-type t3.medium --nodes 3

# Update kubeconfig
aws eks update-kubeconfig --region us-west-2 --name travel-ml-cluster
```

#### Step 2: Deploy Application
```bash
# Deploy to EKS
kubectl apply -f k8s/

# Check status
kubectl get all -n travel-ml
```

#### Step 3: Configure Load Balancer
```bash
# Get LoadBalancer URL
kubectl get service flight-price-service -n travel-ml

# Test API
curl http://<load-balancer-url>/health
```

### Google GKE Deployment

#### Prerequisites
```bash
# Install gcloud CLI
# Download from: https://cloud.google.com/sdk/docs/install

# Install kubectl
gcloud components install kubectl

# Authenticate
gcloud auth login
```

#### Step 1: Create GKE Cluster
```bash
# Create cluster
gcloud container clusters create travel-ml-cluster --zone us-central1-a --num-nodes 3

# Get credentials
gcloud container clusters get-credentials travel-ml-cluster --zone us-central1-a
```

#### Step 2: Deploy Application
```bash
# Deploy to GKE
kubectl apply -f k8s/

# Check status
kubectl get all -n travel-ml
```

### Azure AKS Deployment

#### Prerequisites
```bash
# Install Azure CLI
# Download from: https://docs.microsoft.com/en-us/cli/azure/install-azure-cli

# Install kubectl
az aks install-cli

# Login
az login
```

#### Step 1: Create AKS Cluster
```bash
# Create resource group
az group create --name travel-ml-rg --location eastus

# Create AKS cluster
az aks create --resource-group travel-ml-rg --name travel-ml-cluster --node-count 3 --enable-addons monitoring --generate-ssh-keys

# Get credentials
az aks get-credentials --resource-group travel-ml-rg --name travel-ml-cluster
```

#### Step 2: Deploy Application
```bash
# Deploy to AKS
kubectl apply -f k8s/

# Check status
kubectl get all -n travel-ml
```

## 🔧 Production Configuration

### Environment Variables
```bash
# Production environment
export FLASK_ENV=production
export FLASK_DEBUG=False
export MODEL_PATH=/app/models
export LOG_LEVEL=INFO
export MLFLOW_TRACKING_URI=http://mlflow-server:5000
export DATABASE_URL=postgresql://user:pass@db:5432/travel_ml
```

### Resource Limits
```yaml
# Kubernetes resource limits
resources:
  requests:
    memory: "512Mi"
    cpu: "250m"
  limits:
    memory: "1Gi"
    cpu: "500m"
```

### Health Checks
```yaml
# Kubernetes health checks
livenessProbe:
  httpGet:
    path: /health
    port: 5000
  initialDelaySeconds: 30
  periodSeconds: 10

readinessProbe:
  httpGet:
    path: /health
    port: 5000
  initialDelaySeconds: 5
  periodSeconds: 5
```

### Scaling Configuration
```yaml
# Horizontal Pod Autoscaler
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: flight-price-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: flight-price-api
  minReplicas: 2
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
```

## 🔒 Security Configuration

### SSL/TLS Setup
```yaml
# Ingress with SSL
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: travel-ml-ingress
  annotations:
    kubernetes.io/ingress.class: nginx
    cert-manager.io/cluster-issuer: letsencrypt-prod
spec:
  tls:
  - hosts:
    - api.travel-ml.com
    secretName: travel-ml-tls
  rules:
  - host: api.travel-ml.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: flight-price-service
            port:
              number: 80
```

### Secrets Management
```bash
# Create secrets
kubectl create secret generic api-secrets \
  --from-literal=api-key=your-api-key \
  --from-literal=db-password=your-db-password \
  -n travel-ml

# Use secrets in deployment
env:
- name: API_KEY
  valueFrom:
    secretKeyRef:
      name: api-secrets
      key: api-key
```

### Network Policies
```yaml
# Network policy for security
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: travel-ml-network-policy
spec:
  podSelector:
    matchLabels:
      app: flight-price-api
  policyTypes:
  - Ingress
  - Egress
  ingress:
  - from:
    - namespaceSelector:
        matchLabels:
          name: ingress-nginx
    ports:
    - protocol: TCP
      port: 5000
```

## 📊 Monitoring and Logging

### Prometheus Monitoring
```yaml
# Prometheus service monitor
apiVersion: monitoring.coreos.com/v1
kind: ServiceMonitor
metadata:
  name: travel-ml-monitor
spec:
  selector:
    matchLabels:
      app: flight-price-api
  endpoints:
  - port: metrics
    interval: 30s
```

### Grafana Dashboard
```yaml
# Grafana dashboard configmap
apiVersion: v1
kind: ConfigMap
metadata:
  name: grafana-dashboard
data:
  dashboard.json: |
    {
      "dashboard": {
        "title": "Travel ML Dashboard",
        "panels": [...]
      }
    }
```

### Log Aggregation
```yaml
# Fluentd configuration
apiVersion: v1
kind: ConfigMap
metadata:
  name: fluentd-config
data:
  fluent.conf: |
    <source>
      @type tail
      path /var/log/containers/*travel-ml*.log
      pos_file /var/log/fluentd-containers.log.pos
      tag kubernetes.*
      format json
    </source>
    <match kubernetes.**>
      @type elasticsearch
      host elasticsearch.logging.svc.cluster.local
      port 9200
      index_name travel-ml
    </match>
```

## 🔄 CI/CD Pipeline

### GitHub Actions
```yaml
# .github/workflows/deploy.yml
name: Deploy to Production
on:
  push:
    branches: [main]
jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v2
    - name: Build Docker image
      run: docker build -t travel-ml-api:${{ github.sha }} .
    - name: Deploy to Kubernetes
      run: |
        kubectl set image deployment/flight-price-api \
          flight-price-api=travel-ml-api:${{ github.sha }} \
          -n travel-ml
```

### Jenkins Pipeline
```groovy
// Jenkinsfile
pipeline {
    agent any
    stages {
        stage('Build') {
            steps {
                sh 'docker build -t travel-ml-api .'
            }
        }
        stage('Test') {
            steps {
                sh 'docker run --rm travel-ml-api pytest'
            }
        }
        stage('Deploy') {
            steps {
                sh 'kubectl apply -f k8s/'
            }
        }
    }
}
```

## 🚨 Troubleshooting

### Common Issues

#### 1. Pod Not Starting
```bash
# Check pod status
kubectl describe pod <pod-name> -n travel-ml

# Check logs
kubectl logs <pod-name> -n travel-ml

# Check events
kubectl get events -n travel-ml
```

#### 2. Service Not Accessible
```bash
# Check service
kubectl get service -n travel-ml

# Check endpoints
kubectl get endpoints -n travel-ml

# Test connectivity
kubectl run test-pod --image=busybox -it --rm -- wget -qO- http://flight-price-service:80/health
```

#### 3. Resource Issues
```bash
# Check resource usage
kubectl top pods -n travel-ml

# Check node resources
kubectl top nodes

# Check resource quotas
kubectl describe quota -n travel-ml
```

### Performance Optimization

#### 1. Horizontal Scaling
```bash
# Scale deployment
kubectl scale deployment flight-price-api --replicas=5 -n travel-ml

# Check HPA status
kubectl get hpa -n travel-ml
```

#### 2. Vertical Scaling
```yaml
# Increase resource limits
resources:
  requests:
    memory: "1Gi"
    cpu: "500m"
  limits:
    memory: "2Gi"
    cpu: "1000m"
```

#### 3. Database Optimization
```yaml
# Add database connection pooling
env:
- name: DB_POOL_SIZE
  value: "20"
- name: DB_MAX_OVERFLOW
  value: "30"
```

## 📈 Production Checklist

### Pre-Deployment
- [ ] All tests passing
- [ ] Security scan completed
- [ ] Performance testing done
- [ ] Backup strategy in place
- [ ] Monitoring configured
- [ ] Documentation updated

### Post-Deployment
- [ ] Health checks passing
- [ ] Monitoring alerts configured
- [ ] Log aggregation working
- [ ] Performance metrics normal
- [ ] User acceptance testing
- [ ] Rollback plan ready

### Ongoing Maintenance
- [ ] Regular security updates
- [ ] Performance monitoring
- [ ] Log analysis
- [ ] Capacity planning
- [ ] Disaster recovery testing
- [ ] Documentation updates

## 📞 Support

For deployment issues:
1. Check the troubleshooting section
2. Review logs and metrics
3. Create an issue on GitHub
4. Contact the development team

---

**🚀 Happy Deploying!** This guide should help you deploy the Travel Analytics project successfully in any environment.
