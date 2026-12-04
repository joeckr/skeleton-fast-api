# Security & Hardened Image Architecture

Modern hardened Kubernetes and lab environments prioritize workload security and least privilege by enforcing strict runtime constraints. This repository is architected to produce rootless, hardened container images that run out of the box under restricted security standards without requiring root privileges.

---

## Application Authentication & Request Hardening

- **Pluggable Authentication (`AUTH_MODE`)**:
  - `none`: Permissive / anonymous development mode.
  - `basic`: HTTP Basic authentication (`BASIC_AUTH_USERNAME` / `BASIC_AUTH_PASSWORD`).
  - `oidc`: OpenID Connect JWT validation with automatic JWKS key discovery and caching (`OIDC_ISSUER_URL`, `OIDC_CLIENT_ID`, `OIDC_ALGORITHMS`, `OIDC_SSL`).
- **Strict Probe Exclusion**: Only Kubernetes health probes (`/health/live` and `/health/ready`) bypass authentication.
- **Request Payload Limits**: Enforced via `MAX_REQUEST_SIZE`, `MAX_JSON_SIZE`, and `MAX_UPLOAD_SIZE`.

---

## Hardened Container Standards (Kubernetes PSS `restricted`)

Under the Kubernetes **Pod Security Admission (PSA)** `restricted` profile and modern hardened container runtimes:

- **Must Run As Non-Root**: `USER 1031` in the `ghcr.io/joeckr/python` runtime base image + `securityContext.runAsNonRoot: true` in Helm.
- **Arbitrary Dynamic UIDs**: `/app` is configured with group 0 permissions (`chgrp -R 0` and `chmod -R g+rwX`) so any arbitrary non-root UID can execute and access assets.
- **Read-Only Root Filesystem**: Enforces `readOnlyRootFilesystem: true` with an `emptyDir` mounted at `/tmp`.
- **Drop All Capabilities**: Explicitly drops `ALL` Linux capabilities (`capabilities.drop: ["ALL"]`).
- **Disallow Privilege Escalation**: Enforces `allowPrivilegeEscalation: false`.
- **RuntimeDefault Seccomp**: Enforces `seccompProfile: { type: RuntimeDefault }`.
- **Credential Protection**: Hardened with `automountServiceAccountToken: false`.
- **Unprivileged Ports**: Listens on port `8000` (> 1024).

### Rootless Build Environment Compliance

This repository's `Dockerfile` is engineered for complete rootless build support:
- **No Host Root Required**: Multi-stage build (`uv` builder → `ghcr.io/joeckr/python`) runs under unprivileged user namespaces without `sudo` or a root Docker socket.
- **User Namespace Friendly Permissions**: Layer assembly relies on `uv sync --frozen --no-dev` creating `/app/.venv` cleanly.
- **Unprivileged Local Build**: Run `mise run build` or `mise run compose` without root escalation.

### Compliance Matrix

| Security Dimension | Restricted Standard Requirement | Implementation in This Repo |
|---|---|---|
| **Build Execution** | Unprivileged / rootless builder compatible | Builds unprivileged via rootless Podman/Buildah (`mise run build`) |
| **User ID** | Non-root UID (`runAsNonRoot: true`) / dynamic UID | `USER 1031` in base image + `runAsNonRoot: true` in Helm |
| **Root Filesystem** | Read-only root filesystem | `readOnlyRootFilesystem: true` + `emptyDir` mounted at `/tmp` |
| **Group Permissions** | GID 0 (`root` group) with `g+rwX` | `chgrp -R 0` & `chmod -R g+rwX` on `/app` in base image |
| **Capabilities** | Must drop `ALL` capabilities | `capabilities.drop: ["ALL"]` in Helm chart (`deploy/helm/`) |
| **Privilege Escalation** | Prohibited (`allowPrivilegeEscalation: false`) | Configured in Helm `securityContext` |
| **Seccomp Profile** | `RuntimeDefault` or `Localhost` | `seccompProfile: { type: RuntimeDefault }` |
| **Service Account Token** | Disabled unless required | `automountServiceAccountToken: false` in pod spec |
| **Port Binding** | Unprivileged (> 1024) | Listens on port `8000` |
| **Health Probes** | HTTP Probes | `/health/live` and `/health/ready` |

---

## Proxmox LXC Security Defaults

The OpenTofu configuration in [`deploy/tofu/proxmox-lxc/`](../deploy/tofu/proxmox-lxc/) follows least-privilege defaults:

- **Unprivileged Containers**: `unprivileged = true` by default so container UIDs map to unprivileged host UIDs.
- **No Committed Credentials**: Authentication reads `PROXMOX_VE_API_TOKEN` from `~/.proxmox/.env` or the environment rather than storing tokens in `*.tfvars` files (which are gitignored).

---

## Local Environment & Podman Setup

To ensure local testing matches hardened Kubernetes environments, use this repository alongside the Podman configuration in [joeckr/dotfiles](https://github.com/joeckr/dotfiles) ([`containers.conf`](https://github.com/joeckr/dotfiles/blob/main/containers/containers.conf)):

| Security Rule | Podman Configuration | Description |
|---|---|---|
| **Random UID (`MustRunAsRange`)** | `userns = "auto"` | Allocates dynamic subordinate UID/GID ranges without mapping host root. |
| **Drop Capabilities** | `default_capabilities = ["NET_BIND_SERVICE"]` | Drops standard root capabilities by default. |
| **Disallow Privileged** | `privileged = false` | Disallows privileged container execution by default. |
| **Seccomp Profile** | `seccomp_profile = "/usr/share/containers/seccomp.json"` | Enforces `RuntimeDefault` seccomp profile. |
| **Namespace Isolation** | `cgroupns`, `ipcns`, `pidns`, `utsns = "private"` | Enforces private container namespaces. |
