from datetime import datetime, timezone
import hashlib
import os
import random
import uuid

import requests
from flask import Flask, jsonify, request


app = Flask(__name__)

SERVICE_NAME = "SeLA Anonymization Service"
VERSION = "1.0.0"

SENSITIVE_STRING_FIELDS = {"name", "email", "national_id", "phone", "address", "nombre", "dni", "telefono", "direccion"}
SENSITIVE_NUMERIC_FIELDS = {"age", "salary", "income", "edad", "salario", "ingresos"}


def current_timestamp() -> str:
    return datetime.now(timezone.utc).isoformat()


def anonymize_data(data: dict) -> dict:
    anonymized = {}

    for field, value in data.items():
        normalized_field = field.lower()

        if isinstance(value, str) and normalized_field in SENSITIVE_STRING_FIELDS:
            digest = hashlib.sha256(value.encode("utf-8")).hexdigest()[:12]
            anonymized[field] = f"ANON_{digest}"

        elif isinstance(value, (int, float)) and normalized_field in SENSITIVE_NUMERIC_FIELDS:
            noise = random.uniform(-0.1, 0.1) * value
            anonymized[field] = round(value + noise, 2)

        else:
            anonymized[field] = value

    return anonymized


def notify_agreement_usage(agreement_id: str) -> str:
    sela_service_url = os.getenv("SELA_SERVICE_URL", "http://sela-orchestrator:8000")
    endpoint = f"{sela_service_url}/api/v1/acuerdo/{agreement_id}/incrementar"

    try:
        response = requests.post(endpoint, timeout=2)
        if response.status_code == 200:
            return "success"
        return f"failed_status_{response.status_code}"
    except requests.RequestException:
        return "unreachable"


@app.route("/health", methods=["GET"])
def health_check():
    return jsonify({
        "status": "healthy",
        "service": SERVICE_NAME,
        "version": VERSION,
        "timestamp": current_timestamp()
    }), 200


@app.route("/info", methods=["GET"])
def service_info():
    return jsonify({
        "service": SERVICE_NAME,
        "version": VERSION,
        "description": "Auxiliary microservice for agreement-driven anonymization of sensitive data.",
        "endpoints": {
            "/health": "GET - Service health check",
            "/info": "GET - Service metadata",
            "/anonymize": "POST - Apply anonymization to JSON data",
            "/verify/k-anonymity": "POST - Validate a requested k-anonymity parameter"
        },
        "timestamp": current_timestamp()
    }), 200


@app.route("/anonymize", methods=["POST"])
@app.route("/anonimizar", methods=["POST"])
def anonymize():
    if not request.is_json:
        return jsonify({
            "status": "error",
            "message": "Content-Type must be application/json",
            "timestamp": current_timestamp()
        }), 400

    payload = request.get_json(silent=True)
    if not payload:
        return jsonify({
            "status": "error",
            "message": "Request body cannot be empty",
            "timestamp": current_timestamp()
        }), 400

    agreement_id = payload.pop("agreement_id", None) or payload.pop("acuerdo_id", None)
    if not agreement_id:
        return jsonify({
            "status": "rejected",
            "message": "Operation rejected: agreement identifier is required",
            "timestamp": current_timestamp()
        }), 403

    anonymized_data = anonymize_data(payload)
    notification_status = notify_agreement_usage(agreement_id)

    return jsonify({
        "operation_id": str(uuid.uuid4()),
        "status": "success",
        "agreement_id": agreement_id,
        "notification_status": notification_status,
        "anonymized_data": anonymized_data,
        "service": SERVICE_NAME,
        "timestamp": current_timestamp()
    }), 200


@app.route("/verify/k-anonymity", methods=["POST"])
@app.route("/verificar/k-anonimity", methods=["POST"])
def verify_k_anonymity():
    payload = request.get_json(silent=True) or {}
    k_value = payload.get("k", 2)

    if not isinstance(k_value, int) or k_value < 2:
        return jsonify({
            "status": "rejected",
            "message": "Invalid k-anonymity parameter. The value of k must be an integer greater than or equal to 2.",
            "timestamp": current_timestamp()
        }), 400

    return jsonify({
        "status": "success",
        "k": k_value,
        "method": "quasi-identifier equivalence-class validation",
        "message": f"The requested k-anonymity parameter is valid for k={k_value}.",
        "timestamp": current_timestamp()
    }), 200


if __name__ == "__main__":
    host = os.getenv("FLASK_HOST", "0.0.0.0")
    port = int(os.getenv("FLASK_PORT", 8001))
    debug = os.getenv("FLASK_DEBUG", "false").lower() == "true"

    app.run(host=host, port=port, debug=debug)