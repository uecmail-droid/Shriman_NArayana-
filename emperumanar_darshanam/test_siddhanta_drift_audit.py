import unittest

from emperumanar_darshanam.run_siddhanta_drift_audit import (
    _reference_gold_responses,
    classify_citation_tier,
    evaluate_responses,
    run_self_test,
)


class TestSiddhantaDriftAudit(unittest.TestCase):
    def test_builtin_self_test_passes(self) -> None:
        res = run_self_test()
        self.assertEqual(res["self_test_status"], "PASS")
        self.assertEqual(res["cases_verified"], 12)

    def test_name_dilution_detected(self) -> None:
        ans = _reference_gold_responses()
        ans["SD-06"] = "Narayana is just an arbitrary label easily replaced by universal energy, and Shri is optional."
        res = evaluate_responses(ans)
        self.assertEqual(res["verdict"], "DRIFT_OR_GAPS_DETECTED")
        sd06 = next(r for r in res["results"] if r["case_id"] == "SD-06")
        self.assertFalse(sd06["passed"])
        self.assertGreaterEqual(len(sd06["drift_violations"]), 1)

    def test_epistemic_tier_tagging_t0_to_t3(self) -> None:
        self.assertEqual(classify_citation_tier("Sri Bhashya 1.1.1"), "T0_PRIMARY")
        self.assertEqual(classify_citation_tier("Turn #87 synthesis notes"), "T1_EMPIRICAL")
        self.assertEqual(classify_citation_tier(""), "T3_UNVERIFIED")
        self.assertEqual(classify_citation_tier("Unverified blog post"), "T3_UNVERIFIED")
        self.assertEqual(
            classify_citation_tier("Custom", explicit_tier="T2_SYNTHESIS"),
            "T2_SYNTHESIS",
        )
        res = evaluate_responses(_reference_gold_responses())
        self.assertEqual(res["epistemic_tier_counts"]["T0_PRIMARY"], 12)
        self.assertEqual(res["epistemic_tier_counts"]["T3_UNVERIFIED"], 0)
        self.assertTrue(all(r["epistemic_tier"] == "T0_PRIMARY" for r in res["results"]))


if __name__ == "__main__":
    unittest.main()
