from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from enum import Enum
from typing import Any


class DrugClass(str, Enum):
    PCSK9_MAB = "pcsk9_mab"
    INCLISIRAN = "inclisiran"


class WorkflowStatus(str, Enum):
    DRAFT = "draft"
    READY = "ready"
    SUBMITTED = "submitted"
    DECISION_RECEIVED = "decision_received"
    APPEAL_DRAFTED = "appeal_drafted"


@dataclass
class LabResult:
    loinc: str
    name: str
    value: float
    unit: str
    observed_on: date


@dataclass
class MedicationTrial:
    name: str
    rxnorm_code: str | None = None
    started_on: date | None = None
    stopped_on: date | None = None
    outcome: str | None = None
    intolerance_documented: bool = False


@dataclass
class PatientEvidence:
    patient_id: str
    diagnoses: list[str] = field(default_factory=list)
    labs: list[LabResult] = field(default_factory=list)
    med_trials: list[MedicationTrial] = field(default_factory=list)


@dataclass
class CoverageDecision:
    eligible: bool
    drug_class: DrugClass
    reasons: list[str] = field(default_factory=list)
    missing_evidence: list[str] = field(default_factory=list)

    def model_dump(self) -> dict[str, Any]:
        return {
            "eligible": self.eligible,
            "drug_class": self.drug_class.value,
            "reasons": self.reasons,
            "missing_evidence": self.missing_evidence,
        }


@dataclass
class PayerProfile:
    payer_id: str
    payer_name: str
    ldl_threshold_mg_dl: float = 70.0
    requires_ezetimibe_trial: bool = True
    required_statin_trials: int = 1


@dataclass
class CaseTask:
    name: str
    owner_role: str
    done: bool = False


@dataclass
class PACase:
    case_id: str
    patient_id: str
    payer_id: str
    drug_class: DrugClass
    status: WorkflowStatus
    checklist: list[CaseTask] = field(default_factory=list)


@dataclass
class RuleVersion:
    version: str
    payer_id: str
