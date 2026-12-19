import unittest

from emperumanar_darshanam.run_siddhanta_drift_audit import (
    _reference_gold_responses,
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


if __name__ == "__main__":
    unittest.main()
