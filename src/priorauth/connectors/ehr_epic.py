from __future__ import annotations

import os
from typing import Any
from urllib.parse import urlencode

import httpx


EPIC_FHIR_BASE_URL = os.getenv("EPIC_FHIR_BASE_URL", "")
EPIC_TOKEN_URL = os.getenv("EPIC_TOKEN_URL", "")
EPIC_CLIENT_ID = os.getenv("EPIC_CLIENT_ID", "")
EPIC_CLIENT_SECRET = os.getenv("EPIC_CLIENT_SECRET", "")


def build_epic_fhir_query(patient_id: str) -> dict:
    return {
        "patient": patient_id,
        "resources": [
            f"Condition?patient={patient_id}",
            f"Observation?patient={patient_id}&category=laboratory",
            f"MedicationRequest?patient={patient_id}",
            f"AllergyIntolerance?patient={patient_id}",
            f"DocumentReference?patient={patient_id}",
        ],
        "auth": "smart_on_fhir_oauth2",
    }


def fetch_access_token() -> str:
    if not all([EPIC_TOKEN_URL, EPIC_CLIENT_ID, EPIC_CLIENT_SECRET]):
        raise RuntimeError("Epic OAuth env vars are not configured")
    data = {
        "grant_type": "client_credentials",
        "client_id": EPIC_CLIENT_ID,
        "client_secret": EPIC_CLIENT_SECRET,
    }
    with httpx.Client(timeout=20.0) as client:
        resp = client.post(EPIC_TOKEN_URL, data=data)
        resp.raise_for_status()
        token = resp.json().get("access_token")
        if not token:
            raise RuntimeError("Epic token response missing access_token")
        return token


def fetch_patient_bundle(patient_id: str, token: str | None = None) -> dict[str, Any]:
    if not EPIC_FHIR_BASE_URL:
        raise RuntimeError("EPIC_FHIR_BASE_URL is not configured")
    bearer = token or fetch_access_token()
    query = build_epic_fhir_query(patient_id)
    resources: dict[str, Any] = {}
    headers = {"Authorization": f"Bearer {bearer}"}
    with httpx.Client(timeout=20.0) as client:
        for r in query["resources"]:
            url = f"{EPIC_FHIR_BASE_URL.rstrip('/')}/{r}"
            resp = client.get(url, headers=headers)
            resp.raise_for_status()
            resources[r.split("?")[0]] = resp.json()
    return resources
