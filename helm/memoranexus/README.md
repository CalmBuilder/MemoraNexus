# MemoraNexus Helm Chart

Helm chart for deploying MemoraNexus - a temporal-semantic-entity memory system for AI agents.

## Prerequisites

- Kubernetes 1.19+
- Helm 3.0+
- PostgreSQL database (external or bundled)

## Quick Start

```bash
# Update dependencies first
helm dependency update ./helm/memoranexus

# Install (PostgreSQL included by default)
export OPENAI_API_KEY="sk-your-openai-key"
helm upgrade memoranexus --install ./helm/memoranexus -n memoranexus --create-namespace \
  --set api.secrets.MEMORANEXUS_API_LLM_API_KEY="$OPENAI_API_KEY"
```

To use an external database instead:

```bash
helm install memoranexus ./helm/memoranexus -n memoranexus --create-namespace \
  --set api.secrets.MEMORANEXUS_API_LLM_API_KEY="sk-your-openai-key" \
  --set postgresql.enabled=false \
  --set postgresql.external.host=my-postgres.example.com \
  --set postgresql.external.password=mypassword
```

## Installation

### Add the repository (if published)

```bash
helm repo add memoranexus https://your-helm-repo.com
helm repo update
```

### Install with custom values file

Create a `values-override.yaml`:

```yaml
api:
  secrets:
    MEMORANEXUS_API_LLM_API_KEY: "sk-your-openai-key"

postgresql:
  external:
    host: "my-postgres.example.com"
    password: "mypassword"
```

Then install:

```bash
helm install memoranexus ./helm/memoranexus -n memoranexus --create-namespace -f values-override.yaml
```

## Configuration

### Key Values

| Parameter | Description | Default |
|-----------|-------------|---------|
| `version` | Default image tag for all components | Chart `appVersion` |
| `api.enabled` | Enable the API component | `true` |
| `api.image.repository` | API image repository | `<configured-api-image>` |
| `api.image.tag` | API image tag (defaults to `version`) | - |
| `api.service.port` | API service port | `8888` |
| `api.command` | Override the api container command | `[]` (image default) |
| `api.startupProbe` | Startup probe for the api container; liveness and readiness wait until it passes | `{}` (none) |
| `api.strategy` | Deployment strategy for the api, e.g. `{type: Recreate}` | `{}` (Kubernetes `RollingUpdate`) |
| `api.automountServiceAccountToken` | Set `false` to stop mounting the service account token in the api pod | unset (Kubernetes mounts it) |
| `api.terminationGracePeriodSeconds` | Seconds the api pod gets after SIGTERM to drain and hand back in-flight tasks | `60` |
| `worker.terminationGracePeriodSeconds` | Seconds a worker pod gets after SIGTERM to drain and hand back in-flight tasks | `60` |
| `controlPlane.enabled` | Enable the control plane | `true` |
| `controlPlane.image.repository` | Control plane image repository | `<configured-console-image>` |
| `controlPlane.image.tag` | Control plane image tag (defaults to `version`) | - |
| `controlPlane.service.port` | Control plane service port | `3000` |
| `postgresql.enabled` | Deploy PostgreSQL as subchart | `true` |
| `postgresql.external.host` | External PostgreSQL host | `postgresql` |
| `postgresql.external.port` | External PostgreSQL port | `5432` |
| `postgresql.external.database` | Database name | `memoranexus` |
| `postgresql.external.username` | Database username | `memoranexus` |
| `postgresql.external.existingSecret` | Secret to read the database password from (api and worker) | chart Secret, or `existingSecret` |
| `postgresql.external.existingSecretPasswordKey` | Key of the password in that Secret | `postgres-password` |
| `api.extraEnv` | Extra env entries for the api container (Kubernetes `EnvVar` list, supports `valueFrom`) | `[]` |
| `worker.extraEnv` | Extra env entries for the worker container (not inherited from `api.extraEnv`) | `[]` |
| `ingress.enabled` | Enable ingress | `false` |
| `gatewayApi.enabled` | Create a Gateway API `HTTPRoute` (needs `gatewayApi.parentRefs`) | `false` |
| `revisionHistoryLimit` | Old revisions kept per Deployment/StatefulSet; each component (`api`, `controlPlane`, `worker`, `tei.embedding`, `tei.reranker`, `postgresql`) can override it with its own `revisionHistoryLimit` | unset (Kubernetes default `10`) |
| `topologySpreadConstraints` | Pod topology spread constraints for every workload; each component (`api`, `worker`, `controlPlane`, `tei.reranker`, `tei.embedding`) can override it with its own `topologySpreadConstraints`. A constraint without a `labelSelector` gets the component's selector labels, so each component spreads its own pods | unset |
| `autoscaling.enabled` | Enable HPA | `false` |
| `metrics.serviceMonitor.enabled` | Create ServiceMonitors for api/worker (needs Prometheus operator) | `false` |
| `metrics.serviceMonitor.labels` | Labels for Prometheus operator selection, e.g. `release: kube-prometheus-stack` | `{}` |

