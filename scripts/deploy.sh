#!/bin/bash

# Travel ML Project Deployment Script
echo "Deploying Travel ML Project..."

# Set variables
PROJECT_NAME="travel-ml"
DOCKER_IMAGE="travel-ml-api"
DOCKER_TAG="latest"
KUBECONFIG_PATH="~/.kube/config"

# Build Docker image
echo "Building Docker image..."
docker build -t $DOCKER_IMAGE:$DOCKER_TAG .

# Push to registry (if using a registry)
# docker push $DOCKER_IMAGE:$DOCKER_TAG

# Deploy to Kubernetes
echo "Deploying to Kubernetes..."
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/pvc.yaml
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl apply -f k8s/hpa.yaml

# Wait for deployment to be ready
echo "Waiting for deployment to be ready..."
kubectl wait --for=condition=available --timeout=300s deployment/flight-price-api -n travel-ml

# Get service URL
SERVICE_URL=$(kubectl get service flight-price-service -n travel-ml -o jsonpath='{.status.loadBalancer.ingress[0].ip}')
echo "Service available at: http://$SERVICE_URL"

# Run health check
echo "Running health check..."
curl -f http://$SERVICE_URL/health || echo "Health check failed"

echo "Deployment completed!"
