{{/*
Expand the name of the chart.
*/}}
{{- define "memoranexus.name" -}}
{{- default .Chart.Name .Values.nameOverride | trunc 63 | trimSuffix "-" }}
{{- end }}

{{/*
Create a default fully qualified app name.
*/}}
{{- define "memoranexus.fullname" -}}
{{- if .Values.fullnameOverride }}
{{- .Values.fullnameOverride | trunc 63 | trimSuffix "-" }}
{{- else }}
{{- $name := default .Chart.Name .Values.nameOverride }}
{{- if contains $name .Release.Name }}
{{- .Release.Name | trunc 63 | trimSuffix "-" }}
{{- else }}
{{- printf "%s-%s" .Release.Name $name | trunc 63 | trimSuffix "-" }}
{{- end }}
{{- end }}
{{- end }}

{{/*
Create chart name and version as used by the chart label.
*/}}
{{- define "memoranexus.chart" -}}
{{- printf "%s-%s" .Chart.Name .Chart.Version | replace "+" "_" | trunc 63 | trimSuffix "-" }}
{{- end }}

{{/*
Common labels
*/}}
{{- define "memoranexus.labels" -}}
helm.sh/chart: {{ include "memoranexus.chart" . }}
{{ include "memoranexus.selectorLabels" . }}
{{- if .Chart.AppVersion }}
app.kubernetes.io/version: {{ .Chart.AppVersion | quote }}
{{- end }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
{{- end }}

{{/*
Selector labels
*/}}
{{- define "memoranexus.selectorLabels" -}}
app.kubernetes.io/name: {{ include "memoranexus.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
{{- end }}

{{/*
API labels
*/}}
{{- define "memoranexus.api.labels" -}}
{{ include "memoranexus.labels" . }}
app.kubernetes.io/component: api
{{- end }}

{{/*
API selector labels
*/}}
{{- define "memoranexus.api.selectorLabels" -}}
{{ include "memoranexus.selectorLabels" . }}
app.kubernetes.io/component: api
{{- end }}

{{/*
Control plane labels
*/}}
{{- define "memoranexus.controlPlane.labels" -}}
{{ include "memoranexus.labels" . }}
app.kubernetes.io/component: control-plane
{{- end }}

{{/*
Control plane selector labels
*/}}
{{- define "memoranexus.controlPlane.selectorLabels" -}}
{{ include "memoranexus.selectorLabels" . }}
app.kubernetes.io/component: control-plane
{{- end }}

{{/*
Worker labels
*/}}
{{- define "memoranexus.worker.labels" -}}
{{ include "memoranexus.labels" . }}
app.kubernetes.io/component: worker
{{- end }}

{{/*
Worker selector labels
*/}}
{{- define "memoranexus.worker.selectorLabels" -}}
{{ include "memoranexus.selectorLabels" . }}
app.kubernetes.io/component: worker
{{- end }}

{{/*
Create the name of the service account to use
*/}}
{{- define "memoranexus.serviceAccountName" -}}
{{- if .Values.serviceAccount.create }}
{{- default (include "memoranexus.fullname" .) .Values.serviceAccount.name }}
{{- else }}
{{- default "default" .Values.serviceAccount.name }}
{{- end }}
{{- end }}

{{/*
Generate database URL
*/}}
{{- define "memoranexus.databaseUrl" -}}
{{- if .Values.databaseUrl }}
{{- .Values.databaseUrl }}
{{- else if .Values.postgresql.enabled }}
{{- printf "postgresql://%s:%s@%s-postgresql:%d/%s" .Values.postgresql.auth.username .Values.postgresql.auth.password (include "memoranexus.fullname" .) (.Values.postgresql.service.port | int) .Values.postgresql.auth.database }}
{{- else }}
{{- printf "postgresql://%s:$(POSTGRES_PASSWORD)@%s:%d/%s" .Values.postgresql.external.username .Values.postgresql.external.host (.Values.postgresql.external.port | int) .Values.postgresql.external.database }}
{{- end }}
{{- end }}

{{/*
API URL for control plane
*/}}
{{- define "memoranexus.apiUrl" -}}
{{- printf "http://%s-api:%d" (include "memoranexus.fullname" .) (.Values.api.service.port | int) }}
{{- end }}

{{/*
TEI reranker labels
*/}}
{{- define "memoranexus.tei.reranker.labels" -}}
{{ include "memoranexus.labels" . }}
app.kubernetes.io/component: tei-reranker
{{- end }}

{{/*
TEI reranker selector labels
*/}}
{{- define "memoranexus.tei.reranker.selectorLabels" -}}
{{ include "memoranexus.selectorLabels" . }}
app.kubernetes.io/component: tei-reranker
{{- end }}

{{/*
TEI embedding labels
*/}}
{{- define "memoranexus.tei.embedding.labels" -}}
{{ include "memoranexus.labels" . }}
app.kubernetes.io/component: tei-embedding
{{- end }}

{{/*
TEI embedding selector labels
*/}}
{{- define "memoranexus.tei.embedding.selectorLabels" -}}
{{ include "memoranexus.selectorLabels" . }}
app.kubernetes.io/component: tei-embedding
{{- end }}

{{/*
Get the name of the secret to use
*/}}
{{- define "memoranexus.secretName" -}}
{{- if .Values.existingSecret }}
{{- .Values.existingSecret }}
{{- else }}
{{- printf "%s-secret" (include "memoranexus.fullname" .) }}
{{- end }}
{{- end }}

{{/*
revisionHistoryLimit for a workload: the component value wins over the global
one; both unset renders nothing, keeping the Kubernetes default (10). 0 is a
valid value, so test for null rather than truthiness.
Usage: include "memoranexus.revisionHistoryLimit" (dict "local" .Values.api.revisionHistoryLimit "root" .)
*/}}
{{- define "memoranexus.revisionHistoryLimit" -}}
{{- $limit := .root.Values.revisionHistoryLimit -}}
{{- if not (kindIs "invalid" .local) }}{{ $limit = .local }}{{ end -}}
{{- if not (kindIs "invalid" $limit) }}revisionHistoryLimit: {{ $limit }}{{ end -}}
{{- end }}

{{/*
topologySpreadConstraints list for a workload. A constraint without a
labelSelector gets the component's selector labels, so one chart-wide value
spreads each component's own pods (with no labelSelector Kubernetes counts no
pods and the constraint does nothing).
Usage: include "memoranexus.topologySpreadConstraints" (dict "constraints" $list "selectorLabels" (include "memoranexus.api.selectorLabels" $))
*/}}
{{- define "memoranexus.topologySpreadConstraints" -}}
{{- $out := list }}
{{- range .constraints }}
{{- $c := deepCopy . }}
{{- if not (hasKey $c "labelSelector") }}
{{- $_ := set $c "labelSelector" (dict "matchLabels" (fromYaml $.selectorLabels)) }}
{{- end }}
{{- $out = append $out $c }}
{{- end }}
{{- toYaml $out }}
{{- end }}
