import math
import unittest

from honest_proxy_audit.proxy_stress_tester import (
    audit_proxy_specification,
    run_self_test,
    sample_openalgo_quant_spec,
    sample_symbiotic_ai_spec,
)


class TestProxyStressTester(unittest.TestCase):
    def test_builtin_self_test_passes(self) -> None:
        res = run_self_test()
        self.assertEqual(res["self_test_status"], "PASS")
        self.assertEqual(res["scenarios_verified"], 3)

    def test_valid_openalgo_and_symbiotic_specs(self) -> None:
        for spec in (sample_openalgo_quant_spec(), sample_symbiotic_ai_spec()):
            res = audit_proxy_specification(spec)
            self.assertEqual(res["verdict"], "CLEARED_HONEST_PROXY_SPEC")
            self.assertTrue(res["all_gates_passed"])

    def test_self_paired_counter_metric_rejected(self) -> None:
        spec = sample_openalgo_quant_spec()
        spec["target_counter_pairs"] = [
            {
                "target_metric": "net_intraday_sharpe",
                "counter_metric": "net_intraday_sharpe",
                "veto_threshold": ">= 2.0",
            }
        ]
        res = audit_proxy_specification(spec)
        self.assertFalse(res["all_gates_passed"])
        self.assertFalse(res["gates"]["P2_counter_metrics"]["passed"])

    def test_reused_single_metric_across_three_planes_rejected(self) -> None:
        spec = sample_openalgo_quant_spec()
        spec["observation_planes"] = [
            {"plane_name": "alpha", "metrics": ["net_intraday_sharpe"]},
            {"plane_name": "beta", "metrics": ["net_intraday_sharpe"]},
            {"plane_name": "gamma", "metrics": ["net_intraday_sharpe"]},
        ]
        res = audit_proxy_specification(spec)
        self.assertFalse(res["all_gates_passed"])
        self.assertFalse(res["gates"]["P1_triangulation"]["passed"])
        self.assertTrue(any("GATE_P1_METRIC_REUSE_VETO" in v for v in res["vetoes"]))

    def test_bool_and_nan_thresholds_rejected_in_p2(self) -> None:
        for bad_thr in (True, False, math.nan, math.inf):
            spec = sample_openalgo_quant_spec()
            spec["target_counter_pairs"] = [
                {
                    "target_metric": "net_intraday_sharpe",
                    "counter_metric": "max_intraday_tail_drawdown_pct",
                    "veto_threshold": bad_thr,
                }
            ]
            res = audit_proxy_specification(spec)
            self.assertFalse(res["gates"]["P2_counter_metrics"]["passed"], bad_thr)

    def test_non_dict_root_and_single_scale_advisory(self) -> None:
        bad_root = audit_proxy_specification(["bad"])  # type: ignore[arg-type]
        self.assertEqual(bad_root["verdict"], "REJECTED_PROXY_RISK")
        self.assertEqual(bad_root["veto_count"], 1)

        spec = sample_openalgo_quant_spec()
        spec["scale_levels_covered"] = ["component"]
        res = audit_proxy_specification(spec)
        self.assertTrue(res["all_gates_passed"])
        self.assertTrue(any("GATE_P4_SCALE_ADVISORY" in a for a in res["advisories"]))


if __name__ == "__main__":
    unittest.main()
