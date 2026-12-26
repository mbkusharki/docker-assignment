# Love Calculator - Docker Assignment

## Application description

This project is a small Flask web application that calculates a fun compatibility
percentage for two names. Every submitted calculation is stored in Redis so the
application demonstrates persistent data storage in Docker.

## Project structure

```text
.
├── app.py
├── requirements.txt
├── Dockerfile
├── compose.yaml
├── README.md
└── screenshots/
```

## Build and run with Docker Compose

```bash
docker compose up --build -d
```

Open [http://localhost:5000](http://localhost:5000) in a browser. Check the
application health and container status with:

```bash
curl http://localhost:5000/health
docker compose ps
```

Stop the application with:

```bash
docker compose down
```

## Docker volume

The `redis` service stores its append-only database files in the named Docker
volume `love_data`, mounted at `/data`. The volume keeps saved calculations when
the containers are stopped or recreated. It can be inspected with:

```bash
docker volume ls
docker volume inspect assignment1_love_data
```

## Container networking

Both services join the user-defined `love_network` bridge network. The Flask
container connects to Redis using the service name `redis`, not `localhost`.
Docker's internal DNS resolves that service name automatically.

## Services in Docker Compose

- `web`: builds the Flask application image, exposes port `5000`, and depends on
  Redis being healthy.
- `redis`: runs Redis 7 Alpine, persists data in `love_data`, and provides the
  database used by the Flask application.

## Docker Hub

Public repository: [mbkusharki/love-calculator](https://hub.docker.com/r/mbkusharki/love-calculator)

## Screenshots

The required screenshots are included in the `screenshots/` directory:

- `docker-images.png`
- `dockerhub-repository.png`
- `docker-volumes.png`
- `docker-network.png`
- `docker-compose.png`
