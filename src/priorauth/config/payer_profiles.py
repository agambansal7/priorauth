from __future__ import annotations

from priorauth.models.clinical import PayerProfile


RULE_VERSION = "2026.05.v1"

DEFAULT_PROFILES: dict[str, PayerProfile] = {
    "demo_payer": PayerProfile(
        payer_id="demo_payer",
        payer_name="Demo Health Plan",
        ldl_threshold_mg_dl=70.0,
        requires_ezetimibe_trial=True,
        required_statin_trials=1,
    ),
    "strict_payer": PayerProfile(
        payer_id="strict_payer",
        payer_name="Strict Plan",
        ldl_threshold_mg_dl=100.0,
        requires_ezetimibe_trial=True,
        required_statin_trials=2,
    ),
}
