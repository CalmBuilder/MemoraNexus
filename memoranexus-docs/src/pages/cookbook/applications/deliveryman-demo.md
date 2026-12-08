---
sidebar_position: 7
---

# Deliveryman Demo


:::warning Historical example
This page describes a historical demo. Its backend and frontend source are not included in this repository or configured for distribution, so the demo cannot currently be run from this page. The workflow below is illustrative, not a verified result of this release.
:::


This example describes a delivery agent navigating an office complex and using MemoraNexus to recall employee locations and routes. The historical outcomes have not been validated for the current release.

## Prerequisites

- Python 3.11+
- Node.js 18+
- [uv](https://docs.astral.sh/uv/) (Python package manager)

## Setup (Fresh Environment)

### 1. Clone Repositories

Only the MemoraNexus engine repository is configured:

```bash
git clone https://github.com/CalmBuilder/MemoraNexus.git
cd MemoraNexus
```

The separate demo source repository has not been configured.

### 2. Start MemoraNexus API

From a configured source checkout, start the project with:

```bash
./app.sh start
```

### 3. Start MemoraNexus Control Plane (Optional)

The same script starts the management console; check `./app.sh status` for the current services.

### 4. Start Demo Backend

The historical demo backend is not available in this checkout.

### 5. Start Demo Frontend

The historical demo frontend is not available in this checkout.

### 6. Open the Demo

Starting MemoraNexus alone does not start the historical demo.

## How It Works

1. The agent receives a delivery task (e.g., "Deliver Package #3954 to Victor Huang")
2. It navigates a multi-building complex with floors, elevators, and sky bridges
3. Along the way it encounters employees and learns their locations
4. After each delivery, the conversation is sent to MemoraNexus via the **retain** API
5. MemoraNexus can extract facts; mental models require appropriate configuration and validation
6. On subsequent deliveries, the agent queries MemoraNexus to recall what it learned

## Architecture

```
Browser (5173) → Frontend (React + Phaser)
                    ↓ WebSocket
                 Backend (8000) → FastAPI + Delivery Agent
                    ↓ HTTP
                 MemoraNexus API (8888) → Memory Engine + PostgreSQL
```

## Troubleshooting

The historical demo is not distributed here, so its frontend and backend troubleshooting instructions are not applicable to this checkout. For the memory engine, check `./app.sh status` and the [configuration reference](/developer/configuration).
