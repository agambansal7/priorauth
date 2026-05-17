from __future__ import annotations

from uuid import uuid4

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from priorauth.billing.revenue import calculate_invoice
from priorauth.config.payer_profiles import DEFAULT_PROFILES, RULE_VERSION
from priorauth.connectors.ehr_epic import build_epic_fhir_query
from priorauth.connectors.payer_gateway import build_epa_submission
from priorauth.db import get_conn, init_db
from priorauth.integrations.epic.fhir_mapper import map_epic_fhir_payload
from priorauth.metrics import operational_kpis
from priorauth.delivery import delivery_status, submit_with_retry
from priorauth.maintenance import retention_plan_preview
from priorauth.models.api import (
    ApiResponse,
    AppealDraftRequest,
    BillingEventsRequest,
    DecisionWebhookRequest,
    EvaluationRequest,
    SubmissionRequest,
)
from priorauth.models.clinical import PayerProfile, WorkflowStatus
from priorauth.reliability.slo import compute_slo
from priorauth.rules.pcsk9 import evaluate_pcsk9_or_inclisiran
from priorauth.security.audit import log_event
from priorauth.security.auth import AuthContext, require_api_key, require_role
from priorauth.security.compliance import compliance_checklist
from priorauth.security.logging import redact_payload
from priorauth.ux.workqueue import summarize_workqueue
from priorauth.workflows.pa_packet import build_pa_packet

app = FastAPI(title="CardioAuth AI", version="0.6.0")
init_db()


@app.middleware("http")
async def request_id_middleware(request: Request, call_next):
    request.state.request_id = request.headers.get("x-request-id", str(uuid4()))
    response = await call_next(request)
    response.headers["x-request-id"] = request.state.request_id
    return response


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(status_code=exc.status_code, content={"code": "http_error", "message": str(exc.detail), "details": None, "request_id": request.state.request_id})


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(status_code=422, content={"code": "validation_error", "message": "Request validation failed", "details": exc.errors(), "request_id": request.state.request_id})


@app.get("/health", response_model=ApiResponse)
def health(request: Request) -> ApiResponse:
    return ApiResponse(request_id=request.state.request_id, data={"ok": True, "rule_version": RULE_VERSION, "product": "CardioAuth AI"})


@app.post("/v1/evaluations", response_model=ApiResponse)
def evaluate(request_body: EvaluationRequest, request: Request, auth: AuthContext = Depends(require_api_key)) -> ApiResponse:
    require_role(auth, {"admin", "ops", "clinician"})
    payer_payload = request_body.payer_profile.model_dump() if request_body.payer_profile else DEFAULT_PROFILES["demo_payer"].__dict__
    payer = PayerProfile(**payer_payload)
    patient = map_epic_fhir_payload(request_body.epic_fhir_payload)
    decision = evaluate_pcsk9_or_inclisiran(patient, request_body.drug_class.value, payer)
    case_id = str(uuid4())
    packet = build_pa_packet(patient, decision, payer, case_id)
    log_event("evaluation_created", case_id, redact_payload({"patient_id": patient.patient_id, "eligible": decision.eligible}))
    return ApiResponse(request_id=request.state.request_id, data={"rule_version": RULE_VERSION, "decision": decision.model_dump(), "pa_packet": packet, "epic_query_template": build_epic_fhir_query(patient.patient_id)})


@app.post("/v1/submissions", response_model=ApiResponse)
def create_submission(request_body: SubmissionRequest, request: Request, auth: AuthContext = Depends(require_api_key)) -> ApiResponse:
    require_role(auth, {"admin", "ops"})
    with get_conn() as conn:
        existing = conn.execute("SELECT submission_id, status FROM submissions WHERE idempotency_key=?", (request_body.idempotency_key,)).fetchone()
        if existing:
            return ApiResponse(request_id=request.state.request_id, data={"submission_id": existing["submission_id"], "status": existing["status"], "idempotent_replay": True})
        submission_id = str(uuid4())
        conn.execute("INSERT INTO submissions (submission_id, case_id, patient_id, payer_id, drug_class, status, idempotency_key) VALUES (?, ?, ?, ?, ?, ?, ?)", (submission_id, request_body.case_id, request_body.patient_id, request_body.payer_id, request_body.drug_class.value, WorkflowStatus.SUBMITTED.value, request_body.idempotency_key))
    log_event("submission_created", submission_id, redact_payload(request_body.model_dump()))
    dispatch = submit_with_retry(submission_id, request_body.case_id, request_body.payer_id, request_body.model_dump())
    return ApiResponse(request_id=request.state.request_id, data={"submission_id": submission_id, "status": WorkflowStatus.SUBMITTED.value, "transport": build_epa_submission(request_body.case_id, request_body.payer_id, request_body.model_dump()).get("transport"), "dispatch": dispatch})


