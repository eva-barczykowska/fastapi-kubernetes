# FastAPI + Docker + Kubernetes

A beginner-friendly project demonstrating how to build a FastAPI application, package it into a Docker image, and deploy it to a local Kubernetes cluster using Minikube.

## Project Overview

The application is a simple FastAPI service with two HTTP endpoints.

| Method | Endpoint | Description |
| ------ | -------- | ----------- |
| GET | `/` | Returns a welcome message |
| GET | `/health` | Returns the application health status |

### Technologies Used

- Python 3.12
- FastAPI
- Uvicorn (ASGI application server)
- uv (Python package manager)
- Docker
- Kubernetes
- Minikube
- kubectl

## Project Structure

```text
fastapi-kubernetes/
│
├── Dockerfile
├── README.md
├── pyproject.toml
├── uv.lock
├── deployment.yaml
├── service.yaml
│
└── src/
    └── fastapi_kubernetes/
        ├── __init__.py
        └── main.py
```

## 1. Run the Application Locally

Start the Uvicorn ASGI server:

```bash
uv run uvicorn fastapi_kubernetes.main:app --reload
```

Application URLs:

- Application: http://127.0.0.1:8000/
- Health endpoint: http://127.0.0.1:8000/health
- Swagger UI: http://127.0.0.1:8000/docs

`--reload` automatically restarts the server when source code changes. It is intended for development.

Press `Ctrl + C` to stop the server.

## 2. Build the Docker Image

Build the image from the project root:

```bash
docker build -t fastapi-kubernetes:v1 .
```

List available images:

```bash
docker images
```

Our image:

```text
fastapi-kubernetes:v1
```

### Run a Docker Container

```bash
docker run -d -p 8000:8000 --name fastapi-container fastapi-kubernetes:v1
```

Access the application:

http://localhost:8000/

List running containers:

```bash
docker ps
```

Stop and remove the container:

```bash
docker stop fastapi-container
docker rm fastapi-container
```

Removing the container does not remove the Docker image.

### Docker Port Mapping

```text
-p HOST_PORT:CONTAINER_PORT
```

For example:

```bash
docker run -d -p 9000:8000 --name fastapi-container fastapi-kubernetes:v1
```

The application is accessible at `http://localhost:9000`, while Uvicorn continues listening on port `8000` inside the container.

## 3. Start Minikube

Check the cluster status:

```bash
minikube status
```

Start Minikube if it is stopped:

```bash
minikube start
```

List Kubernetes nodes:

```bash
kubectl get nodes
```

Minikube provides a local Kubernetes environment for development and learning.

## 4. Load the Docker Image into Minikube

Kubernetes needs access to the Docker image before it can create containers from it.

Load the local image:

```bash
minikube image load fastapi-kubernetes:v1
```

Verify that the image is available:

```bash
minikube image ls
```

Our Deployment uses:

```yaml
image: fastapi-kubernetes:v1
imagePullPolicy: IfNotPresent
```

`IfNotPresent` tells Kubernetes to use the locally available image if it is already present on the node.

## 5. Deploy the Application to Kubernetes

The application is deployed using a Kubernetes Deployment defined in `deployment.yaml`.

### Deployment Configuration

```yaml
apiVersion: apps/v1
kind: Deployment

metadata:
  name: fastapi-deployment

spec:
  replicas: 2

  selector:
    matchLabels:
      app: fastapi

  template:
    metadata:
      labels:
        app: fastapi

    spec:
      containers:
        - name: fastapi
          image: fastapi-kubernetes:v1
          imagePullPolicy: IfNotPresent
          ports:
            - containerPort: 8000
```

### Important Configuration

- `kind: Deployment` - creates a Deployment resource.
- `replicas: 2` - asks Kubernetes to maintain two Pods.
- `selector.matchLabels` - identifies the Pods managed by the Deployment.
- `template.metadata.labels` - assigns labels to newly created Pods.
- `image` - specifies the Docker image used by each container.
- `containerPort: 8000` - documents the port used by FastAPI inside the container.

Apply the Deployment:

```bash
kubectl apply -f deployment.yaml
```

Check the Deployment:

```bash
kubectl get deployments
```

Check the Pods:

```bash
kubectl get pods -o wide
```

Display Pod labels:

```bash
kubectl get pods --show-labels
```

The Deployment should maintain two Pods, each running one FastAPI container.

## 6. Create a Kubernetes Service

A Service provides a stable network endpoint for accessing application Pods.

Individual Pods can be replaced and receive new IP addresses. The Service provides a stable IP address and discovers matching Pods using labels.

Our Service is defined in `service.yaml`.

### Service Configuration

```yaml
apiVersion: v1
kind: Service

metadata:
  name: fastapi-service

spec:
  type: ClusterIP

  selector:
    app: fastapi

  ports:
    - port: 80
      targetPort: 8000
      protocol: TCP
```

### Important Configuration

- `kind: Service` - creates a Kubernetes Service.
- `type: ClusterIP` - creates an internal Service IP.
- `selector: app: fastapi` - selects Pods with the matching label.
- `port: 80` - port exposed by the Service.
- `targetPort: 8000` - port on the application Pods receiving traffic.
- `protocol: TCP` - uses TCP for communication.

