# SeLA Audit Service

## Overview

This service provides audit registration and traceability capabilities for the SeLA research prototype. It operates as an auxiliary microservice responsible for recording agreement-linked operational events and maintaining verifiable execution evidence across distributed processing workflows.

The implementation integrates persistent storage through PostgreSQL together with lightweight hash-based integrity verification mechanisms.

---

## Features

- Registration of agreement-linked operational events
- Persistent audit storage using PostgreSQL
- Hash-based integrity verification
- Retrieval of audit logs and agreement-specific events
- Lightweight traceability and audit reporting
- Health and service metadata endpoints

---

## API Endpoints

### `GET /health`

Returns the operational status of the service and database connectivity.

#### Example Response

```json
{
  "status": "healthy",
  "service": "SeLA Audit Service",
  "database_status": "healthy",
  "blockchain_enabled": true,
  "timestamp": "2026-01-02T10:30:00Z"
}
```

---

### `POST /audit/register`

Registers an operational audit event.

#### Example Request

```json
{
  "operation": "process_data",
  "source_service": "SeLA Orchestrator",
  "agreement_id": "agreement-001",
  "processed_records": 5,
  "result": "success",
  "metadata": {
    "user": "system",
    "source_ip": "192.168.1.1"
  }
}
```

#### Example Response

```json
{
  "status": "success",
  "operation_id": "generated-uuid",
  "agreement_id": "agreement-001",
  "audit_hash": "generated-hash",
  "blockchain_verified": true,
  "timestamp": "2026-01-02T10:30:00Z"
}
```

---

### `GET /audit/logs`

Returns recently registered audit events.

#### Query Parameters

| Parameter | Description | Default |
|---|---|---|
| `limit` | Maximum number of returned logs | `50` |

---

### `GET /audit/logs/agreement/{agreement_id}`

Returns audit events associated with a specific agreement.

---

### `GET /audit/integrity`

Performs lightweight integrity verification over registered audit events.

---

### `GET /audit/status`

Returns the current operational status of the audit layer.

---

### `GET /info`

Returns service metadata and available API endpoints.

---

## Database Schema

### `audit_logs`

```sql
CREATE TABLE audit_logs (
    id SERIAL PRIMARY KEY,
    operation_id UUID NOT NULL,
    operation VARCHAR(100) NOT NULL,
    source_service VARCHAR(100) NOT NULL,
    agreement_id VARCHAR(100),
    processed_records INTEGER DEFAULT 0,
    result TEXT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metadata JSONB,
    audit_hash VARCHAR(128),
    blockchain_verified BOOLEAN DEFAULT FALSE
);
```

---

## Local Execution

### Requirements

- PostgreSQL instance
- Database named `auditoria_db`
- User `auditoria_user` with database permissions

```bash
pip install -r requirements.txt

export DATABASE_URL=postgresql://auditoria_user:auditoria_pass@localhost:5432/auditoria_db

uvicorn app:app --host 0.0.0.0 --port 8002
```

---

## Docker Execution

```bash
docker build -t sela-audit-service .

docker run -p 8002:8002 \
  -e DATABASE_URL=postgresql://auditoria_user:auditoria_pass@host.docker.internal:5432/auditoria_db \
  sela-audit-service
```

---

## Environment Variables

| Variable | Description | Default |
|---|---|---|
| `DATABASE_URL` | PostgreSQL connection URL | `postgresql://auditoria_user:auditoria_pass@postgres:5432/auditoria_db` |
| `BLOCKCHAIN_ENABLED` | Enables lightweight integrity verification | `true` |

---

## Disclaimer

This repository contains a research proof-of-concept prototype developed for experimental evaluation purposes. It is not intended for production deployment.