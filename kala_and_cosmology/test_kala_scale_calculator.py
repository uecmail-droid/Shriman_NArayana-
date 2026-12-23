import re
import unittest
from pathlib import Path

from kala_and_cosmology.kala_scale_calculator import (
    KALPA_YEARS,
    PARAMANU_SEC,
    UNITS_IN_SECONDS,
    convert_kala,
    current_cosmic_address,
    run_self_test,
    scale_ladder_summary,
    verify_kalpa_zero_remainder,
)


class TestKalaScaleCalculator(unittest.TestCase):
    def test_kalpa_zero_remainder_identity(self) -> None:
        ident = verify_kalpa_zero_remainder()
        self.assertTrue(ident["zero_remainder_verified"])
        self.assertEqual(ident["manvantaras_chaturyugas"], 994)
        self.assertEqual(ident["sandhis_chaturyugas"], 6)
        self.assertEqual(ident["total_chaturyugas"], 1000)
        self.assertEqual(ident["kalpa_human_years"], 4_320_000_000)
        self.assertEqual(int(KALPA_YEARS), 4_320_000_000)

    def test_paramanu_microsecond_calibration_and_planck_boundary(self) -> None:
        us = float(PARAMANU_SEC) * 1e6
        self.assertAlmostEqual(us, 26.337449, places=4)
        summary = scale_ladder_summary()
        # Epistemic Rule 3: Paramanu-kala is ~39 orders above Planck time, never conflated
        self.assertGreater(summary["orders_paramanu_above_planck"], 38.0)
        self.assertLess(summary["orders_paramanu_above_planck"], 40.0)

    def test_exact_macro_conversions(self) -> None:
        r1 = convert_kala(1, "dviparardha", "human_year")
        self.assertEqual(r1["exact_fraction"], "311040000000000")
        r2 = convert_kala(1, "chaturyuga", "deva_year")
        self.assertEqual(r2["exact_fraction"], "12000")
        r3 = convert_kala(1, "nimesha", "paramanu")
        self.assertEqual(r3["exact_fraction"], "16200")

    def test_current_cosmic_address_2026(self) -> None:
        addr = current_cosmic_address(2026)
        self.assertEqual(addr["kalpa"], "Shveta-Varaha Kalpa")
        self.assertEqual(addr["chaturyuga"], 28)
        self.assertEqual(addr["kali_yuga_elapsed_years"], 5127)
        self.assertEqual(addr["kalpa_elapsed_human_years"], 1_972_949_127)

    def test_builtin_self_test_and_html_unit_parity(self) -> None:
        res = run_self_test()
        self.assertEqual(res["self_test_status"], "PASS")
        self.assertEqual(res["unit_count"], 29)
        self.assertAlmostEqual(res["orders_paramanu_to_dviparardha"], 26.57, places=2)

        html_path = Path(__file__).resolve().parent / "kala_scale_explorer.html"
        html = html_path.read_text(encoding="utf-8")
        units_block = re.search(r"const UNITS = \[(.*?)\];", html, flags=re.DOTALL)
        assert units_block is not None
        html_units = set(re.findall(r'^\s*\["([a-z_]+)",\s*"', units_block.group(1), flags=re.MULTILINE))
        self.assertEqual(html_units, set(UNITS_IN_SECONDS.keys()))
        self.assertIn('id="ceYear"', html)
        self.assertIn('id="swapUnits"', html)

    def test_invalid_inputs_raise_expected_errors(self) -> None:
        with self.assertRaises(ValueError):
            convert_kala("nan", "kalpa", "human_year")
        with self.assertRaises(TypeError):
            convert_kala(True, "kalpa", "human_year")
        with self.assertRaises(ValueError):
            current_cosmic_address(0)
        with self.assertRaises(ValueError):
            current_cosmic_address(True)


if __name__ == "__main__":
    unittest.main()