### Environment Variables

All environment variables in `api.env` and `controlPlane.env` are automatically added to the respective pods. Sensitive values should go in `api.secrets` or `controlPlane.secrets`.

```yaml
api:
  env:
    MEMORANEXUS_API_LLM_PROVIDER: "openai"
    MEMORANEXUS_API_LLM_MODEL: "gpt-4"
  secrets:
    MEMORANEXUS_API_LLM_API_KEY: "your-api-key"
    MEMORANEXUS_API_LLM_BASE_URL: "https://api.openai.com/v1"

controlPlane:
  env:
    NODE_ENV: "production"
  secrets: {}
```

### External Database

To connect to an external PostgreSQL database:

```yaml
postgresql:
  enabled: false
  external:
    host: "my-postgres.example.com"
    port: 5432
    database: "memoranexus"
    username: "memoranexus"
    password: "your-password"
```

### Credentials from separate Secrets

The database password and other credentials (like the tenant API key) can come
from different Secrets, each with its own name and key. Leave `existingSecret`
unset so nothing else is loaded from a Secret:

```yaml
postgresql:
  enabled: false
  external:
    host: "my-postgres.example.com"
    existingSecret: memoranexus-db            # Secret with the DB password
    existingSecretPasswordKey: password     # its key (default: postgres-password)

api:
  extraEnv:
    - name: MEMORANEXUS_API_TENANT_API_KEY
      valueFrom:
        secretKeyRef:
          name: memoranexus-tenant-api-key
          key: api-key
```

`extraEnv` entries are added as-is after the other env vars. The worker does
not inherit `api.extraEnv`; set `worker.extraEnv` when it needs the same values.

### Sidecars and Init Containers

`api`, `worker`, and `controlPlane` each take `extraContainers` and `extraInitContainers`. Both default to `[]` and render nothing when empty. Use them for containers that have to share the pod, such as a database auth proxy reached over localhost:

```yaml
api:
  extraContainers:
    - name: cloud-sql-proxy
      image: gcr.io/cloud-sql-connectors/cloud-sql-proxy:2.24.1
      args:
        - --port=5432
        - my-project:us-west1:my-instance
      securityContext:
        runAsNonRoot: true

postgresql:
  enabled: false
  external:
    host: "127.0.0.1"
```

### Ingress

The control plane serves both the UI and its `/api/*` routes. The MemoraNexus
data API is exposed at `/v1/*`; Kubernetes routes this longer prefix to the API
service and sends other paths, including `/api/*`, to the control plane.

To expose the services via ingress:

```yaml
ingress:
  enabled: true
  className: "nginx"
  annotations:
    cert-manager.io/cluster-issuer: "letsencrypt-prod"
  hosts:
    - host: memoranexus.example.com
      paths:
        - path: /
          pathType: Prefix
          service: controlPlane
        - path: /v1
          pathType: Prefix
          service: api
  tls:
    - secretName: memoranexus-tls
      hosts:
        - memoranexus.example.com
```

