# CI/CD Pipeline with Docker and GitHub Actions

[![cicd-docker-pipeline](https://github.com/Gduarte123/Projetos/actions/workflows/cicd-docker-pipeline.yml/badge.svg)](https://github.com/Gduarte123/Projetos/actions/workflows/cicd-docker-pipeline.yml)

> 🇧🇷 Guia em português: [docs/GUIA-ENTREVISTA.pt-BR.md](docs/GUIA-ENTREVISTA.pt-BR.md)

A small Python API packaged as a **secure Docker image** and delivered by a **GitHub Actions pipeline** that tests, scans and publishes it automatically.

The application is intentionally simple: the focus of this project is the **pipeline**, not the app.

## Pipeline

```
 push / pull request
        │
        ▼
 ┌──────────────┐    ┌────────────────────────┐    ┌──────────────────────┐
 │ 1. test      │ ─▶ │ 2. build-scan          │ ─▶ │ 3. publish (main)    │
 │ Ruff lint    │    │ docker build           │    │ push image to GHCR   │
 │ pytest       │    │ smoke test /health     │    │ tags: <sha>, latest  │
 │ Hadolint     │    │ Trivy (HIGH/CRITICAL)  │    │                      │
 └──────────────┘    └────────────────────────┘    └──────────────────────┘
```

- A failing test, a lint error or a **HIGH/CRITICAL vulnerability stops the pipeline** before anything is published.
- Pull requests run steps 1 and 2 only; publishing happens only on `main`.
- Each image is tagged with the commit SHA, so every version can be traced back to its code and rolled back.

Workflow file: [cicd-docker-pipeline.yml](../.github/workflows/cicd-docker-pipeline.yml)

## Docker image best practices

| Practice | Why |
|---|---|
| Multi-stage build | The final image has no build tools: smaller, fewer vulnerabilities |
| `python:3.12-slim` base | Minimal OS packages |
| Non-root user (`uid 10001`) | A compromised app cannot act as root inside the container |
| `HEALTHCHECK` | Docker knows when the app is unhealthy |
| `.dockerignore` | Tests and git history never go into the image |
| Gunicorn | Production server instead of Flask's development server |

## Run locally

```bash
git clone https://github.com/Gduarte123/Projetos.git
cd Projetos/cicd-docker-pipeline

docker compose up --build -d
curl http://localhost:8000/health     # {"status":"ok"}
curl http://localhost:8000/api/info
docker compose down
```

Or pull the published image:

```bash
docker run -p 8000:8000 ghcr.io/gduarte123/status-api:latest
```

Run the tests without Docker:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
pytest -q && ruff check .
```

## Endpoints

| Route | Returns |
|---|---|
| `GET /health` | `{"status": "ok"}`, used by health checks and Kubernetes probes |
| `GET /api/info` | version (commit SHA), hostname, Python version, uptime |

The `hostname` field shows which replica answered, which makes load balancing visible when this image runs on Kubernetes (see [aws-terraform-k8s](../aws-terraform-k8s)).

## What I learned

- Splitting a pipeline into CI (test) and CD (deliver) stages with job dependencies
- Building small, non-root, multi-stage Docker images
- Shift-left security: scanning images with Trivy before they reach a registry
- Tagging images by commit for traceability and rollback

## Next steps

- [ ] Sign images with Cosign
- [ ] Generate an SBOM for each release
- [ ] Automatic deploy to a Kubernetes cluster
