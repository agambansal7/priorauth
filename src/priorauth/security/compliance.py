from __future__ import annotations

HIPAA_CONTROLS = [
    "encryption_at_rest",
    "encryption_in_transit",
    "rbac",
    "audit_log",
    "phi_redaction",
]

SOC2_CONTROLS = [
    "change_management",
    "access_reviews",
    "incident_response",
    "vendor_management",
]


def compliance_checklist() -> dict:
    return {"hipaa": HIPAA_CONTROLS, "soc2": SOC2_CONTROLS}
