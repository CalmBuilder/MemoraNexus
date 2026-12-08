---
sidebar_position: 5
---

# ClaimsIQ — Insurance Claims Triage Agent Demo


:::warning Historical example
This page describes a historical demo. Its backend and frontend source are not included in this repository or configured for distribution, so the demo cannot currently be run from this page. The workflow below is illustrative, not a verified result of this release.
:::


The example describes an AI agent processing insurance claims through a multi-step workflow using [MemoraNexus](https://github.com/CalmBuilder/MemoraNexus) for memory.

The historical demo presented coverage rules, adjuster assignments, and escalation patterns in a pipeline dashboard; these outcomes have not been validated for the current release.

## Quick Start

### 1. Start MemoraNexus API (port 8888)

From a configured source checkout, the following starts the memory engine only:

```bash
./app.sh start
```

### 2. Start Backend (port 8000)

The demo-specific backend is not available in this checkout.

### 3. Start Frontend (port 5173)

The demo-specific frontend is not available in this checkout.

### 4. Open Browser

Starting MemoraNexus alone does not start the historical demo.

## How It Works

The agent processes insurance claims using 6 tools:

1. **Classify** the claim category (auto, property, flood, etc.)
2. **Look up** the policy details
3. **Check coverage** rules for the policy type
4. **Check fraud** indicators
5. **Assign** the right adjuster
6. **Submit** a decision for validation

The system validates each decision against ground truth. If the agent makes a mistake (wrong adjuster, incorrect coverage call), the decision is rejected with feedback — creating learning signal for MemoraNexus.

## Agent Modes

| Mode | Description |
|------|-------------|
| **No Memory** | Baseline — agent starts fresh every claim |
| **Recall** | Raw facts from past claims injected before processing |
| **Reflect** | LLM-synthesized knowledge injected |
| **Mental Models** | Pre-generated knowledge documents; refresh depends on configuration |

## Key Learning Challenges

- **Water damage vs Flood**: Gold policies cover water damage (burst pipe) but NOT flood damage (rain/river). The agent must learn this subtle distinction.
- **Adjuster routing**: 8 adjusters with different specialties and regions. The agent must learn who handles what.
- **Escalation thresholds**: Claims over $50K need a senior adjuster; over $100K need manager review.
- **Fraud detection**: Multiple indicators (near-limit claims, repeated address) route to the fraud specialist.

## Environment Variables

These are historical demo settings; their behavior cannot be validated without the missing demo source.

| Variable | Default | Description |
|----------|---------|-------------|
| `LLM_MODEL` | `openai/gpt-4o` | LLM model for the agent |
| `MEMORANEXUS_API_URL` | `http://localhost:8888` | MemoraNexus API URL |
| `BACKEND_PORT` | `8000` | Backend server port |