@app.post("/v1/decisions/webhook", response_model=ApiResponse)
def decision_webhook(request_body: DecisionWebhookRequest, request: Request, auth: AuthContext = Depends(require_api_key)) -> ApiResponse:
    require_role(auth, {"admin", "ops"})
    with get_conn() as conn:
        row = conn.execute("SELECT submission_id FROM submissions WHERE submission_id=?", (request_body.submission_id,)).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="submission_id not found")
        conn.execute("UPDATE submissions SET status=?, approved=?, reason=? WHERE submission_id=?", (WorkflowStatus.DECISION_RECEIVED.value, int(request_body.approved), request_body.reason, request_body.submission_id))
    log_event("decision_received", request_body.submission_id, redact_payload(request_body.model_dump()))
    return ApiResponse(request_id=request.state.request_id, data={"submission_id": request_body.submission_id, "status": WorkflowStatus.DECISION_RECEIVED.value})


@app.post("/v1/appeals/draft", response_model=ApiResponse)
def draft_appeal(request_body: AppealDraftRequest, request: Request, auth: AuthContext = Depends(require_api_key)) -> ApiResponse:
    require_role(auth, {"admin", "ops", "clinician"})
    with get_conn() as conn:
        row = conn.execute("SELECT submission_id FROM submissions WHERE submission_id=?", (request_body.submission_id,)).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="submission_id not found")
        conn.execute("UPDATE submissions SET status=? WHERE submission_id=?", (WorkflowStatus.APPEAL_DRAFTED.value, request_body.submission_id))
    log_event("appeal_drafted", request_body.submission_id, redact_payload(request_body.model_dump()))
    return ApiResponse(request_id=request.state.request_id, data={"submission_id": request_body.submission_id, "status": WorkflowStatus.APPEAL_DRAFTED.value, "appeal_text": f"Please reconsider based on ASCVD/FH history and LDL trend. Denial reason: {request_body.denial_reason}."})


@app.get("/v1/workqueue", response_model=ApiResponse)
def get_workqueue(request: Request, auth: AuthContext = Depends(require_api_key)) -> ApiResponse:
    require_role(auth, {"admin", "ops", "clinician"})
    with get_conn() as conn:
        rows = [dict(r) for r in conn.execute("SELECT case_id, patient_id, payer_id, status as workflow_status FROM submissions").fetchall()]
    return ApiResponse(request_id=request.state.request_id, data={"summary": summarize_workqueue(rows), "items": rows})


@app.post("/v1/billing/events", response_model=ApiResponse)
def billing_events(request_body: BillingEventsRequest, request: Request, auth: AuthContext = Depends(require_api_key)) -> ApiResponse:
    require_role(auth, {"admin"})
    return ApiResponse(request_id=request.state.request_id, data=calculate_invoice(request_body.events))


@app.get("/v1/compliance/checklist", response_model=ApiResponse)
def compliance(request: Request, auth: AuthContext = Depends(require_api_key)) -> ApiResponse:
    require_role(auth, {"admin"})
    return ApiResponse(request_id=request.state.request_id, data=compliance_checklist())


@app.get("/v1/reliability/slo", response_model=ApiResponse)
def reliability(request: Request, total_requests: int = 1000, failed_requests: int = 0, auth: AuthContext = Depends(require_api_key)) -> ApiResponse:
    require_role(auth, {"admin", "ops"})
    return ApiResponse(request_id=request.state.request_id, data=compute_slo(total_requests, failed_requests))


@app.get("/v1/metrics/kpis", response_model=ApiResponse)
def metrics_kpis(request: Request, auth: AuthContext = Depends(require_api_key)) -> ApiResponse:
    require_role(auth, {"admin", "ops"})
    return ApiResponse(request_id=request.state.request_id, data=operational_kpis())


@app.get("/v1/maintenance/retention-plan", response_model=ApiResponse)
def maintenance_retention_plan(request: Request, auth: AuthContext = Depends(require_api_key)) -> ApiResponse:
    require_role(auth, {"admin"})
    return ApiResponse(request_id=request.state.request_id, data=retention_plan_preview())


@app.get("/v1/submissions/{submission_id}/delivery", response_model=ApiResponse)
def submission_delivery(submission_id: str, request: Request, auth: AuthContext = Depends(require_api_key)) -> ApiResponse:
    require_role(auth, {"admin", "ops"})
    return ApiResponse(request_id=request.state.request_id, data=delivery_status(submission_id))
