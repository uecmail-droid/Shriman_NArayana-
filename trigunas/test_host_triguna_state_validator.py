import json
import math
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from trigunas.host_triguna_state_validator import (
    REQUIRED_EPISTEMIC_TAG,
    VALIDATOR_VERSION,
    _base_valid_payload,
    run_self_test,
    verify_host_triguna_state_v1,
)


class TestHostTrigunaStateValidator(unittest.TestCase):
    def test_builtin_self_test_passes(self) -> None:
        res = run_self_test()
        self.assertEqual(res["self_test_status"], "PASS")
        self.assertEqual(res["validator_version"], VALIDATOR_VERSION)
        self.assertEqual(res["scenarios_verified"], 6)

    def test_yellow_zone_forceful_yoga_alert_without_contraindication(self) -> None:
        p = _base_valid_payload()
        p["yoga_practices"] = ["sirsasana"]
        p["yoga_clinical_contraindications_present"] = False
        res = verify_host_triguna_state_v1(p)
        self.assertEqual(res["verdict"], "YELLOW_ZONE_CO_MANAGED_ALERTS")
        self.assertTrue(res["all_gates_passed"])
        self.assertEqual(len(res["clinical_alerts"]), 1)

    def test_upper_interior_boundary_rejected_in_tg01(self) -> None:
        p = _base_valid_payload()
        p["slow_baseline_simplex"] = {"sattva": 0.9999995, "rajas": 0.00000025, "tamas": 0.00000025}
        res = verify_host_triguna_state_v1(p)
        self.assertEqual(res["verdict"], "REJECTED_HARD_VETO")
        self.assertFalse(res["gate_tg01_simplex"]["passed"])

    def test_fractional_distinct_sampling_days_rejected_in_tg02(self) -> None:
        p = _base_valid_payload()
        p["longitudinal_audit"]["distinct_sampling_days"] = 3.5
        res = verify_host_triguna_state_v1(p)
        self.assertFalse(res["gate_tg02_baseline_transient"]["passed"])

    def test_embedded_required_epistemic_tag_not_false_flagged(self) -> None:
        p = _base_valid_payload()
        p["notes"] = f"Audit status: tagged {REQUIRED_EPISTEMIC_TAG} per contract."
        res = verify_host_triguna_state_v1(p)
        self.assertTrue(res["gate_tg03_proxy_honesty"]["passed"], res["hard_vetoes"])

    def test_nan_and_whitespace_proxies_do_not_count_as_planes(self) -> None:
        p = _base_valid_payload()
        p["triangulated_proxies"] = {
            "autonomic_hrv_recovery_min": math.nan,
            "metabolic_hscrp_mg_l": 0.9,
            "gut_track_b_urolithin_status": "   ",
            "ahara_pathiyam_adherence_score": 0.8,
            "counter_metric_audit_passed": True,
        }
        res = verify_host_triguna_state_v1(p)
        self.assertFalse(res["gate_tg03_proxy_honesty"]["passed"])
        self.assertEqual(len(res["gate_tg03_proxy_honesty"]["active_observation_planes"]), 2)

    def test_non_dict_root_and_cli_plain_output(self) -> None:
        res = verify_host_triguna_state_v1(["not", "an", "object"])  # type: ignore[arg-type]
        self.assertEqual(res["verdict"], "REJECTED_HARD_VETO")
        self.assertFalse(res["all_gates_passed"])
        script = Path(__file__).resolve().parent / "host_triguna_state_validator.py"
        with tempfile.TemporaryDirectory() as tmp:
            bad_file = Path(tmp) / "bad.json"
            bad_file.write_text(json.dumps(["bad"]), encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, str(script), "--input", str(bad_file)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 1)
            self.assertIn("REJECTED_HARD_VETO", proc.stdout)
            self.assertNotIn("Traceback", proc.stderr)


    def test_non_veg_boundary_and_separator_matching(self) -> None:
        benign = _base_valid_payload()
        benign["ahara_items"] = ["Collard Greens", "Sweetmeat Jaggery"]
        res_ok = verify_host_triguna_state_v1(benign)
        self.assertTrue(res_ok["gate_tg04_charter"]["passed"], res_ok["hard_vetoes"])
        for bad_item in ("chicken_broth", "bone_broth", "cod-liver", "prawns", "fishes", "muthu_bhasma"):
            bad = _base_valid_payload()
            bad["ingredients"] = [bad_item]
            res_bad = verify_host_triguna_state_v1(bad)
            self.assertFalse(res_bad["gate_tg04_charter"]["passed"], bad_item)
            self.assertEqual(res_bad["verdict"], "REJECTED_HARD_VETO", bad_item)


if __name__ == "__main__":
    unittest.main()
