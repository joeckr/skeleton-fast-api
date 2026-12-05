# Documentation

Detailed documentation for `skeleton-fast-api` lives in this directory, keeping the root [`README.md`](../README.md) focused on a high-level overview, configuration reference, and quick start.

## Contents

- [Deployment Methods](deployment.md) — Local Compose, Kubernetes (Helm), Proxmox VE LXC (OpenTofu + Ansible rendering Helm to Quadlet `.kube`), and extending `deploy/` with additional targets.
- [GitOps (Flux CD & External Secrets)](gitops.md) — Reconciling Helm and Proxmox LXC (`tofu-controller` + Ansible runner) with Flux CD and ESO secret injection.
- [Security & Hardened Architecture](security.md) — Pluggable authentication (`none`, `basic`, `oidc`), Kubernetes PSS `restricted` compliance matrix, rootless builds, Proxmox LXC defaults, and hardened Podman setup.
- [Testing & Validation](testing.md) — `pytest` / `ruff` local dev workflow, 3-tier validation across Compose, Podman Play Kube, live Kubernetes clusters, and OpenTofu validation.
