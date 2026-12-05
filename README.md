# skeleton-fast-api

A modular, production-ready FastAPI skeleton designed for containerized deployments across local runtimes, Kubernetes, and Proxmox VE LXC. Features pluggable authentication, centralized structured logging, background cron jobs, standardized error envelopes, controller architecture, and an automated test suite.

---

## Features

- **Controller & Router Separation**: Clean architecture separating route definitions (`src/endpoints/`) from business logic (`src/controllers/`).
- **Pluggable Authentication (`AUTH_MODE`)**:
  - `none`: Permissive / anonymous development mode.
  - `basic`: HTTP Basic authentication for containers and test harnesses.
  - `oidc`: OpenID Connect JWT validation with automatic JWKS key discovery and caching.
- **Strict Probe Exclusion**: Only Kubernetes health probes (`/health/live` and `/health/ready`) bypass authentication.
- **Centralized Structured Logging & Lifespan Cron Jobs**: Request-scoped correlation IDs (`X-Request-ID`), latency tracking, uniform error envelopes, and periodic async background tasks.
- **Multi-Target Deployments (`deploy/`)**:
  - **Helm Chart (`deploy/helm/`)**: Single source of truth for the workload — PSS `restricted` defaults (`readOnlyRootFilesystem: true` + `/tmp` `emptyDir`), configurable HTTP probes, and `secret.existingSecret` support.
  - **OpenTofu — Proxmox LXC (`deploy/tofu/proxmox-lxc/`)**: Self-contained, OCI-publishable module provisioning unprivileged Proxmox VE LXCs via `bpg/proxmox` with bundled Ansible (`deploy/tofu/proxmox-lxc/ansible/`) rendering `helm_chart_ref` into a Podman Quadlet `.kube` unit.
- **Automated Testing & CI (`joeckr/ci-templates` `v1.25.0`)**:
  - `pytest.yml`, `lint.yml` (`actionlint`, `ansible-lint`, `commitlint`, `hadolint`, `opentofu-docs`, `opentofu-lint`, `ruff`, `shellcheck`), `security.yml` (`betterleaks`, `sbom`, `trivy-fs`, `trivy-config`, `uv-audit`, `uv-lock`, `zizmor`), `trivy-image.yml`, `release.yml`, and `test_release.yml`.

---

## Documentation

Extended guides live under [`docs/`](docs/README.md):

- [Deployment Methods](docs/deployment.md) — Local Compose, Helm on Kubernetes, and OpenTofu + Ansible (Helm → Quadlet `.kube`) on Proxmox LXC.
- [GitOps (Flux CD & External Secrets)](docs/gitops.md) — Reconciling Helm and Proxmox LXC (`tofu-controller` + Ansible runner) with Flux CD and ESO.
- [Security & Hardened Architecture](docs/security.md) — Auth modes, Kubernetes PSS `restricted` compliance matrix, rootless builds, Proxmox LXC defaults, and hardened Podman setup.
- [Testing & Validation](docs/testing.md) — `pytest` / `ruff` workflow, 3-tier Compose/Play/K8s validation, and OpenTofu/Trivy checks.

---

## Project Structure

