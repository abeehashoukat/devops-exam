# DevOps Lab Exam - Release Checklist (3-tier app)

frontend (Nginx + HTML/JS) -> backend (Flask + Gunicorn) -> database (PostgreSQL)

## Structure
    frontend/   index.html style.css app.js nginx.conf Dockerfile
    backend/    app.py requirements.txt Dockerfile
    database/   init.sql Dockerfile
    tests/      test_app.py (Selenium)
    docker-compose.yml   build + run the 3 containers
    userdata.sh          EC2 Launch Template user data (pulls images from Docker Hub)
    .env                 DB credentials + Docker Hub username

## Run
    docker compose up -d --build
    docker compose ps
    # open http://localhost  (or http://<EC2-IP>)

## Prove persistence
    docker compose down      # removes containers, keeps the volume
    docker compose up -d     # tasks are still there

## Push images (needed for Auto Scaling instances)
    docker login
    docker compose build
    docker compose push      # make the 3 Docker Hub repos public

## Test
    pip install -r tests/requirements.txt
    python tests/test_app.py http://<ALB-DNS>

## CI/CD (GitHub Actions)
Add repo secrets DOCKERHUB_USERNAME and DOCKERHUB_TOKEN, then push to `main`.
Make the Docker Hub repos public. Stages: build, test, push, deploy (kind staging cluster) + Selenium.

## Kubernetes on Docker (replace YOUR_NAME with your Docker Hub user; push images first)
    kind create cluster --name exam --config k8s/kind-config.yaml
    sed "s/DOCKERHUB_USER/YOUR_NAME/" k8s/app.yaml | kubectl apply -f -
    kubectl get pods
    kubectl get svc
    # open http://localhost:30080 or http://<your-LAN-IP>:30080
    curl http://localhost:30080/api/stats     # frontend -> backend -> database

Windows PowerShell instead of sed:
    (Get-Content k8s/app.yaml) -replace 'DOCKERHUB_USER','YOUR_NAME' | kubectl apply -f -

## Selenium
    python tests/test_app.py http://localhost:30080
