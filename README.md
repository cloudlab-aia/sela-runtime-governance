# SeLA Runtime Governance Prototype

Research prototype implementing the SeLA model for executable security and privacy agreements in distributed environments.

SeLA treats agreements as runtime governance entities capable of coordinating authorization, anonymization, traceability, and audit-related decisions across a microservices-based architecture.

This repository accompanies the paper:

**SeLA: Executable Agreements as a Runtime Control Plane for Privacy Enforcement**

---

## Overview

The prototype is composed of three main services:

| Service | Description | Port |
|---|---|---|
| `sela-orchestrator` | Main agreement orchestration and runtime governance service | `8000` |
| `sela-anonymization` | Auxiliary service for agreement-driven anonymization | `8001` |
| `sela-audit` | Auxiliary service for audit registration and traceability | `8002` |
| `postgres` | Persistent storage for audit records | `5432` |

The implementation is intended to evaluate architectural feasibility rather than provide a production-ready compliance platform.

---

## Repository Structure

```text
.
├── sela-orchestrator/
│   ├── app.py
│   ├── requirements.txt
│   └── Dockerfile
│
├── sela-anonymization/
│   ├── app.py
│   ├── requirements.txt
│   └── Dockerfile
│
├── sela-audit/
│   ├── app.py
│   ├── requirements.txt
│   ├── wait-for-postgres.sh
│   └── Dockerfile
│
├── docker-compose.yml
├── validate-prototype.ps1
├── README.md
└── .gitignore
```

---

## Requirements

- Docker
- Docker Compose
- PowerShell 5.1+ for Windows validation script

On Windows, local script execution may require:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

---

## Quick Start

Clone the repository:

```bash
git clone https://github.com/javihgcorreo/prototipo-sela_beta.git
cd prototipo-sela_beta
```

Start the prototype:

```bash
docker compose up --build -d
```

Check running containers:

```bash
docker compose ps
```

Stop the prototype:

```bash
docker compose down
```

To remove containers and volumes:

```bash
docker compose down -v
```

---

## Prototype Validation

A lightweight validation script is provided for Windows environments:

```powershell
.\validate-prototype.ps1
```

The script performs a basic reproducibility check by:

1. stopping previous containers;
2. rebuilding the prototype;
3. checking service availability;
4. creating an executable agreement;
5. executing a protected operation;
6. checking audit traceability.

---

## Main API Endpoints

### SeLA Orchestrator

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Service health check |
| `GET` | `/api/v1/info` | Service metadata |
| `GET` | `/api/v1/infrastructure` | Microservice infrastructure status |
| `POST` | `/api/v1/agreements` | Create an executable agreement |
| `GET` | `/api/v1/agreements` | List registered agreements |
| `GET` | `/api/v1/agreements/{agreement_id}` | Retrieve an agreement |
| `POST` | `/api/v1/agreements/{agreement_id}/execute` | Execute an operation governed by an agreement |
| `GET` | `/api/v1/operations/status` | Retrieve operation status summary |

### Anonymization Service

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Service health check |
| `GET` | `/info` | Service metadata |
| `POST` | `/anonymize` | Apply anonymization mechanisms to JSON data |
| `POST` | `/verify/k-anonymity` | Validate a requested k-anonymity parameter |

### Audit Service

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Service health check |
| `GET` | `/info` | Service metadata |
| `POST` | `/audit/register` | Register an audit event |
| `GET` | `/audit/logs` | Retrieve recent audit events |
| `GET` | `/audit/logs/agreement/{agreement_id}` | Retrieve audit events linked to an agreement |
| `GET` | `/audit/integrity` | Verify audit record integrity |
| `GET` | `/audit/status` | Retrieve audit layer status |

---

## Example Agreement Creation

```bash
curl -X POST http://localhost:8000/api/v1/agreements \
  -H "Content-Type: application/json" \
  -d '{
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
  }'
```

---

## Example Operation Execution

Replace `<agreement_id>` with the identifier returned when creating the agreement.

```bash
curl -X POST http://localhost:8000/api/v1/agreements/<agreement_id>/execute \
  -H "Content-Type: application/json" \
  -d '{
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
  }'
```

---

## Environment Variables

| Variable | Description | Default |
|---|---|---|
| `ANONYMIZATION_SERVICE_URL` | URL of the anonymization service | `http://sela-anonymization:8001` |
| `AUDIT_SERVICE_URL` | URL of the audit service | `http://sela-audit:8002` |
| `DATABASE_URL` | PostgreSQL connection URL for the audit service | `postgresql://auditoria_user:auditoria_pass@postgres:5432/auditoria_db` |
| `BLOCKCHAIN_ENABLED` | Enables lightweight integrity verification in the audit service | `true` |

---

## Notes on Scope

This repository contains a research proof-of-concept prototype developed for experimental evaluation purposes.

It is not intended for:

- production deployment;
- legal compliance certification;
- processing real personal data;
- replacing formal security, privacy, or regulatory assessment procedures.

---

## License

This prototype is provided for academic and research purposes.