```text
.
├── .github/
│   ├── dependabot.yml               # Automated updates for Docker, uv (/src), Terraform, and Actions
│   └── workflows/
│       ├── cleanup-ghcr.yml
│       ├── dependabot-auto-merge.yml
│       ├── lint.yml                 # actionlint, ansible-lint, commitlint, hadolint, tofu, ruff, shellcheck
│       ├── pytest.yml               # Pytest + coverage
│       ├── release.yml              # Semantic release + dry-run OCI, Helm, and OpenTofu publishing
│       ├── security.yml             # betterleaks, sbom, trivy-fs, trivy-config, uv-audit/lock, zizmor
│       ├── test_release.yml         # PR dry-run for release, image build, Helm, and OpenTofu packaging
│       └── trivy-image.yml          # Weekly CVE scan of published image
├── deploy/
│   ├── helm/                        # Helm chart (single source of truth)
│   │   ├── Chart.yaml
│   │   ├── values.yaml
│   │   ├── .helmignore
│   │   └── templates/               # Deployment, Service, Secret, _helpers.tpl
│   └── tofu/
│       └── proxmox-lxc/             # Self-contained Proxmox LXC OpenTofu module + bundled Ansible
│           └── ansible/             # Renders Helm chart to a Podman Quadlet .kube unit
├── docs/
│   ├── README.md                    # Documentation index
│   ├── deployment.md                # Multi-target deployment guides
│   ├── gitops.md                    # Flux CD, tofu-controller, and External Secrets guide
│   ├── security.md                  # Auth, hardened container, Podman, and LXC security
│   └── testing.md                   # Pytest, 3-tier validation, and OpenTofu checks
├── src/                             # FastAPI application source & pytest suite
│   ├── pyproject.toml
│   ├── uv.lock
│   ├── main.py
│   ├── api/
│   ├── auth/
│   ├── controllers/
│   ├── cron/
│   ├── endpoints/
│   ├── logger/
│   ├── startup/
│   └── tests/
├── Dockerfile                       # Multi-stage hardened container build using uv + oci-python
├── compose.yml                      # Local containerized testing
├── hk.pkl                           # Git hooks and linting checks
├── mise.toml                        # Tool versions and developer task runner
└── README.md
```

---

## Configuration Reference

Configuration is managed via Pydantic `BaseSettings` reading from environment variables or `.env` files.

| Variable | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `APP_NAME` | `string` | `"skeleton-fast-api"` | Application identifier |
| `APP_ENV` | `string` | `"dev"` | Deployment stage (`dev`, `staging`, `prod`, `test`) |
| `DEBUG` | `boolean` | `false` | Enable verbose debugging and stack traces |
| `HOST` | `string` | `"0.0.0.0"` | Bind network interface address |
| `PORT` | `integer` | `8000` | Application bind port |
| `ALLOWED_ORIGINS` | `json list` | `'["*"]'` | CORS allowed origins |
| `AUTH_MODE` | `string` | `"none"` | Active auth mode: `none`, `basic`, or `oidc` |
| `BASIC_AUTH_USERNAME` | `string` | `"admin"` | Username when `AUTH_MODE=basic` |
| `BASIC_AUTH_PASSWORD` | `string` | `"admin"` | Password when `AUTH_MODE=basic` |
| `OIDC_ISSUER_URL` | `string` | `""` | OIDC issuer URL for JWKS discovery |
| `OIDC_CLIENT_ID` | `string` | `""` | Expected token audience / client ID |
| `OIDC_ALGORITHMS` | `json list` | `'["RS256"]'` | Permitted JWT signature algorithms |
| `OIDC_SSL` | `boolean` | `true` | Verify SSL certificates during JWKS fetch |
| `LOG_LEVEL` | `string` | `"INFO"` | Minimum logging level (`DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`) |
| `LOG_MODE` | `string` | `"none"` | Log sink (`none` for console stdout) |
| `CRON_ENABLED` | `boolean` | `true` | Enable background scheduled tasks |
| `CRON_HEARTBEAT_INTERVAL` | `integer` | `60` | Interval in seconds between heartbeat runs |
| `MAX_REQUEST_SIZE` | `integer` | `10485760` | Global fallback maximum request payload size in bytes (10MB) |
| `MAX_JSON_SIZE` | `integer` | `1048576` | Maximum JSON request payload size in bytes (1MB) |
| `MAX_UPLOAD_SIZE` | `integer` | `20971520` | Maximum multipart form and document upload size in bytes (20MB) |
| `CONFIG_PATH` | `string` | `""` | Optional explicit path to JSON configuration file (`config.json`) |

---

## Quick Start & Tasks

### Setup

```bash
mise install
mise run install
```

### Available Tasks

Run tasks with `mise run <task>`:

