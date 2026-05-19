# SeLA Orchestrator Service

## Overview

This service implements the main orchestration layer of the SeLA research prototype. It operates as the central runtime governance component responsible for interpreting executable agreements, coordinating distributed processing operations, and invoking auxiliary protection and audit services.

The orchestrator evaluates agreement conditions before processing operations are executed and coordinates anonymization and traceability mechanisms within a unified runtime control flow.

---

## Features

- Agreement-centered runtime orchestration
- Creation and management of executable agreements
- Coordination of anonymization and audit services
- Agreement-linked operation execution
- Lightweight GDPR-oriented validation mechanisms
- Distributed service health monitoring
- REST API for runtime governance operations

---

## API Endpoints

### `GET /health`

Returns the operational status of the orchestration service.

#### Example Response

```json
{
  "status": "healthy",
  "service": "SeLA Orchestrator Service",
  "timestamp": "2026-01-02T10:30:00Z"
}
```

---

### `POST /api/v1/agreements`

Creates a new executable agreement.

#### Example Request

```json
{
  "name": "Healthcare Research Agreement",
  "parties": {
    "provider": "Hospital A",
    "consumer": "Research Institution B"
  },
  "data_type": "medical_records",
  "purpose": "clinical_research",
  "legal_basis": "consentimiento",
  "anonymization_level": "high",
  "duration_hours": 24,
  "maximum_volume": 1000
}
```

#### Example Response

```json
{
  "status": "success",
  "agreement": {
    "id": "generated-uuid",
    "status": "active",
    "agreement_hash": "generated-hash"
  }
}
```

---

### `POST /api/v1/agreements/{agreement_id}/execute`

Executes an operation governed by an executable agreement.

#### Example Request

```json
{
  "operation": "process_healthcare_data",
  "data": {
    "name": "John Doe",
    "email": "john@example.com",
    "national_id": "12345678A",
    "age": 35
  },
  "parameters": {
    "processing_mode": "research"
  }
}
```

---

### `GET /api/v1/agreements`

Returns the list of registered agreements.

---

### `GET /api/v1/agreements/{agreement_id}`

Returns information associated with a specific agreement.

---

### `GET /api/v1/operations/status`

Returns aggregated operational statistics.

---

### `GET /api/v1/health/detailed`

Performs distributed health validation across dependent services.

---

### `GET /api/v1/infrastructure`

Returns service discovery and infrastructure information.

---

### `GET /api/v1/info`

Returns service metadata and API information.

---

## Dependent Services

| Service | Default Port |
|---|---|
| SeLA Anonymization Service | `8001` |
| SeLA Audit Service | `8002` |

---

## Local Execution

```bash
pip install -r requirements.txt

export ANONYMIZATION_SERVICE_URL=http://localhost:8001
export AUDIT_SERVICE_URL=http://localhost:8002

uvicorn app:app --host 0.0.0.0 --port 8000
```

---

## Docker Execution

```bash
docker build -t sela-orchestrator-service .

docker run -p 8000:8000 \
  -e ANONYMIZATION_SERVICE_URL=http://host.docker.internal:8001 \
  -e AUDIT_SERVICE_URL=http://host.docker.internal:8002 \
  sela-orchestrator-service
```

---

## Environment Variables

| Variable | Description | Default |
|---|---|---|
| `ANONYMIZATION_SERVICE_URL` | URL of the anonymization service | `http://sela-anonymization:8001` |
| `AUDIT_SERVICE_URL` | URL of the audit service | `http://sela-audit:8002` |

---

## Disclaimer

This repository contains a research proof-of-concept prototype developed for experimental evaluation purposes. It is not intended for production deployment.