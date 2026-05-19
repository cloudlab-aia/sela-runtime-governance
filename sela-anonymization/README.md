# SeLA Anonymization Service

## Overview

This service provides anonymization capabilities for the SeLA research prototype. It operates as an auxiliary microservice responsible for applying agreement-driven protection mechanisms to sensitive data before processing operations are executed.

The implementation includes deterministic pseudonymization for sensitive textual attributes and lightweight noise injection for selected numerical fields.

---

## Features

- Deterministic anonymization of sensitive identifiers
- Noise-based perturbation of numerical attributes
- REST API for anonymization requests
- Agreement-linked processing validation
- Health and service metadata endpoints

---

## API Endpoints

### `GET /health`

Returns the operational status of the service.

#### Example Response

```json
{
  "status": "healthy",
  "service": "SeLA Anonymization Service",
  "version": "1.0.0",
  "timestamp": "2026-01-02T10:30:00Z"
}
```

### `POST /anonymize`

Applies anonymization mechanisms to JSON-formatted input data.

#### Example Request

```json
{
  "agreement_id": "agreement-001",
  "name": "John Doe",
  "email": "john@example.com",
  "national_id": "12345678A",
  "age": 35,
  "salary": 50000
}
```

#### Example Response

```json
{
  "operation_id": "generated-uuid",
  "status": "success",
  "agreement_id": "agreement-001",
  "notification_status": "success",
  "anonymized_data": {
    "name": "ANON_a1b2c3d4e5f6",
    "email": "ANON_g7h8i9j0k1l2",
    "national_id": "ANON_m3n4o5p6q7r8",
    "age": 34.2,
    "salary": 49800.5
  },
  "service": "SeLA Anonymization Service",
  "timestamp": "2026-01-02T10:30:00Z"
}
```

### `GET /info`

Returns service metadata and available API endpoints.

---

## Local Execution

```bash
pip install -r requirements.txt
python app.py
```

---

## Docker Execution

```bash
docker build -t sela-anonymization-service .
docker run -p 8001:8001 sela-anonymization-service
```

---

## Environment Variables

| Variable | Description | Default |
|---|---|---|
| `FLASK_HOST` | Service host | `0.0.0.0` |
| `FLASK_PORT` | Service port | `8001` |
| `FLASK_DEBUG` | Debug mode | `false` |

---

## Disclaimer

This repository contains a research proof-of-concept prototype developed for experimental evaluation purposes. It is not intended for production deployment.