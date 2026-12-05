# Deployment Methods

This skeleton keeps [`deploy/helm/`](../deploy/helm/) as the **single source of truth** for the application workload, while organizing target-specific tooling under [`deploy/`](../deploy/) alongside a root [`compose.yml`](../compose.yml) for fast local iteration.

## Overview

| Method | Path | Target Environment |
|---|---|---|
| **Podman / Docker Compose** | [`compose.yml`](../compose.yml) | Local workstation / container runtime |
| **Helm Chart** | [`deploy/helm/`](../deploy/helm/) | Kubernetes clusters (and OCI chart source for Quadlet `.kube`) |
| **OpenTofu + Ansible (Proxmox LXC)** | [`deploy/tofu/proxmox-lxc/`](../deploy/tofu/proxmox-lxc/) | Self-contained, OCI-publishable Proxmox LXC module with bundled Ansible (`ansible/`) |

---

## 1. Local Container (`compose.yml`)

Use [`compose.yml`](../compose.yml) for rapid local prototyping without a cluster or hypervisor:

```sh
# Copy example env file if needed
cp .env.example .env

# Build and start container in detached mode
mise run compose

# Follow logs
mise run logs

# Verify health endpoints
curl -f http://localhost:8000/health/live
curl -f http://localhost:8000/health/ready

# Stop and remove container
mise run down
```

---

## 2. Kubernetes via Helm (`deploy/helm/`)

The Helm chart under [`deploy/helm/`](../deploy/helm/) provides hardened defaults for Kubernetes clusters enforcing the `restricted` Pod Security Standard:

- Uses the multi-stage hardened image (`ghcr.io/joeckr/skeleton-fast-api`) with `readOnlyRootFilesystem: true` and `/tmp` `emptyDir`.
- Pre-configured HTTP `livenessProbe` (`/health/live`) and `readinessProbe` (`/health/ready`) on port `8000`.
- Standardized secret injection via `secret.create` or `secret.existingSecret` (`envFrom`).
- Non-root execution (`runAsNonRoot: true`), `RuntimeDefault` seccomp profile, `ALL` capabilities dropped, and control-plane tolerations.

```sh
# Lint and render templates
mise run helm-l
mise run helm-t

# Install to current kubectl context
mise run helm-i

# Uninstall release
mise run helm-u
```

For full cluster validation steps, see [Testing & Validation](testing.md).

---

## 3. Proxmox VE LXC via OpenTofu + Ansible + Quadlet `.kube`

Rather than maintaining a duplicate container definition, [`deploy/tofu/proxmox-lxc/ansible/playbook.yml`](../deploy/tofu/proxmox-lxc/ansible/playbook.yml) is bundled inside the OpenTofu module so the module can be published as a self-contained OCI artifact to GHCR. It renders `helm_chart_ref` (either `oci://ghcr.io/joeckr/charts/fast-api` or `../../helm` locally) on the control node and deploys it as a native **Podman Quadlet `.kube` unit** (`/etc/containers/systemd/fast-api.kube` + `0600` `/etc/containers/systemd/fast-api.yaml`) on the LXC host.

[`deploy/tofu/proxmox-lxc/`](../deploy/tofu/proxmox-lxc/) provisions the unprivileged Proxmox LXC and invokes the Ansible playbook automatically via the `ansible/ansible` provider:

```sh
# 1. Copy example variables and customize
cp deploy/tofu/proxmox-lxc/terraform.tfvars.example deploy/tofu/proxmox-lxc/terraform.tfvars

# 2. Add PROXMOX_VE_API_TOKEN to ~/.proxmox/.env (auto-loaded by tofu-test) or export it
export PROXMOX_VE_API_TOKEN="user@pam!token-id=token-secret"

# 3. Initialize, validate, plan, and apply (or run `mise run tofu-test`)
mise run tofu-init
mise run tofu-validate
mise run tofu-plan
mise run tofu-apply

# 4. Tear down when done (or run `mise run tofu-test-d`)
mise run tofu-destroy
```

You can also run the bundled Ansible playbook standalone against any existing Linux host or LXC:

```sh
cp deploy/tofu/proxmox-lxc/ansible/inventory.example.yml deploy/tofu/proxmox-lxc/ansible/inventory.yml
mise run ansible-check
mise run ansible-deploy
```

See [`docs/gitops.md`](gitops.md) for running both Helm and OpenTofu/Ansible under Flux CD with External Secrets Operator.
