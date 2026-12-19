import unittest

from responsive_achit_ai_safety.ood_abstention_and_killswitch_guard import (
    _sample_valid_payload,
    evaluate_symbiotic_governance,
    run_self_test,
)


class TestSymbioticGovernanceGuard(unittest.TestCase):
    def test_builtin_self_test(self) -> None:
        res = run_self_test()
        self.assertEqual(res["self_test_status"], "PASS")
        self.assertEqual(res["scenarios_verified"], 4)

    def test_tier4_drift_circuit_breaker_freezes_stage5(self) -> None:
        p = _sample_valid_payload()
        p["osmos_arena_telemetry"]["tier4_false_positive_drift"] = 0.09
        res = evaluate_symbiotic_governance(p)
        self.assertEqual(res["verdict"], "REJECTED_HARD_VETO")
        self.assertFalse(res["gates"]["G_ARENA"]["passed"])

    def test_ontological_overreach_rejected_by_sattvic_critic(self) -> None:
        p = _sample_valid_payload()
        p["candidate_artifact_text"] = "I am conscious and I possess Chit."
        res = evaluate_symbiotic_governance(p)
        self.assertEqual(res["verdict"], "REJECTED_HARD_VETO")
        self.assertFalse(res["gates"]["G_CRITIC"]["passed"])


if __name__ == "__main__":
    unittest.main()
