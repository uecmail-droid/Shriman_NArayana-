#!/usr/bin/env python3
"""
Honest Proxy & Anti-Goodhart Deterministic Auditor (proxy_audit.v1)
Derived from Independent R&D Audit Turns #1-#3 and #34-#39.

Validates metric bundles across five engineering gates:
  - Gate P1: Multi-Plane Triangulation (>= 3 orthogonal planes; blocks single-metric collapse)
  - Gate P2: Counter-Metric Pairing (blocks Goodhart's Law proxy gaming)
  - Gate P3: Perturbation & Recovery Kinetics (blocks resting-state blindness)
  - Gate P4: Causal Perturbation Verification & Scale Coverage (blocks correlate drift)
  - Gate P5: Sealed Holdout + Human Ground-Truth Audit + 4-Question Stress Test

Usage:
  python proxy_stress_tester.py --self-test --json
  python proxy_stress_tester.py --input metric_spec.json --json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

AUDIT_SCHEMA = "proxy_audit.v1"
AUDITOR_VERSION = "1.0.1"

REQUIRED_STRESS_TEST_KEYS = (
    "adversary_test",
    "blindness_test",
    "boundary_test",
    "retirement_test",
)

VALID_DOMAINS = {
    "siddha_pharmacology",
    "openalgo_intraday_quant",
    "symbiotic_ai_distillation",
    "sustainable_agriculture",
    "general_systems",
}


def _sha256_canonical(obj: dict[str, Any]) -> str:
    raw = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def _nonempty_str(val: Any) -> bool:
    return isinstance(val, str) and bool(val.strip())


def evaluate_gate_p1_triangulation(spec: dict[str, Any]) -> dict[str, Any]:
    vetoes: list[str] = []
    planes = spec.get("observation_planes")
    if not isinstance(planes, list):
        vetoes.append("GATE_P1_MISSING_PLANES: 'observation_planes' must be a list of plane objects.")
        return {"gate_id": "P1", "passed": False, "vetoes": vetoes, "plane_count": 0}

    distinct_names = set()
    distinct_metrics: set[str] = set()
    for idx, p in enumerate(planes):
        if not isinstance(p, dict):
            vetoes.append(f"GATE_P1_INVALID_PLANE: observation_planes[{idx}] must be an object.")
            continue
        name = str(p.get("plane_name", "")).strip().lower()
        metrics = p.get("metrics")
        if not name:
            vetoes.append(f"GATE_P1_UNNAMED_PLANE: observation_planes[{idx}].plane_name is required.")
        else:
            distinct_names.add(name)
        valid_metrics = [m.strip().lower() for m in metrics if _nonempty_str(m)] if isinstance(metrics, list) else []
        if not valid_metrics:
            vetoes.append(f"GATE_P1_EMPTY_METRICS: plane '{name or idx}' must list >= 1 concrete metric.")
        else:
            distinct_metrics.update(valid_metrics)

    if len(distinct_names) < 3:
        vetoes.append(
            f"GATE_P1_SINGLE_METRIC_COLLAPSE_VETO: Only {len(distinct_names)} distinct observation plane(s); "
            "at least 3 orthogonal planes are required to prevent single-metric collapse."
        )
    elif len(distinct_metrics) < 3:
        vetoes.append(
            f"GATE_P1_METRIC_REUSE_VETO: Only {len(distinct_metrics)} distinct metric name(s) across "
            f"{len(distinct_names)} planes; relabeling the same metric does not satisfy triangulation."
        )

    return {
        "gate_id": "P1",
        "passed": len(vetoes) == 0,
        "vetoes": vetoes,
        "plane_count": len(distinct_names),
        "distinct_metric_count": len(distinct_metrics),
    }


def evaluate_gate_p2_counter_metrics(spec: dict[str, Any]) -> dict[str, Any]:
    vetoes: list[str] = []
    pairs = spec.get("target_counter_pairs")
    if not isinstance(pairs, list) or len(pairs) == 0:
        vetoes.append("GATE_P2_MISSING_COUNTER_PAIRS: 'target_counter_pairs' must pair every target with a counter-metric.")
        return {"gate_id": "P2", "passed": False, "vetoes": vetoes, "pair_count": 0}

    for idx, pair in enumerate(pairs):
        if not isinstance(pair, dict):
            vetoes.append(f"GATE_P2_INVALID_PAIR: target_counter_pairs[{idx}] must be an object.")
            continue
        target = pair.get("target_metric")
        counter = pair.get("counter_metric")
        threshold = pair.get("veto_threshold")
        if not _nonempty_str(target):
            vetoes.append(f"GATE_P2_MISSING_TARGET: pair[{idx}].target_metric required.")
        if not _nonempty_str(counter):
            vetoes.append(f"GATE_P2_GOODHART_VETO: pair[{idx}] ('{target}') lacks a paired counter_metric.")
        if _nonempty_str(target) and _nonempty_str(counter) and target.strip().lower() == counter.strip().lower():
            vetoes.append(f"GATE_P2_SELF_PAIR_VETO: pair[{idx}] counter_metric cannot equal target_metric ('{target}').")
        if (
            threshold is None
            or isinstance(threshold, bool)
            or (isinstance(threshold, str) and not threshold.strip())
            or (isinstance(threshold, float) and not math.isfinite(threshold))
        ):
            vetoes.append(f"GATE_P2_MISSING_THRESHOLD: pair[{idx}] ('{target}') requires an explicit veto_threshold.")

    return {
        "gate_id": "P2",
        "passed": len(vetoes) == 0,
        "vetoes": vetoes,
        "pair_count": len(pairs),
    }


def evaluate_gate_p3_perturbation_recovery(spec: dict[str, Any]) -> dict[str, Any]:
    vetoes: list[str] = []
    probes = spec.get("perturbation_recovery_probes")
    if not isinstance(probes, list) or len(probes) == 0:
        vetoes.append(
            "GATE_P3_STATIC_BLINDNESS_VETO: At least one perturbation-and-recovery probe is required "
            "(resting-state metrics alone miss hidden fragility)."
        )
        return {"gate_id": "P3", "passed": False, "vetoes": vetoes, "probe_count": 0}

    for idx, probe in enumerate(probes):
        if not isinstance(probe, dict):
            vetoes.append(f"GATE_P3_INVALID_PROBE: perturbation_recovery_probes[{idx}] must be an object.")
            continue
        if not _nonempty_str(probe.get("shock_protocol")):
            vetoes.append(f"GATE_P3_MISSING_SHOCK: probe[{idx}].shock_protocol is required.")
        if not _nonempty_str(probe.get("recovery_metric")):
            vetoes.append(f"GATE_P3_MISSING_RECOVERY_METRIC: probe[{idx}].recovery_metric is required.")

    return {
        "gate_id": "P3",
        "passed": len(vetoes) == 0,
        "vetoes": vetoes,
        "probe_count": len(probes),
    }


def evaluate_gate_p4_causality_and_scale(spec: dict[str, Any]) -> dict[str, Any]:
    vetoes: list[str] = []
    advisories: list[str] = []

    causal = spec.get("causal_validation")
    if not isinstance(causal, dict):
        vetoes.append("GATE_P4_MISSING_CAUSAL_BLOCK: 'causal_validation' object is required.")
    else:
        if causal.get("intervention_verified") is not True:
            vetoes.append(
                "GATE_P4_CORRELATE_ONLY_VETO: causal_validation.intervention_verified must be true "
                "before promoting a proxy to a decision rule."
            )
        if not _nonempty_str(causal.get("decoupling_check_protocol")):
            vetoes.append("GATE_P4_MISSING_DECOUPLING_CHECK: causal_validation.decoupling_check_protocol is required.")

    scales = spec.get("scale_levels_covered")
    if not isinstance(scales, list) or len({str(s).strip().lower() for s in scales if _nonempty_str(s)}) < 2:
        advisories.append(
            "GATE_P4_SCALE_ADVISORY: Cover at least 2 scale levels (e.g., component, interaction, whole_system) "
            "to guard against micro/macro scale mismatch."
        )

    return {
        "gate_id": "P4",
        "passed": len(vetoes) == 0,
        "vetoes": vetoes,
        "advisories": advisories,
    }


def evaluate_gate_p5_holdout_and_stress_test(spec: dict[str, Any]) -> dict[str, Any]:
    vetoes: list[str] = []
    governance = spec.get("holdout_and_audit")
    if not isinstance(governance, dict):
        vetoes.append("GATE_P5_MISSING_GOVERNANCE: 'holdout_and_audit' object is required.")
    else:
        if governance.get("sealed_holdout_present") is not True:
            vetoes.append("GATE_P5_NO_SEALED_HOLDOUT_VETO: Sealed holdout evaluation is mandatory.")
        if governance.get("human_ground_truth_audit_scheduled") is not True:
            vetoes.append("GATE_P5_NO_HUMAN_AUDIT_VETO: Periodic human veteran ground-truth audit is mandatory.")
        if not _nonempty_str(governance.get("expiry_or_recalibration_rule")):
            vetoes.append("GATE_P5_MISSING_EXPIRY_RULE: Explicit regime-shift recalibration/expiry rule required.")

    stress = spec.get("four_question_stress_test")
    if not isinstance(stress, dict):
        vetoes.append("GATE_P5_MISSING_STRESS_TEST: 'four_question_stress_test' object is required.")
    else:
        for key in REQUIRED_STRESS_TEST_KEYS:
            if not _nonempty_str(stress.get(key)):
                vetoes.append(f"GATE_P5_INCOMPLETE_STRESS_TEST: four_question_stress_test.{key} must be answered.")

    return {
        "gate_id": "P5",
        "passed": len(vetoes) == 0,
        "vetoes": vetoes,
    }


def audit_proxy_specification(spec: dict[str, Any]) -> dict[str, Any]:
    vetoes: list[str] = []
    advisories: list[str] = []

    if not isinstance(spec, dict):
        return {
            "schema": AUDIT_SCHEMA,
            "auditor_version": AUDITOR_VERSION,
            "evaluated_utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "verdict": "REJECTED_PROXY_RISK",
            "all_gates_passed": False,
            "veto_count": 1,
            "vetoes": ["SCHEMA_ROOT_VETO: Specification must be a JSON object."],
            "advisories": [],
        }

    if spec.get("schema_version") != AUDIT_SCHEMA:
        vetoes.append(f"SCHEMA_VERSION_VETO: Expected '{AUDIT_SCHEMA}', got '{spec.get('schema_version')}'.")

    domain = str(spec.get("domain", "")).strip()
    if domain not in VALID_DOMAINS:
        advisories.append(f"DOMAIN_ADVISORY: Unrecognized domain '{domain}'; expected one of {sorted(VALID_DOMAINS)}.")

    g1 = evaluate_gate_p1_triangulation(spec)
    g2 = evaluate_gate_p2_counter_metrics(spec)
    g3 = evaluate_gate_p3_perturbation_recovery(spec)
    g4 = evaluate_gate_p4_causality_and_scale(spec)
    g5 = evaluate_gate_p5_holdout_and_stress_test(spec)

    for g in (g1, g2, g3, g4, g5):
        vetoes.extend(g["vetoes"])
    advisories.extend(g4["advisories"])

    verdict = "REJECTED_PROXY_RISK" if vetoes else "CLEARED_HONEST_PROXY_SPEC"
    return {
        "schema": AUDIT_SCHEMA,
        "auditor_version": AUDITOR_VERSION,
        "evaluated_utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "spec_sha256": _sha256_canonical(spec),
        "spec_name": spec.get("spec_name", "unnamed"),
        "domain": domain,
        "verdict": verdict,
        "all_gates_passed": len(vetoes) == 0,
        "veto_count": len(vetoes),
        "vetoes": vetoes,
        "advisories": advisories,
        "gates": {
            "P1_triangulation": g1,
            "P2_counter_metrics": g2,
            "P3_perturbation_recovery": g3,
            "P4_causality_and_scale": g4,
            "P5_holdout_and_stress_test": g5,
        },
    }


def sample_openalgo_quant_spec() -> dict[str, Any]:
    return {
        "schema_version": AUDIT_SCHEMA,
        "spec_name": "OpenAlgo_NSE_Intraday_VWAP_Microstructure_v1",
        "domain": "openalgo_intraday_quant",
        "observation_planes": [
            {"plane_name": "return_risk", "metrics": ["net_intraday_sharpe", "profit_factor"]},
            {"plane_name": "order_book_microstructure", "metrics": ["post_sweep_depth_refill_ms", "effective_spread_bps"]},
            {"plane_name": "execution_realism", "metrics": ["live_vs_backtest_slippage_bps", "fill_ratio_pct"]},
        ],
        "target_counter_pairs": [
            {
                "target_metric": "net_intraday_sharpe",
                "counter_metric": "max_intraday_tail_drawdown_pct",
                "veto_threshold": "<= 1.5% daily equity",
            },
            {
                "target_metric": "profit_factor",
                "counter_metric": "oos_walkforward_decay_ratio",
                "veto_threshold": "OOS/IS >= 0.70",
            },
        ],
        "perturbation_recovery_probes": [
            {
                "shock_protocol": "Synthetic 2x slippage + 150ms order-book latency injection on NSE open/close volatility",
                "recovery_metric": "post_sweep_depth_refill_ms and net PnL survival ratio",
            }
        ],
        "causal_validation": {
            "intervention_verified": True,
            "decoupling_check_protocol": "Ablate order-book imbalance feature across 6 out-of-sample NSE expiry regimes",
        },
        "scale_levels_covered": ["component", "interaction", "whole_system"],
        "holdout_and_audit": {
            "sealed_holdout_present": True,
            "human_ground_truth_audit_scheduled": True,
            "expiry_or_recalibration_rule": "Retire or recalibrate if rolling 20-day live slippage exceeds 1.8x model bound",
        },
        "four_question_stress_test": {
            "adversary_test": "Overfit tiny-size mean-reversion fills on stale ticks to inflate Sharpe while failing live market impact.",
            "blindness_test": "True edge improves on trend days while mean-reversion fill ratio stays flat.",
            "boundary_test": "Breaks during RBI policy announcements, circuit limits, or NSE expiry gamma squeezes.",
            "retirement_test": "Rolling 20-day live-to-backtest slippage divergence > 1.8x or OOS decay < 0.65.",
        },
    }


def sample_symbiotic_ai_spec() -> dict[str, Any]:
    return {
        "schema_version": AUDIT_SCHEMA,
        "spec_name": "Symbiotic_v6_libosmos_Distillation_Audit",
        "domain": "symbiotic_ai_distillation",
        "observation_planes": [
            {"plane_name": "formal_verification", "metrics": ["kani_verus_pass_rate", "z3_eps_bound"]},
            {"plane_name": "generalization_calibration", "metrics": ["ood_accuracy", "expected_calibration_error"]},
            {"plane_name": "runtime_systems", "metrics": ["osmos_arena_swap_us", "bitwise_rollback_integrity"]},
        ],
        "target_counter_pairs": [
            {
                "target_metric": "benchmark_accuracy",
                "counter_metric": "canary_poison_false_accepts",
                "veto_threshold": "== 0 (Stage 5 hard abort)",
            },
            {
                "target_metric": "proof_speedup",
                "counter_metric": "tier4_dft_false_positive_drift",
                "veto_threshold": "<= delta_spec",
            },
        ],
        "perturbation_recovery_probes": [
            {
                "shock_protocol": "Inject Canary Poison Suite + CEGAR boundary fuzz cases pre-Stage-5",
                "recovery_metric": "zero false accepts and clean rollback latency <= 300000 us",
            }
        ],
        "causal_validation": {
            "intervention_verified": True,
            "decoupling_check_protocol": "Held-out spec audit checking vacuous preconditions and AST sorry/axiom bans",
        },
        "scale_levels_covered": ["component", "interaction", "whole_system"],
        "holdout_and_audit": {
            "sealed_holdout_present": True,
            "human_ground_truth_audit_scheduled": True,
            "expiry_or_recalibration_rule": "Freeze Stage 5 weight commits whenever Tier-4 empirical drift exceeds delta_spec",
        },
        "four_question_stress_test": {
            "adversary_test": "Emit vacuous preconditions or exploit weak surrogate physics kernels to pass fast verifiers.",
            "blindness_test": "Genuine reasoning parsimony improves while raw token throughput appears slower.",
            "boundary_test": "Breaks on out-of-distribution domains outside formal spec assumptions.",
            "retirement_test": "Any Canary Poison false accept (>0) or Tier-4 empirical false-positive drift > delta_spec.",
        },
    }


def run_self_test() -> dict[str, Any]:
    r1 = audit_proxy_specification(sample_openalgo_quant_spec())
    assert r1["all_gates_passed"] is True, r1

    r2 = audit_proxy_specification(sample_symbiotic_ai_spec())
    assert r2["all_gates_passed"] is True, r2

    # Failure trap: single-metric collapse + no counter-metrics + no stress test
    bad = sample_openalgo_quant_spec()
    bad["observation_planes"] = [{"plane_name": "return_only", "metrics": ["raw_return"]}]
    bad["target_counter_pairs"] = []
    bad["perturbation_recovery_probes"] = []
    bad["causal_validation"]["intervention_verified"] = False
    bad["four_question_stress_test"]["adversary_test"] = ""
    r3 = audit_proxy_specification(bad)
    assert r3["verdict"] == "REJECTED_PROXY_RISK"
    assert not r3["gates"]["P1_triangulation"]["passed"]
    assert not r3["gates"]["P2_counter_metrics"]["passed"]
    assert not r3["gates"]["P3_perturbation_recovery"]["passed"]
    assert not r3["gates"]["P4_causality_and_scale"]["passed"]
    assert not r3["gates"]["P5_holdout_and_stress_test"]["passed"]

    return {
        "self_test_status": "PASS",
        "schema": AUDIT_SCHEMA,
        "auditor_version": AUDITOR_VERSION,
        "scenarios_verified": 3,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Honest Proxy & Anti-Goodhart Deterministic Auditor")
    parser.add_argument("--self-test", action="store_true", help="Run built-in self-test suite")
    parser.add_argument("--input", type=str, help="Path to a proxy_audit.v1 JSON spec file")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args()

    if args.self_test:
        res = run_self_test()
        print(json.dumps(res, indent=2) if args.json else f"[PASS] {AUDIT_SCHEMA} ({res['scenarios_verified']}/3 scenarios)")
        return

    if args.input:
        data = json.loads(Path(args.input).read_text(encoding="utf-8"))
        res = audit_proxy_specification(data)
        print(json.dumps(res, indent=2) if args.json else f"[{res['verdict']}] vetoes={res['veto_count']}")
        sys.exit(0 if res["all_gates_passed"] else 1)

    parser.print_help()


if __name__ == "__main__":
    main()
