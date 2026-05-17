from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class DrugClass(str, Enum):
    PCSK9_MAB = "pcsk9_mab"
    INCLISIRAN = "inclisiran"


class PayerProfileIn(BaseModel):
    payer_id: str
    payer_name: str
    ldl_threshold_mg_dl: float = 70.0
    requires_ezetimibe_trial: bool = True
    required_statin_trials: int = 1


class EvaluationRequest(BaseModel):
    drug_class: DrugClass
    epic_fhir_payload: dict
    payer_profile: PayerProfileIn | None = None


class SubmissionRequest(BaseModel):
    case_id: str
    patient_id: str
    payer_id: str
    drug_class: DrugClass
    idempotency_key: str = Field(min_length=8)


class DecisionWebhookRequest(BaseModel):
    submission_id: str
    approved: bool
    reason: str | None = None


class AppealDraftRequest(BaseModel):
    submission_id: str
    denial_reason: str


class BillingEventsRequest(BaseModel):
    events: list[dict] = []


class ErrorResponse(BaseModel):
    code: str
    message: str
    details: Any = None
    request_id: str


class ApiResponse(BaseModel):
    request_id: str
    data: dict
