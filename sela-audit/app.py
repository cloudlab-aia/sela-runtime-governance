from datetime import datetime, timezone
import hashlib
import json
import os
import uuid
from typing import Any, Dict, List, Optional

import psycopg2
from fastapi import FastAPI, Query
from psycopg2.extras import RealDictCursor


app = FastAPI(
    title="SeLA Audit Service",
    description="Audit and traceability microservice for the SeLA research prototype.",
    version="2.0.0",
)

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://auditoria_user:auditoria_pass@postgres:5432/auditoria_db",
)

BLOCKCHAIN_ENABLED = os.getenv("BLOCKCHAIN_ENABLED", "true").lower() == "true"

audit_cache: List[Dict[str, Any]] = []


def current_timestamp() -> str:
    return datetime.now(timezone.utc).isoformat()


def get_db_connection():
    try:
        return psycopg2.connect(DATABASE_URL)
    except psycopg2.Error as exc:
        print(f"Database connection error: {exc}")
        return None


def calculate_hash(data: Dict[str, Any]) -> str:
    serialized_data = json.dumps(data, sort_keys=True, default=str)
    return hashlib.sha256(serialized_data.encode("utf-8")).hexdigest()


@app.on_event("startup")
async def initialize_database():
    connection = get_db_connection()
    if connection is None:
        print("Audit database unavailable during startup.")
        return

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS audit_logs (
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
                )
                """
            )

            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS audit_hashes (
                    id SERIAL PRIMARY KEY,
                    audit_hash VARCHAR(128) NOT NULL,
                    previous_hash VARCHAR(128),
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )

        connection.commit()
        print("Audit database initialized successfully.")

    except psycopg2.Error as exc:
        print(f"Database initialization error: {exc}")

    finally:
        connection.close()


@app.get("/health")
async def health_check():
    connection = get_db_connection()
    database_status = "healthy" if connection else "unhealthy"

    if connection:
        connection.close()

    return {
        "status": "healthy",
        "service": "SeLA Audit Service",
        "database_status": database_status,
        "blockchain_enabled": BLOCKCHAIN_ENABLED,
        "timestamp": current_timestamp(),
    }


@app.get("/info")
async def service_info():
    return {
        "service": "SeLA Audit Service",
        "version": "2.0.0",
        "description": "Auxiliary microservice for agreement-linked audit registration and traceability.",
        "endpoints": {
            "/health": "GET - Service health check",
            "/info": "GET - Service metadata",
            "/audit/register": "POST - Register an audit event",
            "/audit/logs": "GET - Retrieve recent audit events",
            "/audit/logs/agreement/{agreement_id}": "GET - Retrieve audit events linked to an agreement",
            "/audit/report": "POST - Generate a basic audit summary",
            "/audit/integrity": "GET - Verify cached audit integrity",
        },
        "timestamp": current_timestamp(),
    }


@app.post("/audit/register")
@app.post("/registrar")
async def register_audit_event(audit_event: Dict[str, Any]):
    operation_id = audit_event.get("operation_id") or audit_event.get("operacion_id") or str(uuid.uuid4())
    operation = audit_event.get("operation") or audit_event.get("operacion") or "generic_operation"
    source_service = audit_event.get("source_service") or audit_event.get("servicio_origen") or "sela-orchestrator"
    agreement_id = audit_event.get("agreement_id") or audit_event.get("acuerdo_id")
    processed_records = audit_event.get("processed_records") or audit_event.get("datos_procesados") or 0
    result = audit_event.get("result") or audit_event.get("resultado") or "success"
    metadata = audit_event.get("metadata") or audit_event.get("metadatos") or {}

    event_record = {
        "operation_id": operation_id,
        "operation": operation,
        "source_service": source_service,
        "agreement_id": agreement_id,
        "processed_records": processed_records,
        "result": result,
        "metadata": metadata,
        "timestamp": current_timestamp(),
    }

    audit_hash = calculate_hash(event_record)
    event_record["audit_hash"] = audit_hash

    audit_cache.append(event_record)

    connection = get_db_connection()
    if connection:
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO audit_logs
                    (operation_id, operation, source_service, agreement_id,
                     processed_records, result, metadata, audit_hash, blockchain_verified)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        operation_id,
                        operation,
                        source_service,
                        agreement_id,
                        processed_records,
                        result,
                        json.dumps(metadata),
                        audit_hash,
                        BLOCKCHAIN_ENABLED,
                    ),
                )

                cursor.execute(
                    """
                    INSERT INTO audit_hashes
                    (audit_hash, previous_hash)
                    VALUES (%s, %s)
                    """,
                    (
                        audit_hash,
                        audit_cache[-2]["audit_hash"] if len(audit_cache) > 1 else None,
                    ),
                )

            connection.commit()

        except psycopg2.Error as exc:
            print(f"Audit persistence error: {exc}")

        finally:
            connection.close()

    return {
        "status": "success",
        "operation_id": operation_id,
        "agreement_id": agreement_id,
        "audit_hash": audit_hash,
        "blockchain_verified": BLOCKCHAIN_ENABLED,
        "timestamp": current_timestamp(),
    }


@app.get("/audit/logs")
@app.get("/logs")
async def get_audit_logs(limit: int = Query(50, ge=1, le=500)):
    return {
        "total": len(audit_cache),
        "logs": audit_cache[-limit:],
        "timestamp": current_timestamp(),
    }


@app.get("/audit/logs/agreement/{agreement_id}")
@app.get("/logs/acuerdo/{agreement_id}")
async def get_logs_by_agreement(agreement_id: str, limit: int = Query(10, ge=1, le=100)):
    filtered_logs = [
        log for log in audit_cache
        if log.get("agreement_id") == agreement_id
    ]

    return {
        "agreement_id": agreement_id,
        "total": len(filtered_logs),
        "logs": filtered_logs[-limit:],
        "timestamp": current_timestamp(),
    }


@app.post("/audit/report")
@app.post("/reporte/generar")
async def generate_audit_report(report_request: Dict[str, Any]):
    report_type = report_request.get("report_type") or report_request.get("tipo_reporte") or "general"

    return {
        "status": "success",
        "report_type": report_type,
        "total_events": len(audit_cache),
        "generated_at": current_timestamp(),
    }


@app.get("/audit/integrity")
@app.get("/blockchain/verificar")
async def verify_audit_integrity():
    recomputed_hashes = []

    for event in audit_cache:
        event_copy = {
            key: value
            for key, value in event.items()
            if key != "audit_hash"
        }
        recomputed_hashes.append(calculate_hash(event_copy))

    stored_hashes = [event["audit_hash"] for event in audit_cache]
    integrity_valid = recomputed_hashes == stored_hashes

    return {
        "status": "verified" if integrity_valid else "failed",
        "integrity_valid": integrity_valid,
        "verified_events": len(audit_cache),
        "timestamp": current_timestamp(),
    }


@app.get("/audit/status")
@app.get("/blockchain/estado")
async def audit_status():
    last_hash: Optional[str] = audit_cache[-1]["audit_hash"] if audit_cache else None

    return {
        "status": "active",
        "registered_events": len(audit_cache),
        "last_hash": last_hash,
        "blockchain_enabled": BLOCKCHAIN_ENABLED,
        "timestamp": current_timestamp(),
    }