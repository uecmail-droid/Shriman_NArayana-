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


if __name__ == "__main__":
    unittest.main()
