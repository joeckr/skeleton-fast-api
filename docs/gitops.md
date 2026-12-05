# GitOps with Flux CD, `tofu-controller`, and External Secrets

This skeleton is designed so **Flux CD** acts as the single GitOps operator for both deployment targets:

- **Kubernetes (`deploy/helm/`)** — Reconciled via Flux `HelmRelease`.
- **Proxmox VE LXC (`deploy/tofu/proxmox-lxc/` with bundled `ansible/` rendering `helm_chart_ref` to a Quadlet `.kube` unit)** — Published as an OCI module artifact to GHCR (`oci://ghcr.io/<org>/tofu/proxmox/fast-api`) and reconciled via Flux [`tofu-controller`](https://github.com/flux-iac/tofu-controller) using an Ansible + Helm `tf-runner` image.
- **Secrets (Both Targets)** — Synced from your secret store into Kubernetes `Secret` objects by **External Secrets Operator (ESO)** and injected into Helm and OpenTofu/Ansible without committing credentials to Git.

```text
Git Repo (main) — Single Source of Truth: deploy/helm/
  ├── deploy/helm/       ──> Flux HelmRelease ──> K8s Pod (mounts ESO Secret via existingSecret)
  └── deploy/tofu/       ──> Flux tofu-controller (Ansible + Helm runner)
        ├── bpg/proxmox  ──> Provisions/updates Proxmox LXC
        └── ansible      ──> Renders deploy/helm/ (0600 YAML w/ secrets) + .kube Quadlet + restarts systemd
                               ▲
External Secret Store ──> ESO ─┴─> K8s Secrets (Proxmox token, SSH key, app_secrets)
```

---

## 1. Syncing Secrets with External Secrets Operator (ESO)

Create `ExternalSecret` resources in your Flux cluster repo to materialize Kubernetes `Secret` objects:

1. **Proxmox API token** (`proxmox-credentials`) — contains key `proxmox_api_token` (or `PROXMOX_VE_API_TOKEN`).
2. **SSH private key** (`fast-api-ssh-key`) — contains key `id_ed25519` (mounted into the `tofu-controller` runner pod).
3. **Application secrets** (`fast-api-secrets`) — contains FastAPI environment secrets (e.g., `BASIC_AUTH_PASSWORD`, `OIDC_CLIENT_ID`, `OIDC_ISSUER_URL`):
   - Used directly by Helm on Kubernetes via `secret.existingSecret: fast-api-secrets`.
   - Passed to OpenTofu as a JSON-encoded map in key `app_secrets` so Ansible renders them into the Helm `Secret` (`secret.create=true`) inside `/etc/containers/systemd/fast-api.yaml` (`0600`, `no_log: true`).

Example `ExternalSecret` for `app_secrets` (JSON map for `tofu-controller` `varsFrom`):

```yaml
apiVersion: external-secrets.io/v1beta1
kind: ExternalSecret
metadata:
  name: fast-api-tofu-secrets
  namespace: flux-system
spec:
  refreshInterval: 1h
  secretStoreRef:
    name: cluster-secret-store
    kind: ClusterSecretStore
  target:
    name: fast-api-tofu-secrets
    template:
      data:
        app_secrets: |
          {{ dict "BASIC_AUTH_PASSWORD" .basic_auth_password "OIDC_CLIENT_ID" .oidc_client_id | toJson }}
  data:
    - secretKey: basic_auth_password
      remoteRef:
        key: fast-api/config
        property: basic_auth_password
    - secretKey: oidc_client_id
      remoteRef:
        key: fast-api/config
        property: oidc_client_id
```

---

## 2. Reconciling Proxmox LXC + Quadlet via Flux `tofu-controller`

```yaml
apiVersion: infra.contrib.fluxcd.io/v1alpha2
kind: Terraform
metadata:
  name: fast-api-lxc
  namespace: flux-system
spec:
  interval: 15m
  approvePlan: auto
  path: ./deploy/tofu/proxmox-lxc
  sourceRef:
    kind: GitRepository
    name: skeleton-fast-api
    namespace: flux-system

  runnerPodTemplate:
    spec:
      image: ghcr.io/<your-org>/tf-runner-ansible:<tag>
      volumes:
        - name: ssh-key
          secret:
            secretName: fast-api-ssh-key
            defaultMode: 0400
      volumeMounts:
        - name: ssh-key
          mountPath: /etc/ssh-key
          readOnly: true

  vars:
    - name: proxmox_endpoint
      value: "https://pve.example.com:8006/"
    - name: node_name
      value: "pve"
    - name: hostname
      value: "fast-api"
    - name: template_file_id
      value: "local:vztmpl/debian-13-standard_13.1-2_amd64.tar.zst"
    - name: ipv4_address
      value: "192.168.1.50/24"
    - name: ipv4_gateway
      value: "192.168.1.1"
    - name: ssh_public_keys
      value:
        - "ssh-ed25519 AAAA... flux-tofu-runner"
    - name: enable_ansible
      value: true
    - name: helm_chart_ref
      value: "oci://ghcr.io/joeckr/charts/fast-api"
    - name: helm_chart_version
      value: "0.5.2"
    - name: publish_port
      value: "8000:8000"
    - name: ansible_ssh_private_key_file
      value: "/etc/ssh-key/id_ed25519"

  varsFrom:
    - kind: Secret
      name: proxmox-credentials
    - kind: Secret
      name: fast-api-tofu-secrets
```

---

## 3. Reconciling Kubernetes via Flux `HelmRelease`

```yaml
apiVersion: helm.toolkit.fluxcd.io/v2
kind: HelmRelease
metadata:
  name: fast-api
  namespace: default
spec:
  interval: 15m
  chartRef:
    kind: OCIRepository
    name: fast-api
    namespace: flux-system
  values:
    secret:
      create: false
      existingSecret: fast-api-secrets
```
