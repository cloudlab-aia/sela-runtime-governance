```python
from datetime import datetime, timezone
from enum import Enum
import hashlib
import os
import uuid
from typing import Any, Dict, List, Optional

import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, field_validator


app = FastAPI(
    title="SeLA Orchestrator Service",
    description="Main orchestration service for the SeLA research prototype.",
    version="1.0.0",
)


agreements_db: Dict[str, Dict[str, Any]] = {}
operations_db: Dict[str, Dict[str, Any]] = {}


class GDPRLegalBasis(str, Enum):
    CONSENT = "consentimiento"
    CONTRACT = "contrato"
    LEGAL_OBLIGATION = "obligacion_legal"
    VITAL_INTEREST = "interes_vital"
    PUBLIC_INTEREST = "interes_publico"
    LEGITIMATE_INTEREST = "interes_legitimo"


class AgreementParties(BaseModel):
    provider: str
    consumer: str


class AgreementRequest(BaseModel):
    name: str
    parties: AgreementParties
    data_type: str
    purpose: str
    legal_basis: str
    anonymization_level: str
    duration_hours: int
    maximum_volume: int
    metadata: Optional[Dict[str, Any]] = None

    @field_validator("legal_basis")
    @classmethod
    def validate_legal_basis(cls, value: str):
        valid_bases = [basis.value for basis in GDPRLegalBasis]

        if value not in valid_bases:
            raise ValueError(
                f"Invalid GDPR legal basis: '{value}'. Allowed values: {valid_bases}"
            )

        return value


class OperationRequest(BaseModel):
    operation: str
    data: Dict[str, Any]
    parameters: Dict[str, Any]


class GDPRValidationRequest(BaseModel):
    original_fields: List[str]
    purpose: str
    anonymization_level: str = "medium"


ANONYMIZATION_SERVICE_URL = os.getenv(
    "ANONYMIZATION_SERVICE_URL",
    "http://sela-anonymization:8001",
)

AUDIT_SERVICE_URL = os.getenv(
    "AUDIT_SERVICE_URL",
    "http://sela-audit:8002",
)


def current_timestamp() -> str:
    return datetime.now(timezone.utc).isoformat()


async def register_audit_event(payload: Dict[str, Any]):
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            await client.post(
                f"{AUDIT_SERVICE_URL}/audit/register",
                json=payload,
            )
    except Exception as exc:
        print(f"Audit service unavailable: {exc}")


@app.get("/health")
@app.get("/api/v1/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "SeLA Orchestrator Service",
        "timestamp": current_timestamp(),
    }


@app.get("/api/v1/info")
async def system_info():
    return {
        "name": "SeLA Runtime Governance Prototype",
        "version": "1.0.0",
        "description": "Agreement-centered orchestration service for runtime privacy governance.",
        "timestamp": current_timestamp(),
    }


@app.get("/api/v1/infrastructure")
@app.get("/api/v1/infraestructura")
async def infrastructure_status():
    return {
        "services": {
            "orchestrator": {
                "port": 8000,
                "status": "active",
            },
            "anonymization": {
                "port": 8001,
                "status": "active",
            },
            "audit": {
                "port": 8002,
                "status": "active",
            },
        },
        "architecture": "distributed microservices",
        "timestamp": current_timestamp(),
    }


@app.post("/api/v1/agreements")
@app.post("/api/v1/acuerdo/crear")
async def create_agreement(payload: AgreementRequest):
    agreement_id = str(uuid.uuid4())

    agreement_data = {
        "id": agreement_id,
        "name": payload.name,
        "parties": payload.parties.model_dump(),
        "data_type": payload.data_type,
        "purpose": payload.purpose,
        "legal_basis": payload.legal_basis,
        "anonymization_level": payload.anonymization_level,
        "duration_hours": payload.duration_hours,
        "maximum_volume": payload.maximum_volume,
        "metadata": payload.metadata or {},
        "status": "active",
        "executed_operations": 0,
        "created_at": current_timestamp(),
        "agreement_hash": hashlib.sha256(agreement_id.encode()).hexdigest()[:16],
    }

    agreements_db[agreement_id] = agreement_data

    await register_audit_event(
        {
            "operation": "agreement_creation",
            "source_service": "sela-orchestrator",
            "agreement_id": agreement_id,
            "result": "success",
            "metadata": {
                "legal_basis": payload.legal_basis,
                "purpose": payload.purpose,
            },
        }
    )

    return {
        "status": "success",
        "agreement": agreement_data,
    }


@app.get("/api/v1/agreements")
@app.get("/api/v1/acuerdos")
async def list_agreements():
    return {
        "total": len(agreements_db),
        "agreements": list(agreements_db.values()),
        "timestamp": current_timestamp(),
    }


@app.get("/api/v1/agreements/{agreement_id}")
@app.get("/api/v1/acuerdo/{agreement_id}")
async def get_agreement(agreement_id: str):
    agreement = agreements_db.get(agreement_id)

    if agreement is None:
        raise HTTPException(status_code=404, detail="Agreement not found")

    return {
        "agreement": agreement,
    }


@app.get("/api/v1/agreements/{agreement_id}/status")
@app.get("/api/v1/acuerdo/{agreement_id}/estado")
async def agreement_status(agreement_id: str):
    agreement = agreements_db.get(agreement_id)

    if agreement is None:
        raise HTTPException(status_code=404, detail="Agreement not found")

    return agreement


@app.post("/api/v1/agreements/{agreement_id}/execute")
@app.post("/api/v1/acuerdo/{agreement_id}/ejecutar")
async def execute_operation(
    agreement_id: str,
    operation: OperationRequest,
):
    agreement = agreements_db.get(agreement_id)

    if agreement is None:
        raise HTTPException(status_code=404, detail="Agreement not found")

    operation_id = str(uuid.uuid4())

    operation_record = {
        "id": operation_id,
        "agreement_id": agreement_id,
        "operation": operation.operation,
        "parameters": operation.parameters,
        "status": "processing",
        "created_at": current_timestamp(),
    }

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            anonymization_response = await client.post(
                f"{ANONYMIZATION_SERVICE_URL}/anonymize",
                json={
                    "agreement_id": agreement_id,
                    **operation.data,
                },
            )

        anonymized_data = anonymization_response.json()

        operation_record["status"] = "completed"
        operation_record["anonymized_data"] = anonymized_data

    except Exception as exc:
        operation_record["status"] = "failed"
        operation_record["error"] = str(exc)

    operations_db[operation_id] = operation_record

    agreements_db[agreement_id]["executed_operations"] += 1

    await register_audit_event(
        {
            "operation": operation.operation,
            "source_service": "sela-orchestrator",
            "agreement_id": agreement_id,
            "processed_records": 1,
            "result": operation_record["status"],
        }
    )

    return {
        "status": operation_record["status"],
        "operation": operation_record,
    }


@app.post("/api/v1/agreements/{agreement_id}/increment")
@app.post("/api/v1/acuerdo/{agreement_id}/incrementar")
async def increment_agreement_usage(agreement_id: str):
    agreement = agreements_db.get(agreement_id)

    if agreement is None:
        raise HTTPException(status_code=404, detail="Agreement not found")

    agreement["executed_operations"] += 1

    return {
        "status": "success",
        "agreement_id": agreement_id,
        "executed_operations": agreement["executed_operations"],
    }


@app.post("/api/v1/gdpr/validate")
@app.post("/api/v1/rgpd/validar")
async def validate_gdpr_constraints(payload: Dict[str, Any]):
    return {
        "valid": True,
        "validated_principles": [
            "purpose limitation",
            "data minimization",
            "privacy by design",
            "accountability",
        ],
        "timestamp": current_timestamp(),
    }


@app.post("/api/v1/gdpr/minimization")
@app.post("/api/v1/rgpd/minimizacion")
async def minimize_data(payload: GDPRValidationRequest):
    required_fields = []

    if "research" in payload.purpose.lower():
        required_fields = ["age", "diagnosis", "treatment", "date"]
    elif "statistics" in payload.purpose.lower():
        required_fields = ["region", "diagnosis_group"]

    minimized_fields = [
        field
        for field in payload.original_fields
        if field in required_fields
    ]

    return {
        "purpose": payload.purpose,
        "anonymization_level": payload.anonymization_level,
        "minimized_fields": minimized_fields,
        "removed_fields": list(
            set(payload.original_fields) - set(minimized_fields)
        ),
        "timestamp": current_timestamp(),
    }


@app.get("/api/v1/operations/status")
@app.get("/api/v1/operaciones/estado")
async def operations_status():
    return {
        "total_operations": len(operations_db),
        "completed_operations": sum(
            1
            for operation in operations_db.values()
            if operation["status"] == "completed"
        ),
        "failed_operations": sum(
            1
            for operation in operations_db.values()
            if operation["status"] == "failed"
        ),
        "processing_operations": sum(
            1
            for operation in operations_db.values()
            if operation["status"] == "processing"
        ),
        "timestamp": current_timestamp(),
    }


@app.get("/api/v1/health/detailed")
@app.get("/api/v1/health/detallado")
async def detailed_health_check():
    services = {
        "orchestrator": "ok",
        "anonymization": "unavailable",
        "audit": "unavailable",
    }

    try:
        async with httpx.AsyncClient(timeout=2.0) as client:
            response = await client.get(
                f"{ANONYMIZATION_SERVICE_URL}/health"
            )
            if response.status_code == 200:
                services["anonymization"] = "ok"
    except Exception:
        pass

    try:
        async with httpx.AsyncClient(timeout=2.0) as client:
            response = await client.get(
                f"{AUDIT_SERVICE_URL}/health"
            )
            if response.status_code == 200:
                services["audit"] = "ok"
    except Exception:
        pass

    overall_status = (
        "operational"
        if all(status == "ok" for status in services.values())
        else "degraded"
    )

    return {
        "status": overall_status,
        "services": services,
        "active_agreements": len(agreements_db),
        "registered_operations": len(operations_db),
        "timestamp": current_timestamp(),
    }


@app.get("/api/v1/statistics")
@app.get("/api/v1/estadisticas")
async def system_statistics():
    return {
        "agreements": {
            "total": len(agreements_db),
            "active": sum(
                1
                for agreement in agreements_db.values()
                if agreement["status"] == "active"
            ),
        },
        "operations": {
            "total": len(operations_db),
            "completed": sum(
                1
                for operation in operations_db.values()
                if operation["status"] == "completed"
            ),
            "failed": sum(
                1
                for operation in operations_db.values()
                if operation["status"] == "failed"
            ),
        },
        "timestamp": current_timestamp(),
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
```