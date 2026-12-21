#!/bin/bash
# Paste into Launch Template -> Advanced details -> User data.
# Replace YOUR_DOCKERHUB_USERNAME before pasting.
# Pulls the 3 pre-built images from Docker Hub (push them first, see README).
curl -fsSL https://get.docker.com | sh
systemctl enable --now docker
mkdir -p /opt/app && cd /opt/app

cat > .env <<'ENVEOF'
POSTGRES_DB=examdb
POSTGRES_USER=examuser
POSTGRES_PASSWORD=exampass
DOCKERHUB_USER=YOUR_DOCKERHUB_USERNAME
ENVEOF

cat > docker-compose.yml <<'YMLEOF'
services:
  frontend:
    image: ${DOCKERHUB_USER}/exam-frontend:1.1
    ports: ["80:80"]
    depends_on:
      backend: { condition: service_healthy }
    restart: always
  backend:
    image: ${DOCKERHUB_USER}/exam-backend:1.1
    environment:
      DB_HOST: database
      DB_NAME: ${POSTGRES_DB}
      DB_USER: ${POSTGRES_USER}
      DB_PASS: ${POSTGRES_PASSWORD}
    depends_on:
      database: { condition: service_healthy }
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:5000/api/health')"]
      interval: 5s
      retries: 12
    restart: always
  database:
    image: ${DOCKERHUB_USER}/exam-database:1.1
    environment:
      POSTGRES_DB: ${POSTGRES_DB}
      POSTGRES_USER: ${POSTGRES_USER}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
    volumes: ["pgdata:/var/lib/postgresql/data"]
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${POSTGRES_USER} -d ${POSTGRES_DB}"]
      interval: 5s
      retries: 12
    restart: always
volumes:
  pgdata:
YMLEOF

docker compose up -d
