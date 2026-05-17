from __future__ import annotations

from datetime import datetime, timedelta, timezone

from priorauth.models.clinical import CaseTask, CoverageDecision, PACase, PatientEvidence, PayerProfile, WorkflowStatus


def build_pa_case(case_id: str, patient: PatientEvidence, decision: CoverageDecision, payer: PayerProfile) -> PACase:
    checklist = [CaseTask(name=item, owner_role="pharm_tech") for item in decision.missing_evidence]
    if decision.eligible:
        checklist.append(CaseTask(name="Submit ePA to payer", owner_role="pharm_tech"))
    return PACase(
        case_id=case_id,
        patient_id=patient.patient_id,
        payer_id=payer.payer_id,
        drug_class=decision.drug_class,
        status=WorkflowStatus.READY if decision.eligible else WorkflowStatus.DRAFT,
        checklist=checklist,
    )


def build_pa_packet(patient: PatientEvidence, decision: CoverageDecision, payer: PayerProfile, case_id: str) -> dict:
    due = datetime.now(timezone.utc) + timedelta(days=2)
    pa_case = build_pa_case(case_id, patient, decision, payer)
    return {
        "case_id": pa_case.case_id,
        "patient_id": pa_case.patient_id,
        "payer_id": payer.payer_id,
        "workflow_status": pa_case.status.value,
        "eligibility": decision.eligible,
        "drug_class": decision.drug_class.value,
        "clinical_rationale": decision.reasons,
        "missing_items": decision.missing_evidence,
        "due_at": due.isoformat(),
        "checklist": [{"name": c.name, "owner_role": c.owner_role, "done": c.done} for c in pa_case.checklist],
    }
