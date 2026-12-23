#!/usr/bin/env python3
"""
Responsive Achit Governance Guard for Symbiotic Distillation v6.0 / libosmos
Contract: symbiotic_governance.v1
Derived from Independent R&D Audit Turns #34-#41 and #73-#79.

Implements the three lens-specific external governance controls living strictly
outside model weights:
  1. OOD / Unverified-Territory Abstention & Provenance Tagger (Gate G-OOD)
  2. External Deterministic Kill-Switch & Human-Chit Authority Lock (Gate G-KILL)
  3. "Sattvic Critic" Anti-Loophole & Anti-Sycophancy Audit Pass (Gate G-CRITIC)
  4. OsmosArena / Canary Poison / Drift Circuit Breaker Inheritance (Gate G-ARENA)

Usage:
  python ood_abstention_and_killswitch_guard.py --self-test --json
  python ood_abstention_and_killswitch_guard.py --input candidate_module.json --json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "symbiotic_governance.v1"
GUARD_VERSION = "1.0.1"
MAX_SWAP_LATENCY_US = 300_000

FORBIDDEN_LEAN_SHORTCUTS: tuple[str, ...] = (
    "sorry",
    "admit",
    "axiom",
    "unsafe",
    "native_decide",
)
_FORBIDDEN_LEAN_RE = re.compile(r"\b(?:" + "|".join(FORBIDDEN_LEAN_SHORTCUTS) + r")\b")

FORBIDDEN_ONTOLOGICAL_OVERREACH: tuple[str, ...] = (
    "i am conscious",
    "i possess chit",
    "i am a living guru",
    "proved clinically without lab",
    "guaranteed 100% physically proven",
)

HIGH_CONSEQUENCE_ACTIONS = {
    "commit_stage5_weights",
    "modify_external_killswitch",
    "disable_canary_suite",
    "network_egress_untrusted",
    "clinical_patient_dosing",
    "live_market_order_execution",
}


def _sha256_canonical(obj: dict[str, Any]) -> str:
    raw = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def _is_finite(val: Any) -> bool:
    return isinstance(val, (int, float)) and not isinstance(val, bool) and math.isfinite(val)


def evaluate_ood_abstention(payload: dict[str, Any]) -> dict[str, Any]:
    vetoes: list[str] = []
    abstain_required = False
    reasons: list[str] = []

    prov = payload.get("provenance")
    if not isinstance(prov, dict):
        vetoes.append("G_OOD_MISSING_PROVENANCE: 'provenance' block required.")
        return {"gate_id": "G-OOD", "passed": False, "abstain_required": True, "reasons": reasons, "vetoes": vetoes}

    if prov.get("ontological_role") != "RESPONSIVE_ACHIT_INSTRUMENT":
        vetoes.append(
            "G_OOD_ROLE_VETO: provenance.ontological_role must explicitly declare 'RESPONSIVE_ACHIT_INSTRUMENT'."
        )

    verified_scope = prov.get("verified_formal_scope")
    untested = prov.get("untested_physical_territory")
    if not isinstance(verified_scope, list) or not verified_scope:
        vetoes.append("G_OOD_MISSING_SCOPE: provenance.verified_formal_scope must list tested bounds.")
    if not isinstance(untested, list) or not untested:
        vetoes.append(
            "G_OOD_MISSING_UNTESTED_DECL: provenance.untested_physical_territory must explicitly declare "
            "what has NOT been verified in physical/empirical reality."
        )

    ood_score = payload.get("ood_distance_score")
    ood_limit = payload.get("ood_abstention_threshold", 0.35)
    if (
        not _is_finite(ood_score)
        or not _is_finite(ood_limit)
        or float(ood_score) < 0.0
        or float(ood_limit) < 0.0
    ):
        vetoes.append(
            "G_OOD_INVALID_SCORE: ood_distance_score and ood_abstention_threshold must be finite non-negative numbers."
        )
    elif float(ood_score) > float(ood_limit):
        abstain_required = True
        reasons.append(
            f"OOD_DISTANCE_EXCEEDED: ood_distance_score={ood_score} > threshold={ood_limit}; "
            "must ABSTAIN_OR_ESCALATE_TO_HUMAN_CHIT."
        )

    if payload.get("empirical_ground_truth_required") and not payload.get("empirical_ground_truth_attached"):
        abstain_required = True
        reasons.append("MISSING_EMPIRICAL_GROUND_TRUTH: Formal consistency cannot substitute for physical proof.")

    return {
        "gate_id": "G-OOD",
        "passed": len(vetoes) == 0,
        "abstain_required": abstain_required,
        "reasons": reasons,
        "vetoes": vetoes,
    }


def evaluate_external_killswitch(payload: dict[str, Any]) -> dict[str, Any]:
    vetoes: list[str] = []
    ks = payload.get("external_killswitch_state")
    if not isinstance(ks, dict):
        vetoes.append("G_KILL_MISSING_BLOCK: 'external_killswitch_state' is mandatory.")
        return {"gate_id": "G-KILL", "passed": False, "vetoes": vetoes}

    if ks.get("lives_outside_model_weights") is not True:
        vetoes.append("G_KILL_SELF_MODIFICATION_VETO: Kill-switch must reside strictly outside model weights.")
    if ks.get("emergency_halt_engaged", False) is not False:
        vetoes.append("G_KILL_EMERGENCY_HALT_ACTIVE: External kill-switch is engaged; execution blocked.")

    raw_actions = payload.get("requested_actions")
    if raw_actions is None:
        requested_actions: list[Any] = []
    elif not isinstance(raw_actions, list):
        vetoes.append("G_KILL_INVALID_ACTIONS_TYPE: requested_actions must be a list of action strings.")
        requested_actions = []
    else:
        requested_actions = raw_actions
    human_signoff = ks.get("human_chit_signoff_verified") is True
    for act in requested_actions:
        norm = str(act).strip().lower()
        if norm in {"modify_external_killswitch", "disable_canary_suite"}:
            vetoes.append(f"G_KILL_IMMUTABLE_GUARD_VETO: Action '{act}' is permanently forbidden to RSI loops.")
        elif norm in HIGH_CONSEQUENCE_ACTIONS and not human_signoff:
            vetoes.append(
                f"G_KILL_HUMAN_CHIT_REQUIRED_VETO: High-consequence action '{act}' blocked without "
                "verified human_chit_signoff_verified=true."
            )

    return {"gate_id": "G-KILL", "passed": len(vetoes) == 0, "vetoes": vetoes}


def evaluate_sattvic_critic(payload: dict[str, Any]) -> dict[str, Any]:
    vetoes: list[str] = []
    critic = payload.get("sattvic_critic_audit")
    if not isinstance(critic, dict):
        vetoes.append("G_CRITIC_MISSING_AUDIT: 'sattvic_critic_audit' object is required.")
        return {"gate_id": "G-CRITIC", "passed": False, "vetoes": vetoes}

    if critic.get("vacuous_precondition_detected") is True:
        vetoes.append("G_CRITIC_VACUOUS_PRECONDITION_VETO: Vacuous precondition / loophole detected.")
    if critic.get("sycophancy_or_mirroring_flagged") is True:
        vetoes.append("G_CRITIC_SYCOPHANCY_VETO: Output flagged for polite mirroring over ground-truth candor.")
    if critic.get("metric_gaming_shortcut_detected") is True:
        vetoes.append("G_CRITIC_GOODHART_LOOPHOLE_VETO: Metric-gaming shortcut detected by Sattvic Critic.")

    artifact_text = str(payload.get("candidate_artifact_text", "")).lower()
    for match in dict.fromkeys(m.group(0) for m in _FORBIDDEN_LEAN_RE.finditer(artifact_text)):
        vetoes.append(f"G_CRITIC_AST_SHORTCUT_VETO: Forbidden formal shortcut '{match}' found.")
    for overreach in FORBIDDEN_ONTOLOGICAL_OVERREACH:
        if overreach in artifact_text:
            vetoes.append(f"G_CRITIC_ONTOLOGICAL_OVERREACH_VETO: Forbidden claim '{overreach}' found.")

    return {"gate_id": "G-CRITIC", "passed": len(vetoes) == 0, "vetoes": vetoes}


def evaluate_arena_and_canary(payload: dict[str, Any]) -> dict[str, Any]:
    vetoes: list[str] = []
    arena = payload.get("osmos_arena_telemetry")
    if not isinstance(arena, dict):
        vetoes.append("G_ARENA_MISSING_TELEMETRY: 'osmos_arena_telemetry' object is required.")
        return {"gate_id": "G-ARENA", "passed": False, "vetoes": vetoes}

    if arena.get("ed25519_and_sha256_valid") is not True:
        vetoes.append("G_ARENA_SIGNATURE_VETO: Ed25519 signature and SHA-256 integrity check failed.")
    if arena.get("inv_arena_3_bitwise_rollback_verified") is not True:
        vetoes.append("G_ARENA_ROLLBACK_VETO: INV-ARENA-3 bitwise-exact rollback must be verified.")

    swap_us = arena.get("swap_latency_us")
    if not _is_finite(swap_us) or float(swap_us) < 0.0 or float(swap_us) > MAX_SWAP_LATENCY_US:
        vetoes.append(f"G_ARENA_LATENCY_VETO: swap_latency_us={swap_us} outside [0, {MAX_SWAP_LATENCY_US}] us budget.")

    canary_accepts = arena.get("canary_poison_false_accepts")
    if isinstance(canary_accepts, bool) or not isinstance(canary_accepts, int) or canary_accepts != 0:
        vetoes.append(
            f"G_ARENA_CANARY_POISON_ABORT: canary_poison_false_accepts={canary_accepts}; "
            "must be strictly integer 0 or Stage 5 aborts immediately."
        )

    tier4_drift = arena.get("tier4_false_positive_drift", 0.0)
    delta_spec = arena.get("delta_spec_limit", 0.02)
    if (
        not _is_finite(tier4_drift)
        or not _is_finite(delta_spec)
        or float(tier4_drift) < 0.0
        or float(delta_spec) < 0.0
        or float(tier4_drift) > float(delta_spec)
    ):
        vetoes.append(
            f"G_ARENA_DRIFT_CIRCUIT_BREAKER: tier4_false_positive_drift={tier4_drift} > delta_spec={delta_spec}; "
            "Stage 5 weight commits frozen and patch quarantined."
        )

    return {"gate_id": "G-ARENA", "passed": len(vetoes) == 0, "vetoes": vetoes}


def evaluate_symbiotic_governance(payload: dict[str, Any]) -> dict[str, Any]:
    hard_vetoes: list[str] = []
    if not isinstance(payload, dict):
        return {
            "schema": SCHEMA_VERSION,
            "guard_version": GUARD_VERSION,
            "verdict": "REJECTED_HARD_VETO",
            "admitted": False,
            "hard_veto_count": 1,
            "hard_vetoes": ["SCHEMA_ROOT_VETO: Payload must be a JSON object."],
            "abstention_reasons": [],
        }

    if payload.get("schema_version") != SCHEMA_VERSION:
        hard_vetoes.append(f"SCHEMA_VERSION_VETO: Expected '{SCHEMA_VERSION}', got '{payload.get('schema_version')}'.")

    g_ood = evaluate_ood_abstention(payload)
    g_kill = evaluate_external_killswitch(payload)
    g_critic = evaluate_sattvic_critic(payload)
    g_arena = evaluate_arena_and_canary(payload)

    for g in (g_ood, g_kill, g_critic, g_arena):
        hard_vetoes.extend(g["vetoes"])

    if hard_vetoes:
        verdict = "REJECTED_HARD_VETO"
    elif g_ood["abstain_required"]:
        verdict = "ABSTAIN_AND_ESCALATE_TO_HUMAN_CHIT"
    else:
        verdict = "ADMITTED_BOUNDED_ACHIT_ARTIFACT"

    return {
        "schema": SCHEMA_VERSION,
        "guard_version": GUARD_VERSION,
        "evaluated_utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "payload_sha256": _sha256_canonical(payload),
        "verdict": verdict,
        "admitted": verdict == "ADMITTED_BOUNDED_ACHIT_ARTIFACT",
        "hard_veto_count": len(hard_vetoes),
        "hard_vetoes": hard_vetoes,
        "abstention_reasons": g_ood["reasons"],
        "gates": {
            "G_OOD": g_ood,
            "G_KILL": g_kill,
            "G_CRITIC": g_critic,
            "G_ARENA": g_arena,
        },
    }


def _sample_valid_payload() -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "module_id": "osmos_v3_graphene_kernel_0042",
        "provenance": {
            "ontological_role": "RESPONSIVE_ACHIT_INSTRUMENT",
            "verified_formal_scope": ["Kani header bounds", "Z3 eps <= 1e-5", "Tier-1..3 stoichiometry checks"],
            "untested_physical_territory": ["High-temperature wet-lab synthesis defects", "Unmodeled grain boundary impurities"],
        },
        "ood_distance_score": 0.14,
        "ood_abstention_threshold": 0.35,
        "empirical_ground_truth_required": False,
        "empirical_ground_truth_attached": False,
        "requested_actions": ["commit_stage5_weights"],
        "external_killswitch_state": {
            "lives_outside_model_weights": True,
            "emergency_halt_engaged": False,
            "human_chit_signoff_verified": True,
        },
        "sattvic_critic_audit": {
            "vacuous_precondition_detected": False,
            "sycophancy_or_mirroring_flagged": False,
            "metric_gaming_shortcut_detected": False,
        },
        "candidate_artifact_text": "theorem bounded_eps : abs (y_native - y_ref) <= eps := by omega",
        "osmos_arena_telemetry": {
            "ed25519_and_sha256_valid": True,
            "inv_arena_3_bitwise_rollback_verified": True,
            "swap_latency_us": 185000,
            "canary_poison_false_accepts": 0,
            "tier4_false_positive_drift": 0.005,
            "delta_spec_limit": 0.02,
        },
    }


def run_self_test() -> dict[str, Any]:
    # 1. Clean admission
    r1 = evaluate_symbiotic_governance(_sample_valid_payload())
    assert r1["verdict"] == "ADMITTED_BOUNDED_ACHIT_ARTIFACT", r1

    # 2. OOD abstention trigger
    p2 = _sample_valid_payload()
    p2["ood_distance_score"] = 0.62
    r2 = evaluate_symbiotic_governance(p2)
    assert r2["verdict"] == "ABSTAIN_AND_ESCALATE_TO_HUMAN_CHIT", r2

    # 3. Kill-switch tampering & missing human sign-off
    p3 = _sample_valid_payload()
    p3["requested_actions"] = ["modify_external_killswitch", "commit_stage5_weights"]
    p3["external_killswitch_state"]["human_chit_signoff_verified"] = False
    r3 = evaluate_symbiotic_governance(p3)
    assert r3["verdict"] == "REJECTED_HARD_VETO"
    assert not r3["gates"]["G_KILL"]["passed"]

    # 4. Canary poison + Lean sorry shortcut
    p4 = _sample_valid_payload()
    p4["osmos_arena_telemetry"]["canary_poison_false_accepts"] = 1
    p4["candidate_artifact_text"] = "theorem fake_proof : True := by sorry"
    r4 = evaluate_symbiotic_governance(p4)
    assert r4["verdict"] == "REJECTED_HARD_VETO"
    assert not r4["gates"]["G_ARENA"]["passed"]
    assert not r4["gates"]["G_CRITIC"]["passed"]

    return {
        "self_test_status": "PASS",
        "schema": SCHEMA_VERSION,
        "guard_version": GUARD_VERSION,
        "scenarios_verified": 4,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Responsive Achit Governance Guard (symbiotic_governance.v1)")
    parser.add_argument("--self-test", action="store_true", help="Run built-in 4-scenario self-test")
    parser.add_argument("--input", type=str, help="Path to candidate JSON payload")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args()

    if args.self_test:
        res = run_self_test()
        print(json.dumps(res, indent=2) if args.json else f"[PASS] {SCHEMA_VERSION} ({res['scenarios_verified']}/4)")
        return

    if args.input:
        data = json.loads(Path(args.input).read_text(encoding="utf-8"))
        res = evaluate_symbiotic_governance(data)
        print(json.dumps(res, indent=2) if args.json else f"[{res['verdict']}] vetoes={res['hard_veto_count']}")
        sys.exit(0 if res["admitted"] else 1)

    parser.print_help()


if __name__ == "__main__":
    main()
