# Testing & Validation Process

This repository combines fast unit/integration testing (`pytest` + `ruff` via `uv`) with a 3-tier container/Kubernetes validation process and OpenTofu validation.

```text
┌─────────────────────────┐     ┌─────────────────────────┐     ┌─────────────────────────┐
│ Tier 1: Local Container │ ──> │ Tier 2: Podman Play     │ ──> │ Tier 3: K8s Cluster     │
│ Fast iteration & health │     │ Validate K8s manifests  │     │ Live Helm verification  │
│ (compose.yml)           │     │ (podman play kube)      │     │ (helm install)          │
└─────────────────────────┘     └─────────────────────────┘     └─────────────────────────┘
```

---

## Local Python Development & Unit Tests

```sh
# Install Python dependencies
cd src && uv sync

# Run FastAPI dev server locally
cd src && uv run fastapi dev main.py --port 8000

# Run pytest suite
mise run test
# or: cd src && uv run pytest -v
```

---

## Tier 1: Local Container Validation (`compose.yml`)

```sh
# Build and start container in detached mode
mise run compose

# View logs
mise run logs

# Verify liveness & readiness probes
curl -f http://localhost:8000/health/live
curl -f http://localhost:8000/health/ready

# Stop compose stack
mise run down
```

---

## Tier 2: Local Kubernetes Manifest Testing (`mise run play`)

```sh
# Render deploy/helm/ to rendered.yaml and play locally with Podman
mise run play

# Inspect running pods & verify health
podman pod ps
podman ps --filter "pod=fast-api"
curl -f http://localhost:8000/health/live
podman logs -f fast-api-pod-fast-api

# Teardown
mise run play-d
```

---

## Tier 3: Cluster Deployment & Testing on Kubernetes (`mise run helm-i`)

```sh
# Confirm context and PSS restricted namespace labels
kubectl config current-context
kubectl get ns default --show-labels

# Lint, render, and install
mise run helm-l
mise run helm-t
mise run helm-i

# Verify pod security admission compliance and health
kubectl get pods -l app=fast-api
kubectl describe pod -l app=fast-api
kubectl logs -l app=fast-api -f

# Port-forward and test probes
kubectl port-forward svc/fast-api 8000:8000
curl -f http://localhost:8000/health/live
curl -f http://localhost:8000/health/ready

# Clean up
mise run helm-u
```

---

## OpenTofu & Security Validation

```sh
# Run all hk checks (ruff, hadolint, helm-lint, tofu-fmt, tflint, tofu-docs, ansible-lint, trivy-config, actionlint, zizmor, betterleaks)
mise run hk

# OpenTofu module validation
mise run tofu-fmt
mise run tofu-init
mise run tofu-validate
mise run tofu-plan

# Trivy scans
mise run trivy-config
mise run trivy-fs
mise run trivy-i
```