| Task | Description | Command |
|---|---|---|
| `install` | Install tools, set up git hooks, and apply GitHub repo settings | `hk install --mise` (depends on `repo-settings`) |
| `repo-settings` | Enable delete-branch-on-merge, security alerts, and branch ruleset via `gh` | `gh repo edit ...` |
| `hk` (or `check`) | Run all linters and hook checks | `hk check --all` |
| `test` | Run pytest test suite | `cd src && uv run pytest -v` |
| `build` | Build container image locally with Podman Buildx | `podman buildx build --platform linux/amd64 -t ghcr.io/joeckr/skeleton-fast-api:test . --load` |
| `compose` | Start local container stack with Podman Compose | `podman compose up -d --build` |
| `down` | Stop local Podman Compose stack | `podman compose down` |
| `logs` | View Podman Compose logs | `podman compose logs -f` |
| `play` | Test Helm chart manifests locally with Podman Play Kube | `podman play kube rendered.yaml --publish-all` |
| `play-d` | Stop and remove Podman Play Kube pods | `podman play kube rendered.yaml --down` |
| `helm-d` | Build Helm chart dependencies | `helm dependency build deploy/helm/` |
| `helm-l` | Lint Helm chart | `helm lint deploy/helm/` |
| `helm-t` | Render Helm chart templates to `rendered.yaml` | `helm template test deploy/helm/ > rendered.yaml` |
| `helm-i` | Install Helm chart to current Kubernetes cluster | `helm install test deploy/helm/` |
| `helm-u` | Uninstall Helm chart release from cluster | `helm uninstall test` |
| `tofu-init` | Initialize OpenTofu for Proxmox LXC | `tofu -chdir=deploy/tofu/proxmox-lxc init` |
| `tofu-fmt` | Format OpenTofu files | `tofu -chdir=deploy/tofu/proxmox-lxc fmt -recursive` |
| `tofu-validate` | Validate OpenTofu configuration for Proxmox LXC | `tofu -chdir=deploy/tofu/proxmox-lxc validate` |
| `tofu-plan` | Plan OpenTofu changes for Proxmox LXC | `tofu -chdir=deploy/tofu/proxmox-lxc plan` |
| `tofu-apply` | Apply OpenTofu configuration for Proxmox LXC | `tofu -chdir=deploy/tofu/proxmox-lxc apply` |
| `tofu-destroy` | Destroy OpenTofu resources for Proxmox LXC | `tofu -chdir=deploy/tofu/proxmox-lxc destroy` |
| `tofu-test` | One-command Proxmox LXC test deploy (`~/.proxmox/.env`, `~/.ssh/proxmox_lab`, local chart) | `tofu init && tofu apply` |
| `tofu-test-d` | Destroy the Proxmox LXC created by `tofu-test` | `tofu destroy` |
| `tofu-docs` | Regenerate OpenTofu module README with `terraform-docs` | `terraform-docs markdown table ... deploy/tofu/proxmox-lxc` |
| `ansible-check` | Dry-run bundled Ansible playbook for Quadlet deployment | `ansible-playbook --check --diff -i deploy/tofu/proxmox-lxc/ansible/inventory.yml ...` |
| `ansible-deploy` | Deploy Quadlet units to target hosts with bundled Ansible | `ansible-playbook -i deploy/tofu/proxmox-lxc/ansible/inventory.yml ...` |
| `trivy-config` | Scan `deploy/` for IaC misconfigurations | `trivy config --severity CRITICAL,HIGH --exit-code 1 deploy` |
| `trivy-fs` | Scan repository filesystem for security vulnerabilities | `trivy fs .` |
| `trivy-i` | Scan built container image with Trivy | `trivy image ghcr.io/joeckr/skeleton-fast-api:test` |

---

## Conventional Commits & Releases

Commits must follow the [Conventional Commits](https://www.conventionalcommits.org/) specification:
- `feat: add new feature` -> Triggers a **minor** release.
- `fix: resolve issue` -> Triggers a **patch** release.
- `feat!: breaking change` -> Triggers a **major** release.
- `chore:`, `docs:`, `ci:`, `test:`, `refactor:` -> Maintenance changes (no release bump).

> [!IMPORTANT]
> **Dry-Run Enabled by Default in Skeleton**: In [`.github/workflows/release.yml`](.github/workflows/release.yml), the `build` (OCI image), `helm`, and `tofu` jobs default to `dry-run: true` so placeholder skeleton artifacts are not published to GHCR. Once you have created a real project from this template and are ready to build and release, remove `dry-run: true` from the jobs you want published to GHCR.

---

## Support

If you find this project useful, consider supporting my work on [Ko-fi](https://ko-fi.com/joeckr):

[![ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/joeckr)

## License

Please refer to the `LICENSE` file for details.