Apply the Service:

```bash
kubectl apply -f service.yaml
```

Check the Services:

```bash
kubectl get services
```

Check the EndpointSlices associated with the Service:

```bash
kubectl get endpointslices -l kubernetes.io/service-name=fastapi-service
```

The EndpointSlices identify the Pods registered as destinations for Service traffic.

## 7. Access the Application Through the Kubernetes Service

Our Service uses `ClusterIP`, which is intended for internal cluster communication.

To access the application from your Mac, use `kubectl port-forward`:

```bash
kubectl port-forward service/fastapi-service 8080:80
```

This creates a temporary connection between your local machine and the Kubernetes Service.

The traffic path is:

```text
Mac: 8080
    |
    v
Kubernetes Service: 80
    |
    v
FastAPI Pod: 8000
```

Keep the port-forward command running.

Open another terminal and test the endpoints.

### Test the Home Endpoint

```bash
curl http://localhost:8080/
```

Expected response:

```json
{
  "message": "Hello from Kubernetes!"
}
```

### Test the Health Endpoint

```bash
curl http://localhost:8080/health
```

Expected response:

```json
{
  "status": "healthy"
}
```

Press `Ctrl + C` in the terminal running port-forward to stop the connection.

**Important:** Stopping port forwarding does not stop the Kubernetes Pods. It only closes the temporary connection from your Mac.

## 8. Application Architecture

```text
              FastAPI Application
                       |
                       v
                  Dockerfile
                       |
                       v
                  Docker Image
              fastapi-kubernetes:v1
                       |
                       v
                    Minikube
                       |
                       v
              Kubernetes Deployment
                  replicas: 2
                       |
              +--------+--------+
              |                 |
              v                 v
           Pod 1             Pod 2
          FastAPI           FastAPI
           :8000             :8000
              |                 |
              +--------+--------+
                       |
                       v
               Kubernetes Service
                 fastapi-service
                  ClusterIP
                  Port: 80
                       |
                       v
                Forwards traffic
                   to port 8000
```

## 9. Important Kubernetes Concepts

| Concept | Purpose |
| ------- | ------- |
| Cluster | A group of Kubernetes nodes managed together |
| Node | A machine that runs Kubernetes workloads |
| Pod | The smallest deployable unit in Kubernetes |
| Container | Runs the application inside a Pod |
| Image | Packaged application used to create containers |
| Deployment | Manages Pods and maintains the desired number of replicas |
| Replica | A copy of the Pod defined by the Deployment |
| Label | Identifies and groups Kubernetes resources |
| Selector | Finds resources with matching labels |
| Service | Provides a stable network endpoint for accessing Pods |
| ClusterIP | Internal IP address assigned to a Service |
| EndpointSlice | Tracks network endpoints associated with a Service |

## 10. Useful Commands Reference

| Command | Purpose |
| ------- | ------- |
| `docker images` | List Docker images |
| `docker ps` | List running containers |
| `docker ps -a` | List all containers |
| `docker inspect <container>` | Inspect container details |
| `minikube status` | Check Minikube status |
| `minikube node list` | List Minikube nodes |
| `minikube image ls` | List images available in Minikube |
| `kubectl get nodes` | List Kubernetes nodes |
| `kubectl get deployments` | List Deployments |
| `kubectl get pods -o wide` | List Pods with additional details |
| `kubectl get services` | List Services |
| `kubectl get endpointslices` | List EndpointSlices |
| `kubectl describe pod <pod-name>` | Inspect a Pod in detail |
| `kubectl apply -f <file.yaml>` | Create or update resources |
| `kubectl port-forward service/<name> 8080:80` | Forward a local port to a Service |

## 11. Stop the Environment

When finished working, stop port forwarding with `Ctrl + C`.

Stop Minikube:

```bash
minikube stop
```

This stops the local Kubernetes cluster without deleting the Deployment or Service configurations.

Next time, start the cluster:

```bash
minikube start
```

Check the cluster and Pods:

```bash
minikube status
kubectl get pods
```

Kubernetes will work to restore the desired state defined by the Deployment.

---

## Learning Outcomes

By completing this project, I practised:

- Creating a FastAPI application with HTTP endpoints.
- Running FastAPI using Uvicorn, an ASGI server.
- Managing Python dependencies with uv.
- Writing a Dockerfile.
- Building and running Docker images and containers.
- Understanding Docker port mapping.
- Working with Minikube and Kubernetes nodes.
- Loading a local Docker image into Minikube.
- Creating Kubernetes Deployments and Pods.
- Managing replicas and labels.
- Creating Kubernetes Services using ClusterIP.
- Understanding Pod IP addresses versus Service IP addresses.
- Connecting to an application using `kubectl port-forward`.
- Testing the deployed application using curl.

**Project goal achieved:** A FastAPI application packaged as a Docker image, deployed as two Pods in a local Kubernetes cluster, and accessible through a Kubernetes Service.