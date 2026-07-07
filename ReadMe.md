# Energy Platform

This repository contains a simple three-tier application for estimating electricity bill amounts by Indian state. The application is composed of:

- Frontend: a lightweight web UI served by Nginx
- Backend: a FastAPI service that calculates bills and stores results
- Database: MongoDB for persistence

The project includes deployment assets for both Docker Compose and Kubernetes (including Minikube-friendly manifests).

## Architecture

- Frontend calls the backend API to load available states and submit calculations
- Backend uses MongoDB to persist calculation records
- Kubernetes manifests expose the services under the `dev` namespace

## Project structure

- `backend/` – FastAPI application and client logic
- `frontend/` – static frontend files and Nginx configuration
- `k8s/` – Kubernetes manifests for namespace, secrets, MongoDB, backend, frontend, and ingress
- `docker-compose.yaml` – local multi-container deployment definition

## Run with Docker Compose

Prerequisites:
- Docker Engine
- Docker Compose v2

Start the stack:

```bash
docker compose up --build -d
```

Access the application:

- Frontend: http://localhost:8080
- Backend health check: http://localhost:8000/health
- API docs: http://localhost:8000/docs

Stop and remove the stack:

```bash
docker compose down -v
```

## Run on Kubernetes (Minikube)

Prerequisites:
- Minikube
- kubectl
- Docker or a container registry for the images

### 1. Start Minikube

```bash
minikube start
```

### 2. Apply the Kubernetes manifests

```bash
kubectl apply -f k8s/env.yaml
kubectl apply -f k8s/db/secrets.yaml
kubectl apply -f k8s/db/mongodb.yaml
kubectl apply -f k8s/db/service.yaml
kubectl apply -f k8s/backend/api.yaml
kubectl apply -f k8s/backend/service.yaml
kubectl apply -f k8s/frontend/frontend.yaml
kubectl apply -f k8s/frontend/service.yaml
kubectl apply -f k8s/frontend/ingress.yaml
```

### 3. Enable ingress support

```bash
minikube addons enable ingress
```

If you are using the ingress host defined in the manifests, add it to your hosts file:

```bash
echo "$(minikube ip) energy-platform.local" | sudo tee -a /etc/hosts
```

Then open:

- http://energy-platform.local/
- http://energy-platform.local/api/health

### 4. Check deployment status

```bash
kubectl get pods,svc,ingress -n dev
```

## Backend API

The backend exposes the following routes:

- `GET /health` – health status and MongoDB connection status
- `GET /states` – list available states and pricing
- `GET /states/{state_name}` – fetch a specific state rate
- `POST /calculate` – calculate an electricity bill and store the result

## Notes

- The Kubernetes manifests use the `dev` namespace.
- MongoDB credentials are stored in the secret manifest under `k8s/db/secrets.yaml`.
- If you build your own images locally, update the image names in the YAML files before deploying.