### Gateway API

On clusters that use Gateway API instead of an Ingress controller, attach an
`HTTPRoute` to an existing Gateway. It splits paths the same way as the
Ingress: `/v1` to the API, everything else to the control plane. TLS is
terminated by the Gateway listener, so certificates are configured on the
Gateway, not in this chart.

```yaml
gatewayApi:
  enabled: true
  parentRefs:
    - name: internal-gateway
      namespace: gwapi
      sectionName: https   # optional: attach to one listener
  hostnames:
    - memoranexus.example.com
```

The Gateway must allow routes from the release namespace
(`allowedRoutes.namespaces`).

### Prometheus metrics

The api (port 8888) and worker (port 8889) containers expose Prometheus
format metrics at `/metrics`. The control plane does not expose metrics.
On clusters running the Prometheus operator (e.g. kube-prometheus-stack),
enable ServiceMonitor discovery:

```yaml
metrics:
  serviceMonitor:
    enabled: true
    labels:
      release: kube-prometheus-stack  # must match the stack's serviceMonitorSelector
```

The worker monitor requires `worker.enabled: true`. Without the operator,
scrape `svc/<release>-api:8888/metrics` and `svc/<release>-worker:8889/metrics`
directly with annotation-based discovery or static targets.

### Extra objects

`extraObjects` deploys arbitrary manifests with the release, so they are
installed, upgraded and uninstalled together with MemoraNexus. Each entry is a
YAML map or a multi-line string and is rendered through `tpl`, so it can use
Helm templating. Typical uses are routing through an Istio service mesh in
place of the Ingress, and providing credentials as a SealedSecret consumed via
`existingSecret`:

```yaml
existingSecret: memoranexus-credentials

extraObjects:
  - apiVersion: bitnami.com/v1alpha1
    kind: SealedSecret
    metadata:
      name: memoranexus-credentials
    spec:
      encryptedData:
        MEMORANEXUS_API_LLM_API_KEY: AgB...
  - apiVersion: networking.istio.io/v1
    kind: VirtualService
    metadata:
      name: '{{ include "memoranexus.fullname" . }}'
    spec:
      hosts:
        - memoranexus.example.com
      gateways:
        - istio-system/public-gateway
      http:
        - match:
            - uri:
                prefix: /v1
          route:
            - destination:
                host: '{{ include "memoranexus.fullname" . }}-api'
        - route:
            - destination:
                host: '{{ include "memoranexus.fullname" . }}-control-plane'
```

In the map form a template expression must sit inside a quoted string. Use
the string form when a template must produce a non-string value or whole
blocks:

```yaml
extraObjects:
  - |
    apiVersion: networking.istio.io/v1
    kind: DestinationRule
    metadata:
      name: {{ include "memoranexus.fullname" . }}-api
      labels:
        {{- include "memoranexus.labels" . | nindent 4 }}
    spec:
      host: {{ include "memoranexus.fullname" . }}-api
      trafficPolicy:
        portLevelSettings:
          - port:
              number: {{ .Values.api.service.port }}
            connectionPool:
              http:
                idleTimeout: 300s
```

## Upgrading

```bash
helm upgrade memoranexus ./helm/memoranexus -n memoranexus
```

## Uninstalling

```bash
helm uninstall memoranexus -n memoranexus
```

## Components

The chart deploys:

- **API**: The main MemoraNexus API server for memory operations
- **Control Plane**: Web UI for managing agents and viewing memories

## Development

### Lint the chart

```bash
helm lint ./helm/memoranexus
```

### Template locally

```bash
helm template memoranexus ./helm/memoranexus --debug
```

### Dry run installation

```bash
helm install memoranexus ./helm/memoranexus --dry-run --debug
```
