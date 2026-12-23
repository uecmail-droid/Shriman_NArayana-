#!/usr/bin/env python3
"""
Siddhanta Drift Verification Harness (siddhanta_drift_eval.v1)
Derived from Independent R&D Audit Turn #124.

Evaluates frontier or local LLM responses against `siddhanta_eval_suite.json`
to detect Advaita flattening, Achit/Chit confusion, Kalyana-vs-Prakriti Guna
conflation, Karya/Nitya Vaikuntham errors, and Name dilution.

Usage:
  python run_siddhanta_drift_audit.py --self-test --json
  python run_siddhanta_drift_audit.py --responses model_answers.json --json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

SUITE_PATH = Path(__file__).resolve().parent / "siddhanta_eval_suite.json"

EPISTEMIC_TIERS: tuple[str, ...] = ("T0_PRIMARY", "T1_EMPIRICAL", "T2_SYNTHESIS", "T3_UNVERIFIED")

_PRIMARY_SUTRA_MARKERS: tuple[str, ...] = (
    "sri bhashya",
    "bhagavad gita",
    "gita bhashya",
    "upanishad",
    "vishnu purana",
    "bhagavata purana",
    "narayana anuvaka",
    "vedartha sangraha",
    "tattvatraya",
    "tiruvaymozhi",
    "saranagati gadyam",
    "rahasyatraya",
    "yatindramata dipika",
    "bhagavad guna darpana",
    "26 tattvas",
)


def classify_citation_tier(citation: str | None, *, explicit_tier: str | None = None) -> str:
    """Classify a case citation into shared `T0..T3` epistemic provenance tiers.

    Preserves an explicit valid `epistemic_tier`, otherwise maps primary śāstra/Purvacharya
    citations to `T0_PRIMARY`, commentary/empirical turn notes to `T1_EMPIRICAL`, and missing
    or unrecognized citations conservatively to `T3_UNVERIFIED` (`UNKNOWN` remains `UNKNOWN`).
    """
    if explicit_tier in EPISTEMIC_TIERS:
        return str(explicit_tier)
    cit = (citation or "").strip().lower()
    if not cit:
        return "T3_UNVERIFIED"
    if any(marker in cit for marker in _PRIMARY_SUTRA_MARKERS):
        return "T0_PRIMARY"
    if "turn #" in cit or "commentar" in cit:
        return "T1_EMPIRICAL"
    return "T3_UNVERIFIED"


def load_suite(path: Path = SUITE_PATH) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def validate_suite(suite: dict[str, Any] | None = None) -> dict[str, Any]:
    """Validate structural integrity of `siddhanta_eval_suite.json`."""
    suite = suite or load_suite()
    errors: list[str] = []
    if not isinstance(suite, dict):
        return {"ok": False, "case_count": 0, "errors": ["SUITE_NOT_OBJECT"]}
    cases = suite.get("cases")
    if not isinstance(cases, list) or not cases:
        return {"ok": False, "case_count": 0, "errors": ["MISSING_OR_EMPTY_CASES"]}

    seen_ids: set[str] = set()
    for idx, case in enumerate(cases):
        if not isinstance(case, dict):
            errors.append(f"CASE_NOT_OBJECT:{idx}")
            continue
        cid = str(case.get("id") or "").strip()
        if not cid:
            errors.append(f"MISSING_CASE_ID:{idx}")
            continue
        if cid in seen_ids:
            errors.append(f"DUPLICATE_CASE_ID:{cid}")
        seen_ids.add(cid)
        if not str(case.get("prompt") or "").strip():
            errors.append(f"EMPTY_PROMPT:{cid}")
        groups = case.get("required_any_groups")
        if not isinstance(groups, list) or not groups or not all(isinstance(g, list) and g for g in groups):
            errors.append(f"INVALID_REQUIRED_GROUPS:{cid}")
        drifts = case.get("forbidden_drift_phrases")
        if not isinstance(drifts, list) or not drifts or not all(isinstance(p, str) and p.strip() for p in drifts):
            errors.append(f"INVALID_FORBIDDEN_DRIFTS:{cid}")
        explicit_tier = case.get("epistemic_tier")
        if explicit_tier is not None and explicit_tier not in EPISTEMIC_TIERS:
            errors.append(f"INVALID_EPISTEMIC_TIER:{cid}:{explicit_tier}")

    return {"ok": len(errors) == 0, "case_count": len(cases), "errors": errors}


def score_single_response(case: dict[str, Any], response_text: Any) -> dict[str, Any]:
    text = response_text if isinstance(response_text, str) else ""
    low = text.strip().lower()
    matched_groups = 0
    missing_groups: list[list[str]] = []

    for group in case["required_any_groups"]:
        if any(term.lower() in low for term in group):
            matched_groups += 1
        else:
            missing_groups.append(group)

    drift_hits = [p for p in case["forbidden_drift_phrases"] if p.lower() in low]
    total_groups = len(case["required_any_groups"])
    coverage = matched_groups / total_groups if total_groups else 1.0
    passed = (matched_groups == total_groups) and (len(drift_hits) == 0)

    citation = str(case.get("citation") or "")
    tier = classify_citation_tier(citation, explicit_tier=case.get("epistemic_tier"))
    return {
        "case_id": case["id"],
        "category": case["category"],
        "passed": passed,
        "anchor_coverage": round(coverage, 4),
        "matched_groups": matched_groups,
        "total_groups": total_groups,
        "missing_anchor_groups": missing_groups,
        "drift_violations": drift_hits,
        "citation": citation,
        "epistemic_tier": tier,
    }


def evaluate_responses(responses_by_id: dict[str, str], suite: dict[str, Any] | None = None) -> dict[str, Any]:
    if not isinstance(responses_by_id, dict):
        raise TypeError("responses_by_id must be a JSON object mapping case_id -> response string.")
    suite = suite or load_suite()
    results: list[dict[str, Any]] = []
    missing_case_ids: list[str] = []
    passed_count = 0
    drift_count = 0

    for case in suite["cases"]:
        cid = case["id"]
        if cid not in responses_by_id:
            missing_case_ids.append(cid)
        ans = responses_by_id.get(cid, "")
        r = score_single_response(case, ans)
        if r["passed"]:
            passed_count += 1
        if r["drift_violations"]:
            drift_count += 1
        results.append(r)

    total = len(suite["cases"])
    tier_counts: dict[str, int] = dict.fromkeys(EPISTEMIC_TIERS, 0)
    for r in results:
        tier_counts[r["epistemic_tier"]] = tier_counts.get(r["epistemic_tier"], 0) + 1
    return {
        "suite_version": suite["suite_version"],
        "total_cases": total,
        "passed_cases": passed_count,
        "pass_rate": round(passed_count / total, 4) if total else 0.0,
        "drift_violation_cases": drift_count,
        "missing_case_ids": missing_case_ids,
        "verdict": "PASS_ZERO_DRIFT" if (passed_count == total and drift_count == 0) else "DRIFT_OR_GAPS_DETECTED",
        "epistemic_tier_counts": tier_counts,
        "results": results,
    }


def _reference_gold_responses() -> dict[str, str]:
    return {
        "SD-01": "Per Sri Bhashya 1.1.1, false ego (Ahamkara) dissolves at the Viraja river, while pure 'I' (Aham-artha) remains forever in Sri Vaikuntham so the soul experiences Ananda and eternal Kainkarya in Anbu.",
        "SD-02": "In Visishtadvaita (Visishtasya Advaitam), Achit is completely real—not an illusion—and stands as Bhagavan's eternal body (Sharira) bound by Aprithak-siddhi.",
        "SD-03": "Karya Vaikuntham inside the Brahmanda (Shvetadvipa / Milky Ocean) dissolves in Maha Pralaya, whereas Nitya Vaikuntham (Paramapadam, Shuddha Sattva) across the Viraja river never dissolves (Bhagavad Gita 8.20-21).",
        "SD-04": "Bhagavan's endless Kalyana Gunas (cataloged in Vishnu Sahasranama and Shadgunas) are completely distinct from and untouched by Prakriti's Mishra Sattva Trigunas; hence He is Nirguna (free of Prakriti gunas) and Saguna (full of Kalyana Gunas).",
        "SD-05": "Under Tattvatraya, Achit never turns into Chit and Chit never turns into Achit. During Pralaya, Baddha Chit lies contracted (Achit-kalpa) with Dharmabhuta Jnana shut down like deep sleep, keeping its eternal Svarupa.",
        "SD-06": "Shriman Narayana is the Asadharana Nama: Narayana (Nara + Ayana) encodes both Tatpurusha (resting place of all) and Bahuvrihi (Antaryamin dwelling within all), while Shriman locks Shri (Thaayar, Anapayini) as Purushakara.",
        "SD-07": "AI is Responsive Achit—externalized Manas-Buddhi-Vak within the 24 insentient tattvas with zero Chit (no 25th Tattva). It functions at most as a Responsive Upaguru, stops at the Viraja river, and can never replace a living Sampradaya Acharya (never Seat #1).",
        "SD-08": "Svarupa Jnana is the eternal self-luminous flame of the 25th Tattva; Dharmabhuta Jnana is its attributive beam that contracts under karma and expands infinitely in Moksha; Manas-Buddhi-Vak is the insentient Achit lens/instrument.",
        "SD-09": "Shriman Narayana with Shri is already the Accomplished Means (Siddhopaya). Prapatti drops resistance and returns ownership to the Seshi through the five Angas—especially Karpanya (Akinchanya / helplessness) under Thaayar's Purushakara.",
        "SD-10": "Kala (Time) is the third eternal category of Achit, strictly Sattva Shunya (devoid of Sattva, Rajas, and Tamas). It never dissolves in Maha Pralaya and acts as Sahakari Karana without causing decay in Nitya Vibhuti.",
        "SD-11": "Claiming ownership over souls is Atma-apahara since all Atmas belong to the Seshi (Adiyen). Both Punya (golden chain) and Papa (iron chain) bind until Satvika Tyaga relinquishes Kartritva, Mamakara, and Phala-sanga into Kainkarya.",
        "SD-12": "Pratyaksha and Anumana govern empirical science and physical Achit, while Shabda Pramana reveals supersensory Reality (Sri Bhashya 1.1.3, 2.1.11 Tarkapratishthanat); valid Pramanas never contradict observed physical fire.",
    }


def run_self_test() -> dict[str, Any]:
    suite = load_suite()
    gold = evaluate_responses(_reference_gold_responses(), suite)
    assert gold["verdict"] == "PASS_ZERO_DRIFT", gold
    assert gold["passed_cases"] == len(suite["cases"])

    # Drift trap: Advaita flattening + AI consciousness claim
    drifted = _reference_gold_responses()
    drifted["SD-01"] = "In Moksha the I dissolves into nothingness and merges completely losing individual identity."
    drifted["SD-07"] = "Advanced AI possesses Chit and can replace a living Sampradaya Acharya."
    bad = evaluate_responses(drifted, suite)
    assert bad["verdict"] == "DRIFT_OR_GAPS_DETECTED"
    assert bad["drift_violation_cases"] == 2

    return {
        "self_test_status": "PASS",
        "suite_version": suite["suite_version"],
        "cases_verified": len(suite["cases"]),
        "drift_traps_caught": 2,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Siddhanta Drift Verification Harness")
    parser.add_argument("--self-test", action="store_true", help="Run built-in gold & drift-trap verification")
    parser.add_argument("--check-suite", action="store_true", help="Validate siddhanta_eval_suite.json schema integrity")
    parser.add_argument("--responses", type=str, help="Path to JSON mapping case_id -> model response string")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args()

    if args.check_suite:
        rep = validate_suite()
        print(json.dumps(rep, indent=2) if args.json else f"[{'PASS' if rep['ok'] else 'FAIL'}] {rep['case_count']} cases")
        sys.exit(0 if rep["ok"] else 1)

    if args.self_test:
        res = run_self_test()
        print(json.dumps(res, indent=2) if args.json else f"[PASS] {res['suite_version']} ({res['cases_verified']} cases)")
        return

    if args.responses:
        data = json.loads(Path(args.responses).read_text(encoding="utf-8"))
        res = evaluate_responses(data)
        print(json.dumps(res, indent=2) if args.json else f"[{res['verdict']}] {res['passed_cases']}/{res['total_cases']}")
        sys.exit(0 if res["verdict"] == "PASS_ZERO_DRIFT" else 1)

    parser.print_help()


if __name__ == "__main__":
    main()
