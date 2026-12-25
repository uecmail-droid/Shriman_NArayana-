#!/usr/bin/env python3
"""
Siddha & Ayurveda Host Triguna Dynamics Validator (Gates TG-01 through TG-04)
Contract: host_triguna_state.v1 (Plug-in Module for siddha_verifier.v3.1)
Extracted from: @gemini/antigravity/scratch/exports/Independent_RD_Audit.md (Response #23 & #26)

Includes v1.0.1 patch noted in Response #26:
  - Avoids false-positive substring match of 'direct_guna_assay' against the
    required epistemic tag 'PROXY_INFERRED_NOT_DIRECT_GUNA_ASSAY'.
  - Adds a 6th self-test scenario explicitly trapping direct Guna assay claims.

Implements four deterministic verification gates:
  - Gate TG-01: Simplex Conservation & Embodied Non-Isolation Invariant
  - Gate TG-02: Slow-Baseline vs. Fast-Transient Separation Gate
  - Gate TG-03: Proxy Honesty, 3-Plane Triangulation & Counter-Metric Gate
  - Gate TG-04: Program Charter Inheritance Gate (Zero-PII, Gate 104, Gate 79)

Usage:
  python host_triguna_state_validator.py --self-test
  python host_triguna_state_validator.py --self-test --json
  python host_triguna_state_validator.py --input sample_host_triguna.json --json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
from collections.abc import Iterable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

VALIDATOR_VERSION = "1.0.2"
HOST_SCHEMA_VERSION = "host_triguna_state.v1"
COMPATIBLE_ORACLE_CONTRACT = "siddha_verifier.v3.1"
REQUIRED_EPISTEMIC_TAG = "PROXY_INFERRED_NOT_DIRECT_GUNA_ASSAY"

SIMPLEX_TOLERANCE = 1e-6
MIN_STRAND_EPSILON = 1e-6
MIN_LONGITUDINAL_DAYS = 7
MIN_DISTINCT_SAMPLING_DAYS = 3
MAX_FAST_TRANSIENT_MINUTES = 1440.0

GUNA_KEYS: tuple[str, str, str] = ("sattva", "rajas", "tamas")

# Synchronized with siddha_v6_1_unified_verifier_oracle.py
PII_KEYS: set[str] = {
    "full_name", "patient_name", "phone", "mobile", "aadhaar",
    "email", "address", "dob", "date_of_birth", "pan", "passport",
}

BANNED_NON_VEG_TERMS: tuple[str, ...] = (
    "meat", "beef", "pork", "mutton", "chicken", "poultry", "fish",
    "cod liver", "shark cartilage", "shellfish", "prawn", "shrimp", "crab",
    "bone broth", "bone marrow", "mamsa", "tallow", "lard",
    "animal gelatin", "bovine gelatin", "gelatin capsule",
    "egg white", "egg yolk", "kasturi", "deer musk", "gorochana", "animal bile",
    "slaughter", "sangu", "conch", "muthu", "pearl", "coral", "pravala", "nandukkal",
)
_BANNED_NON_VEG_RE = re.compile(
    r"(?<![A-Za-z])(?:"
    + "|".join(re.escape(t).replace(r"\ ", r"[\s_-]+") for t in BANNED_NON_VEG_TERMS)
    + r")(?:es|s)?(?![A-Za-z])",
    re.IGNORECASE,
)

FORCEFUL_YOGA_SET: set[str] = {
    "kapalabhati_forceful", "bhastrika_forceful", "kumbhaka_prolonged",
    "sirsasana", "sarvangasana", "full_inversion",
}

FORBIDDEN_DIRECT_ASSAY_TERMS: tuple[str, ...] = (
    "direct_guna_assay", "sattva_molecule", "rajas_molecule", "tamas_molecule",
    "sattva_blood_level", "rajas_blood_level", "tamas_blood_level",
    "karma_lab_assay", "karma_biomarker", "fabricated_karma",
)

OBSERVATION_PLANES: dict[str, set[str]] = {
    "autonomic_circadian": {
        "autonomic_hrv_recovery_min", "resting_hrv_ms", "circadian_caf_alignment",
        "sleep_midpoint_drift_min",
    },
    "metabolic_inflammatory": {
        "metabolic_hscrp_mg_l", "postprandial_glucose_excursion_mg_dl",
        "hba1c_pct", "fasting_insulin_uiu_ml", "il6_pg_ml",
    },
    "gut_microbiome_track_b": {
        "gut_track_b_urolithin_status", "scfa_butyrate_ratio",
        "intestinal_transit_hours", "gut_barrier_zonulin_status",
    },
    "ahara_behavioral": {
        "ahara_pathiyam_adherence_score", "behavioral_recovery_debt",
        "sleep_regularity_index", "meal_timing_consistency_score",
    },
}


def _is_finite_number(val: Any) -> bool:
    return isinstance(val, (int, float)) and not isinstance(val, bool) and math.isfinite(val)


def _canonical_sha256(payload: dict[str, Any]) -> str:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _find_pii_keys_recursive(obj: Any, prefix: str = "") -> list[str]:
    hits: list[str] = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            key_norm = str(k).strip().lower()
            path = f"{prefix}.{k}" if prefix else str(k)
            if key_norm in PII_KEYS:
                hits.append(path)
            hits.extend(_find_pii_keys_recursive(v, path))
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            hits.extend(_find_pii_keys_recursive(item, f"{prefix}[{idx}]"))
    return hits


def _iter_strings_recursive(obj: Any) -> Iterable[str]:
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield str(k)
            yield from _iter_strings_recursive(v)
    elif isinstance(obj, list):
        for item in obj:
            yield from _iter_strings_recursive(item)


# ---------------------------------------------------------------------------
# Gate TG-01: Simplex Conservation & Embodied Non-Isolation Invariant
# ---------------------------------------------------------------------------
def evaluate_gate_tg01_simplex_conservation(payload: dict[str, Any]) -> dict[str, Any]:
    vetoes: list[str] = []
    baseline = payload.get("slow_baseline_simplex")
    transient = payload.get("fast_transient_delta")

    if not isinstance(baseline, dict):
        vetoes.append("GATE_TG01_MISSING_BASELINE: 'slow_baseline_simplex' object is required.")
        return {"gate_id": "TG-01", "passed": False, "vetoes": vetoes, "instantaneous_simplex": None}

    base_vals: dict[str, float] = {}
    for k in GUNA_KEYS:
        v = baseline.get(k)
        if not _is_finite_number(v):
            vetoes.append(f"GATE_TG01_INVALID_BASELINE_VALUE: slow_baseline_simplex.{k} must be a finite number.")
        else:
            fv = float(v)
            if fv <= MIN_STRAND_EPSILON or fv >= 1.0 - MIN_STRAND_EPSILON:
                vetoes.append(
                    f"GATE_TG01_NON_ISOLATION_VETO: slow_baseline_simplex.{k}={fv} violates embodied "
                    "non-isolation invariant (all three strands must remain strictly > 0 and < 1)."
                )
            base_vals[k] = fv

    if len(base_vals) == 3:
        base_sum = sum(base_vals.values())
        if abs(base_sum - 1.0) > SIMPLEX_TOLERANCE:
            vetoes.append(
                f"GATE_TG01_SIMPLEX_SUM_VETO: slow_baseline_simplex sums to {base_sum:.8f} "
                f"(must equal 1.0 +/- {SIMPLEX_TOLERANCE})."
            )

    instantaneous: dict[str, float] | None = None
    if transient is not None:
        if not isinstance(transient, dict):
            vetoes.append("GATE_TG01_INVALID_TRANSIENT: 'fast_transient_delta' must be an object.")
        else:
            delta_vals: dict[str, float] = {}
            for k in GUNA_KEYS:
                dv = transient.get(k)
                if not _is_finite_number(dv):
                    vetoes.append(f"GATE_TG01_INVALID_DELTA: fast_transient_delta.{k} must be a finite number.")
                else:
                    delta_vals[k] = float(dv)

            if len(delta_vals) == 3:
                delta_sum = sum(delta_vals.values())
                if abs(delta_sum) > SIMPLEX_TOLERANCE:
                    vetoes.append(
                        f"GATE_TG01_DELTA_CONSERVATION_VETO: fast_transient_delta sums to {delta_sum:.8f} "
                        "(must equal 0.0 +/- 1e-6 to preserve simplex conservation)."
                    )
                if len(base_vals) == 3:
                    instantaneous = {k: round(base_vals[k] + delta_vals[k], 8) for k in GUNA_KEYS}
                    for k, iv in instantaneous.items():
                        if iv <= MIN_STRAND_EPSILON or iv >= 1.0 - MIN_STRAND_EPSILON:
                            vetoes.append(
                                f"GATE_TG01_INSTANTANEOUS_ISOLATION_VETO: g(t).{k}={iv:.6f} hits or crosses "
                                "boundary; embodied host cannot eliminate any Triguna strand."
                            )
                    inst_sum = sum(instantaneous.values())
                    if abs(inst_sum - 1.0) > SIMPLEX_TOLERANCE:
                        vetoes.append(
                            f"GATE_TG01_INSTANTANEOUS_SUM_VETO: instantaneous simplex sums to {inst_sum:.8f}."
                        )

    return {
        "gate_id": "TG-01",
        "passed": len(vetoes) == 0,
        "vetoes": vetoes,
        "instantaneous_simplex": instantaneous if instantaneous is not None else (base_vals if len(base_vals) == 3 else None),
    }


# ---------------------------------------------------------------------------
# Gate TG-02: Slow-Baseline vs. Fast-Transient Separation Gate
# ---------------------------------------------------------------------------
def evaluate_gate_tg02_baseline_transient_separation(payload: dict[str, Any]) -> dict[str, Any]:
    vetoes: list[str] = []
    advisories: list[str] = []

    transient = payload.get("fast_transient_delta") or {}
    if isinstance(transient, dict) and "sampling_window_minutes" in transient:
        win_min = transient.get("sampling_window_minutes")
        if not _is_finite_number(win_min) or float(win_min) <= 0.0 or float(win_min) > MAX_FAST_TRANSIENT_MINUTES:
            vetoes.append(
                f"GATE_TG02_TRANSIENT_WINDOW_VETO: sampling_window_minutes={win_min} must be in (0, {MAX_FAST_TRANSIENT_MINUTES}]."
            )

    longitudinal = payload.get("longitudinal_audit") or {}
    if not isinstance(longitudinal, dict):
        vetoes.append("GATE_TG02_INVALID_LONGITUDINAL_AUDIT: 'longitudinal_audit' must be an object.")
        return {"gate_id": "TG-02", "passed": False, "vetoes": vetoes, "advisories": advisories}

    update_requested = bool(longitudinal.get("domain1_prior_update_requested", False))
    window_days = longitudinal.get("longitudinal_window_days", 0)
    distinct_days = longitudinal.get("distinct_sampling_days", 0)
    proxies = payload.get("triangulated_proxies") or {}
    has_recovery_probe = bool(longitudinal.get("perturbation_recovery_measured", False)) or (
        isinstance(proxies, dict)
        and _is_finite_number(proxies.get("autonomic_hrv_recovery_min"))
        and float(proxies["autonomic_hrv_recovery_min"]) > 0.0
    )

    if update_requested:
        if not _is_finite_number(window_days) or float(window_days) < MIN_LONGITUDINAL_DAYS:
            vetoes.append(
                f"GATE_TG02_SINGLE_TIMEPOINT_PRIOR_VETO: Domain 1 prior update blocked; "
                f"longitudinal_window_days={window_days} < {MIN_LONGITUDINAL_DAYS} days."
            )
        if (
            not _is_finite_number(distinct_days)
            or float(distinct_days) != int(distinct_days)
            or int(distinct_days) < MIN_DISTINCT_SAMPLING_DAYS
        ):
            vetoes.append(
                f"GATE_TG02_INSUFFICIENT_SAMPLES_VETO: Domain 1 prior update requires >= "
                f"{MIN_DISTINCT_SAMPLING_DAYS} distinct sampling days (received {distinct_days})."
            )
        if not has_recovery_probe:
            vetoes.append(
                "GATE_TG02_MISSING_RECOVERY_PROBE_VETO: Domain 1 prior update requires at least one "
                "perturbation-recovery measurement (e.g., autonomic_hrv_recovery_min)."
            )
    else:
        if not _is_finite_number(window_days) or float(window_days) < MIN_LONGITUDINAL_DAYS:
            advisories.append(
                "GATE_TG02_READ_ONLY_SNAPSHOT: Longitudinal window < 7 days; Domain 1 host prior remains locked."
            )

    return {
        "gate_id": "TG-02",
        "passed": len(vetoes) == 0,
        "vetoes": vetoes,
        "advisories": advisories,
        "domain1_prior_update_allowed": update_requested and len(vetoes) == 0,
    }


# ---------------------------------------------------------------------------
# Gate TG-03: Proxy Honesty, 3-Plane Triangulation & Counter-Metric Gate
# ---------------------------------------------------------------------------
def evaluate_gate_tg03_proxy_honesty(payload: dict[str, Any]) -> dict[str, Any]:
    vetoes: list[str] = []

    if payload.get("epistemic_tag") != REQUIRED_EPISTEMIC_TAG:
        vetoes.append(
            f"GATE_TG03_EPISTEMIC_TAG_VETO: epistemic_tag must be '{REQUIRED_EPISTEMIC_TAG}' "
            f"(got '{payload.get('epistemic_tag')}')."
        )

    # v1.0.2 fix: strip exact REQUIRED_EPISTEMIC_TAG occurrences rather than skipping
    # only standalone matches, preventing false positives when prose quotes the tag.
    required_low = REQUIRED_EPISTEMIC_TAG.lower()
    for token in _iter_strings_recursive(payload):
        low = token.strip().lower().replace(required_low, "")
        if not low:
            continue
        for banned in FORBIDDEN_DIRECT_ASSAY_TERMS:
            if banned in low:
                vetoes.append(
                    f"GATE_TG03_DIRECT_ASSAY_CLAIM_VETO: Forbidden epistemic claim '{banned}' detected in '{token}'."
                )

    proxies = payload.get("triangulated_proxies")
    if not isinstance(proxies, dict):
        vetoes.append("GATE_TG03_MISSING_PROXIES: 'triangulated_proxies' object is required.")
        active_planes: list[str] = []
    else:
        active_planes = []
        for plane_name, plane_keys in OBSERVATION_PLANES.items():
            for key in plane_keys:
                val = proxies.get(key)
                if val is None or isinstance(val, bool):
                    continue
                if isinstance(val, str) and not val.strip():
                    continue
                if isinstance(val, float) and not math.isfinite(val):
                    continue
                active_planes.append(plane_name)
                break

        if len(active_planes) < 3:
            vetoes.append(
                f"GATE_TG03_TRIANGULATION_VETO: Only {len(active_planes)} independent observation plane(s) "
                f"populated ({active_planes}); >= 3 orthogonal planes required to prevent single-metric collapse."
            )

        if proxies.get("counter_metric_audit_passed") is not True:
            vetoes.append(
                "GATE_TG03_COUNTER_METRIC_VETO: triangulated_proxies.counter_metric_audit_passed must be true "
                "(Goodhart's Law guardrail mandatory)."
            )

    determinants = payload.get("determinant_separation")
    if not isinstance(determinants, dict):
        vetoes.append("GATE_TG03_MISSING_DETERMINANTS: 'determinant_separation' object is required.")
    else:
        if not str(determinants.get("genetic_prior_source", "")).strip():
            vetoes.append("GATE_TG03_MISSING_GENETIC_SOURCE: determinant_separation.genetic_prior_source is required.")
        if bool(determinants.get("karma_encoded_as_wetlab_biomarker", False)):
            vetoes.append(
                "GATE_TG03_KARMIC_BIOMARKER_VETO: Prior-birth karmic variance must remain an explicit latent prior "
                "and never be fabricated as a wet-lab biomarker."
            )

    return {
        "gate_id": "TG-03",
        "passed": len(vetoes) == 0,
        "vetoes": vetoes,
        "active_observation_planes": active_planes,
    }


# ---------------------------------------------------------------------------
# Gate TG-04: Program Charter Inheritance Gate (Zero-PII, Gate 104, Gate 79)
# ---------------------------------------------------------------------------
def evaluate_gate_tg04_charter_inheritance(payload: dict[str, Any]) -> dict[str, Any]:
    vetoes: list[str] = []
    alerts: list[str] = []

    charter = payload.get("safety_charter_checks")
    if not isinstance(charter, dict):
        vetoes.append("GATE_TG04_MISSING_CHARTER_BLOCK: 'safety_charter_checks' object is required.")
        charter = {}

    # 1. Recursive Zero-PII Check (Invariant 5)
    pii_hits = _find_pii_keys_recursive(payload)
    if pii_hits:
        vetoes.append(f"GATE_TG04_INVARIANT_5_ZERO_PII_VETO: Remove PII field(s): {pii_hits}")
    if charter.get("zero_pii_verified") is not True:
        vetoes.append("GATE_TG04_ZERO_PII_FLAG_VETO: safety_charter_checks.zero_pii_verified must be true.")

    # 2. Strict Lacto-Vegetarian / Zero Non-Veg Ban (Invariant 6 / Gate 104)
    if charter.get("gate104_strict_lacto_veg_verified") is not True:
        vetoes.append("GATE_TG04_GATE104_FLAG_VETO: safety_charter_checks.gate104_strict_lacto_veg_verified must be true.")

    food_fields = ("ahara_items", "anupanam_carriers", "ingredients")
    for field in food_fields:
        items = payload.get(field) or []
        if isinstance(items, list):
            for item in items:
                low = str(item).strip().lower()
                if _BANNED_NON_VEG_RE.search(low):
                    vetoes.append(
                        f"GATE_TG04_GATE104_NON_VEG_VETO: '{item}' in '{field}' violates Strict Lacto-Vegetarian Policy."
                    )

    # 3. Yoga / Pranayama Clinical Contraindication Veto (Gate 79)
    if charter.get("gate79_yoga_contraindications_cleared") is not True:
        vetoes.append(
            "GATE_TG04_GATE79_FLAG_VETO: safety_charter_checks.gate79_yoga_contraindications_cleared must be true."
        )

    yoga_list = payload.get("yoga_practices") or []
    has_red_flag_contra = bool(payload.get("yoga_clinical_contraindications_present", False))
    if isinstance(yoga_list, list):
        for practice in yoga_list:
            norm = str(practice).strip().lower()
            if norm in FORCEFUL_YOGA_SET:
                if has_red_flag_contra:
                    vetoes.append(
                        f"GATE_TG04_GATE79_YOGA_VETO: Forceful/inversion practice '{practice}' blocked under "
                        "active clinical contraindications (hypertension/glaucoma/post-op/cardiac risk)."
                    )
                else:
                    alerts.append(
                        f"GATE_TG04_GATE79_YOGA_ALERT: '{practice}' requires verified BP/ocular/cardiac screening."
                    )

    return {
        "gate_id": "TG-04",
        "passed": len(vetoes) == 0,
        "vetoes": vetoes,
        "alerts": alerts,
    }


# ---------------------------------------------------------------------------
# Master Entrypoint (Compatible with siddha_verifier.v3.1)
# ---------------------------------------------------------------------------
def verify_host_triguna_state_v1(payload: dict[str, Any]) -> dict[str, Any]:
    hard_vetoes: list[str] = []
    clinical_alerts: list[str] = []
    advisories: list[str] = []

    if not isinstance(payload, dict):
        return {
            "schema": HOST_SCHEMA_VERSION,
            "compatible_oracle_contract": COMPATIBLE_ORACLE_CONTRACT,
            "validator_version": VALIDATOR_VERSION,
            "evaluated_utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "verdict": "REJECTED_HARD_VETO",
            "all_gates_passed": False,
            "hard_veto_count": 1,
            "hard_vetoes": ["SCHEMA_ROOT_VETO: Payload must be a JSON object."],
            "clinical_alerts": [],
            "advisories": [],
        }

    if payload.get("schema_version") != HOST_SCHEMA_VERSION:
        hard_vetoes.append(
            f"SCHEMA_VERSION_VETO: Expected '{HOST_SCHEMA_VERSION}', got '{payload.get('schema_version')}'."
        )

    g1 = evaluate_gate_tg01_simplex_conservation(payload)
    g2 = evaluate_gate_tg02_baseline_transient_separation(payload)
    g3 = evaluate_gate_tg03_proxy_honesty(payload)
    g4 = evaluate_gate_tg04_charter_inheritance(payload)

    hard_vetoes.extend(g1["vetoes"])
    hard_vetoes.extend(g2["vetoes"])
    hard_vetoes.extend(g3["vetoes"])
    hard_vetoes.extend(g4["vetoes"])

    advisories.extend(g2["advisories"])
    clinical_alerts.extend(g4["alerts"])

    verdict = (
        "REJECTED_HARD_VETO"
        if hard_vetoes
        else ("YELLOW_ZONE_CO_MANAGED_ALERTS" if clinical_alerts else "CLEARED_IN_SILICO_HYPOTHESIS_ONLY")
    )

    return {
        "schema": HOST_SCHEMA_VERSION,
        "compatible_oracle_contract": COMPATIBLE_ORACLE_CONTRACT,
        "validator_version": VALIDATOR_VERSION,
        "evaluated_utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "payload_sha256": _canonical_sha256(payload),
        "verdict": verdict,
        "all_gates_passed": len(hard_vetoes) == 0,
        "hard_veto_count": len(hard_vetoes),
        "hard_vetoes": hard_vetoes,
        "clinical_alerts": clinical_alerts,
        "advisories": advisories,
        "gate_tg01_simplex": g1,
        "gate_tg02_baseline_transient": g2,
        "gate_tg03_proxy_honesty": g3,
        "gate_tg04_charter": g4,
    }


# ---------------------------------------------------------------------------
# Deterministic Self-Test Suite (6 Scenarios Covering All 4 Gates)
# ---------------------------------------------------------------------------
def _base_valid_payload() -> dict[str, Any]:
    return {
        "schema_version": HOST_SCHEMA_VERSION,
        "host_cohort_id": "ANON-COHORT-001",
        "epistemic_tag": REQUIRED_EPISTEMIC_TAG,
        "slow_baseline_simplex": {"sattva": 0.48, "rajas": 0.30, "tamas": 0.22},
        "fast_transient_delta": {
            "sattva": -0.06,
            "rajas": 0.08,
            "tamas": -0.02,
            "sampling_window_minutes": 90,
        },
        "longitudinal_audit": {
            "domain1_prior_update_requested": True,
            "longitudinal_window_days": 14,
            "distinct_sampling_days": 6,
            "perturbation_recovery_measured": True,
        },
        "triangulated_proxies": {
            "autonomic_hrv_recovery_min": 14.5,
            "circadian_caf_alignment": 1.82,
            "metabolic_hscrp_mg_l": 0.9,
            "gut_track_b_urolithin_status": "PRODUCER",
            "ahara_pathiyam_adherence_score": 0.85,
            "counter_metric_audit_passed": True,
        },
        "determinant_separation": {
            "genetic_prior_source": "Domain1_TRISUTRA_CYP_Panel",
            "latent_karmic_variance_modeled": True,
            "karma_encoded_as_wetlab_biomarker": False,
            "environmental_pathiyam_adherence_score": 0.85,
        },
        "ahara_items": ["Mulaivitta Vendhayam", "Pasu Mor", "Kundu Suraikkai"],
        "yoga_practices": ["nadi_shodhana_gentle", "shavasana"],
        "yoga_clinical_contraindications_present": False,
        "safety_charter_checks": {
            "zero_pii_verified": True,
            "gate104_strict_lacto_veg_verified": True,
            "gate79_yoga_contraindications_cleared": True,
        },
    }


def run_self_test() -> dict[str, Any]:
    # 1. Clean valid payload -> CLEARED
    r1 = verify_host_triguna_state_v1(_base_valid_payload())
    assert r1["verdict"] == "CLEARED_IN_SILICO_HYPOTHESIS_ONLY", r1
    assert r1["all_gates_passed"] is True
    assert r1["gate_tg02_baseline_transient"]["domain1_prior_update_allowed"] is True

    # 2. TG-01 failure: attempts to zero out Tamas strand via transient delta -> HARD VETO
    p2 = _base_valid_payload()
    p2["fast_transient_delta"] = {"sattva": 0.22, "rajas": 0.0, "tamas": -0.22, "sampling_window_minutes": 30}
    r2 = verify_host_triguna_state_v1(p2)
    assert r2["verdict"] == "REJECTED_HARD_VETO"
    assert not r2["gate_tg01_simplex"]["passed"]

    # 3. TG-02 failure: requests Domain 1 prior update from 1-day snapshot -> HARD VETO
    p3 = _base_valid_payload()
    p3["longitudinal_audit"] = {
        "domain1_prior_update_requested": True,
        "longitudinal_window_days": 1,
        "distinct_sampling_days": 1,
        "perturbation_recovery_measured": False,
    }
    p3["triangulated_proxies"].pop("autonomic_hrv_recovery_min")
    r3 = verify_host_triguna_state_v1(p3)
    assert r3["verdict"] == "REJECTED_HARD_VETO"
    assert not r3["gate_tg02_baseline_transient"]["passed"]

    # 4. TG-03 failure: fewer than 3 planes + fabricated karmic biomarker + missing counter-metric -> HARD VETO
    p4 = _base_valid_payload()
    p4["triangulated_proxies"] = {"metabolic_hscrp_mg_l": 1.1, "counter_metric_audit_passed": False}
    p4["determinant_separation"]["karma_encoded_as_wetlab_biomarker"] = True
    r4 = verify_host_triguna_state_v1(p4)
    assert r4["verdict"] == "REJECTED_HARD_VETO"
    assert not r4["gate_tg03_proxy_honesty"]["passed"]

    # 5. TG-04 failure: PII leak + non-veg item + contraindicated forceful yoga -> HARD VETO
    p5 = _base_valid_payload()
    p5["phone"] = "REDACTED_TEST"
    p5["ahara_items"] = ["Bone Broth"]
    p5["yoga_practices"] = ["sirsasana"]
    p5["yoga_clinical_contraindications_present"] = True
    r5 = verify_host_triguna_state_v1(p5)
    assert r5["verdict"] == "REJECTED_HARD_VETO"
    assert not r5["gate_tg04_charter"]["passed"]
    assert len(r5["gate_tg04_charter"]["vetoes"]) >= 3

    # 6. TG-03 direct assay claim trap -> HARD VETO
    p6 = _base_valid_payload()
    p6["notes"] = "Measured sattva_molecule via direct_guna_assay"
    r6 = verify_host_triguna_state_v1(p6)
    assert r6["verdict"] == "REJECTED_HARD_VETO"
    assert not r6["gate_tg03_proxy_honesty"]["passed"]

    return {
        "self_test_status": "PASS",
        "schema": HOST_SCHEMA_VERSION,
        "compatible_oracle_contract": COMPATIBLE_ORACLE_CONTRACT,
        "validator_version": VALIDATOR_VERSION,
        "gates_verified": ["TG-01", "TG-02", "TG-03", "TG-04"],
        "scenarios_verified": 6,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Host Triguna State v1 Deterministic Validator (Gates TG-01 to TG-04)")
    parser.add_argument("--self-test", action="store_true", help="Run built-in 6-scenario deterministic verification suite")
    parser.add_argument("--input", type=str, help="Path to a host_triguna_state.v1 JSON file to validate")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON output")
    args = parser.parse_args()

    if args.self_test:
        res = run_self_test()
        if args.json:
            print(json.dumps(res, indent=2))
        else:
            print(f"[PASS] {HOST_SCHEMA_VERSION} v{VALIDATOR_VERSION} ({', '.join(res['gates_verified'])}) — {res['scenarios_verified']}/6 scenarios PASSED.")
        return

    if args.input:
        data = json.loads(Path(args.input).read_text(encoding="utf-8"))
        res = verify_host_triguna_state_v1(data)
        digest = res.get("payload_sha256", "none")[:12]
        print(json.dumps(res, indent=2) if args.json else f"[{res['verdict']}] hard_vetoes={res['hard_veto_count']} sha256={digest}")
        sys.exit(0 if res["all_gates_passed"] else 1)

    parser.print_help()


if __name__ == "__main__":
    main()
