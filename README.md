# Flask Docker CI/CD

[![CI/CD](https://github.com/MComSA-OE/flask-docker-cicd/actions/workflows/ci-cd.yml/badge.svg)](https://github.com/MComSA-OE/flask-docker-cicd/actions/workflows/ci-cd.yml)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-multi--stage-2496ED?logo=docker&logoColor=white)
![GHCR](https://img.shields.io/badge/Registry-GHCR-181717?logo=github)
![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)

A small Flask status API, packaged as a **production-style Docker image** and shipped by a **fully automated CI/CD pipeline** in GitHub Actions.

The app is intentionally simple. The focus is the delivery process: every push is linted, tested, built into an image, started as a real container and checked for health. Only then is the image published to GitHub Container Registry.

## 🔄 Pipeline

```mermaid
flowchart LR
    push([git push]) --> lint[Lint<br/>ruff]
    lint --> test[Unit tests<br/>pytest]
    test --> build[Docker build<br/>multi-stage]
    build --> smoke[Smoke test<br/>run container + /health]
    smoke -->|main branch or v* tag| publish[(Publish to<br/>ghcr.io)]
    smoke -.->|pull request| stop([Stop: nothing published])
```

| Stage | What happens | Fails the pipeline when |
|---|---|---|
| **Lint** | `ruff check .` | The code has lint errors |
| **Test** | `pytest -v` runs the unit tests | Any test fails |
| **Build** | Multi-stage `docker build` with the commit SHA as the app version | The image does not build |
| **Smoke test** | Starts the container and polls `/health` for up to 30 seconds | The container does not become healthy |
| **Publish** | Pushes to GHCR with `latest`, `sha-xxxxxxx` and semver tags for `v*` releases | Login or push fails |

Pull requests run every check but never publish, so `main` always has a working image.

## 🐳 Docker image best practices

- **Multi-stage build:** dependencies are installed in a builder stage. The runtime image has no build tools or pip cache
- **Non-root user:** the app runs as `appuser` (UID 10001)
- **Built-in health check:** Docker marks the container unhealthy if `/health` stops answering
- **Production server:** Gunicorn with 2 workers instead of the Flask dev server
- **Small build context:** `.dockerignore` keeps tests, Git history and dev files out of the image
- **Traceable versions:** each image reports the commit it was built from at `/info`

## 🔌 API

| Endpoint | Response |
|---|---|
| `GET /` | Welcome message, version and available endpoints |
| `GET /health` | `{"status": "ok"}`, used by Docker and CI |
| `GET /info` | Version, hostname (container ID), Python version, uptime and environment |

## 🚀 Run it

**Pull the published image:**

~~~bash
docker run -d -p 8000:8000 --name flask-app ghcr.io/mcomsa-oe/flask-docker-cicd:latest
curl http://localhost:8000/info
~~~

**Build and run locally with Docker Compose:**

~~~bash
git clone https://github.com/MComSA-OE/flask-docker-cicd.git
cd flask-docker-cicd
docker compose up --build
~~~

**Run the tests without Docker:**

~~~bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
ruff check . && pytest -v
~~~

## 📁 Project structure

~~~text
flask-docker-cicd/
├── .github/workflows/ci-cd.yml   # lint → test → build → smoke test → publish
├── app.py                        # Flask application (app factory)
├── tests/test_app.py             # unit tests
├── Dockerfile                    # multi-stage, non-root, health check
├── .dockerignore
├── docker-compose.yml            # local development
├── requirements.txt              # runtime dependencies
├── requirements-dev.txt          # test and lint tools
└── pytest.ini
~~~

## 🗺️ Roadmap

- [ ] Image vulnerability scanning with Trivy before publishing
- [ ] Multi-architecture images (amd64 + arm64)
- [ ] Deploy step to the EC2 server from [terraform-aws-web-server](https://github.com/MComSA-OE/terraform-aws-web-server)
- [ ] Kubernetes manifests and a Helm chart

## 👤 Author

**Shai Madar** · IT & DevOps Engineer
[LinkedIn](https://www.linkedin.com/in/shai-madar) · [Email](mailto:shai@mcomsa.email)
