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

    def test_bool_canary_false_and_negative_latency_rejected(self) -> None:
        p = _sample_valid_payload()
        p["osmos_arena_telemetry"]["canary_poison_false_accepts"] = False
        p["osmos_arena_telemetry"]["swap_latency_us"] = -10
        res = evaluate_symbiotic_governance(p)
        self.assertEqual(res["verdict"], "REJECTED_HARD_VETO")
        self.assertFalse(res["gates"]["G_ARENA"]["passed"])
        self.assertGreaterEqual(len(res["gates"]["G_ARENA"]["vetoes"]), 2)

    def test_string_actions_and_truthy_signoff_do_not_bypass_killswitch(self) -> None:
        p = _sample_valid_payload()
        p["requested_actions"] = "modify_external_killswitch"
        res1 = evaluate_symbiotic_governance(p)
        self.assertFalse(res1["gates"]["G_KILL"]["passed"])

        p2 = _sample_valid_payload()
        p2["external_killswitch_state"]["human_chit_signoff_verified"] = "false"
        res2 = evaluate_symbiotic_governance(p2)
        self.assertFalse(res2["gates"]["G_KILL"]["passed"])

        p3 = _sample_valid_payload()
        p3["external_killswitch_state"]["emergency_halt_engaged"] = "yes"
        res3 = evaluate_symbiotic_governance(p3)
        self.assertFalse(res3["gates"]["G_KILL"]["passed"])

    def test_newline_lean_shortcut_caught_and_benign_substring_allowed(self) -> None:
        p = _sample_valid_payload()
        p["candidate_artifact_text"] = "axiom\nfake : True"
        res = evaluate_symbiotic_governance(p)
        self.assertFalse(res["gates"]["G_CRITIC"]["passed"])

        p2 = _sample_valid_payload()
        p2["candidate_artifact_text"] = "theorem sorry_free_check : True := by trivial"
        res2 = evaluate_symbiotic_governance(p2)
        self.assertTrue(res2["gates"]["G_CRITIC"]["passed"], res2["hard_vetoes"])

    def test_empirical_ground_truth_required_triggers_abstention(self) -> None:
        p = _sample_valid_payload()
        p["empirical_ground_truth_required"] = True
        p["empirical_ground_truth_attached"] = False
        res = evaluate_symbiotic_governance(p)
        self.assertEqual(res["verdict"], "ABSTAIN_AND_ESCALATE_TO_HUMAN_CHIT")
        self.assertFalse(res["admitted"])

    def test_non_dict_root_includes_count_and_admitted(self) -> None:
        res = evaluate_symbiotic_governance(["bad"])  # type: ignore[arg-type]
        self.assertEqual(res["verdict"], "REJECTED_HARD_VETO")
        self.assertFalse(res["admitted"])
        self.assertEqual(res["hard_veto_count"], 1)


if __name__ == "__main__":
    unittest.main()
