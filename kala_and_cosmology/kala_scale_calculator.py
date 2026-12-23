#!/usr/bin/env python3
"""
Bhagavata Purana (Canto 3, Chapter 11) Exact Kala Scale Calculator
Derived from Independent R&D Audit Turns #128-#129.

Uses exact rational arithmetic (fractions.Fraction) anchored to:
  - 1 Solar Day = 86,400 seconds = 60 Nadikas (Bhagavata Purana 3.11.9 water-clock calibration)
  - 1 Human Year = 365.25 solar days (for second conversions on macro scales; exact human-year integers preserved)
  - 1 Chaturyuga = 12,000 Deva years = 4,320,000 human years
  - 1 Kalpa = 14 Manvantaras (994 Chaturyugas) + 15 Sandhis (6 Chaturyugas) = 1,000 Chaturyugas

Usage:
  python kala_scale_calculator.py --summary
  python kala_scale_calculator.py --convert 1 kalpa --to human_year
  python kala_scale_calculator.py --address --ce-year 2026
"""

from __future__ import annotations

import argparse
import json
import math
from fractions import Fraction
from typing import Any

SOLAR_DAY_SECONDS = Fraction(86400, 1)
JULIAN_YEAR_SECONDS = Fraction(31557600, 1)  # 365.25 * 86400
PLANCK_TIME_SECONDS = 5.391247e-44

# Micro-scale exact seconds (anchored to 60 Nadikas = 1 Solar Day = 86,400 s)
NADIKA_SEC = SOLAR_DAY_SECONDS / 60              # 1,440 s (24 min)
MUHURTA_SEC = NADIKA_SEC * 2                     # 2,880 s (48 min)
LAGHU_SEC = NADIKA_SEC / 15                      # 96 s (1.6 min)
KASHTHA_SEC = LAGHU_SEC / 15                     # 6.4 s
KSHANA_SEC = KASHTHA_SEC / 5                     # 1.28 s
NIMESHA_SEC = KSHANA_SEC / 3                     # 32/75 s (~0.42667 s)
LAVA_SEC = NIMESHA_SEC / 3                       # 32/225 s (~0.14222 s)
VEDHA_SEC = LAVA_SEC / 3                         # 32/675 s (~47.407 ms)
TRUTI_SEC = VEDHA_SEC / 100                      # 8/16875 s (~474.074 us)
TRASARENU_SEC = TRUTI_SEC / 3                    # 8/50625 s (~158.025 us)
ANU_SEC = TRASARENU_SEC / 3                      # 8/151875 s (~52.675 us)
PARAMANU_SEC = ANU_SEC / 2                       # 4/151875 s (~26.33745 us)
YAMA_SEC = SOLAR_DAY_SECONDS / 8                 # 10,800 s (3 hours)

# Macro-scale exact human years (Bhagavata Purana 3.11.11-38)
DEVA_DAY_YEARS = Fraction(1, 1)
DEVA_YEAR_YEARS = Fraction(360, 1)
KALI_YUGA_YEARS = Fraction(432_000, 1)           # 1,200 Deva years
DVAPARA_YUGA_YEARS = Fraction(864_000, 1)        # 2,400 Deva years
TRETA_YUGA_YEARS = Fraction(1_296_000, 1)        # 3,600 Deva years
KRITA_YUGA_YEARS = Fraction(1_728_000, 1)        # 4,800 Deva years
CHATURYUGA_YEARS = KALI_YUGA_YEARS + DVAPARA_YUGA_YEARS + TRETA_YUGA_YEARS + KRITA_YUGA_YEARS  # 4,320,000
MANVANTARA_YEARS = CHATURYUGA_YEARS * 71         # 306,720,000
MANVANTARA_SANDHI_YEARS = KRITA_YUGA_YEARS       # 1,728,000 (= 0.4 Chaturyuga)
KALPA_YEARS = (MANVANTARA_YEARS * 14) + (MANVANTARA_SANDHI_YEARS * 15)  # 4,320,000,000 (exact 1,000 Chaturyugas)
BRAHMA_AHORATRA_YEARS = KALPA_YEARS * 2          # 8,640,000,000
BRAHMA_YEAR_YEARS = BRAHMA_AHORATRA_YEARS * 360  # 3,110,400,000,000
PARARDHA_YEARS = BRAHMA_YEAR_YEARS * 50          # 155,520,000,000,000
DVIPARARDHA_YEARS = BRAHMA_YEAR_YEARS * 100      # 311,040,000,000,000

UNITS_IN_SECONDS: dict[str, Fraction] = {
    "paramanu": PARAMANU_SEC,
    "anu": ANU_SEC,
    "trasarenu": TRASARENU_SEC,
    "truti": TRUTI_SEC,
    "vedha": VEDHA_SEC,
    "lava": LAVA_SEC,
    "nimesha": NIMESHA_SEC,
    "kshana": KSHANA_SEC,
    "kashtha": KASHTHA_SEC,
    "laghu": LAGHU_SEC,
    "nadika": NADIKA_SEC,
    "muhurta": MUHURTA_SEC,
    "yama": YAMA_SEC,
    "solar_day": SOLAR_DAY_SECONDS,
    "pitri_day": SOLAR_DAY_SECONDS * 30,
    "human_year": JULIAN_YEAR_SECONDS,
    "deva_day": DEVA_DAY_YEARS * JULIAN_YEAR_SECONDS,
    "deva_year": DEVA_YEAR_YEARS * JULIAN_YEAR_SECONDS,
    "kali_yuga": KALI_YUGA_YEARS * JULIAN_YEAR_SECONDS,
    "dvapara_yuga": DVAPARA_YUGA_YEARS * JULIAN_YEAR_SECONDS,
    "treta_yuga": TRETA_YUGA_YEARS * JULIAN_YEAR_SECONDS,
    "krita_yuga": KRITA_YUGA_YEARS * JULIAN_YEAR_SECONDS,
    "chaturyuga": CHATURYUGA_YEARS * JULIAN_YEAR_SECONDS,
    "manvantara": MANVANTARA_YEARS * JULIAN_YEAR_SECONDS,
    "kalpa": KALPA_YEARS * JULIAN_YEAR_SECONDS,
    "brahma_ahoratra": BRAHMA_AHORATRA_YEARS * JULIAN_YEAR_SECONDS,
    "brahma_year": BRAHMA_YEAR_YEARS * JULIAN_YEAR_SECONDS,
    "parardha": PARARDHA_YEARS * JULIAN_YEAR_SECONDS,
    "dviparardha": DVIPARARDHA_YEARS * JULIAN_YEAR_SECONDS,
}

MACRO_UNITS_IN_HUMAN_YEARS: dict[str, Fraction] = {
    "human_year": Fraction(1, 1),
    "deva_day": DEVA_DAY_YEARS,
    "deva_year": DEVA_YEAR_YEARS,
    "kali_yuga": KALI_YUGA_YEARS,
    "dvapara_yuga": DVAPARA_YUGA_YEARS,
    "treta_yuga": TRETA_YUGA_YEARS,
    "krita_yuga": KRITA_YUGA_YEARS,
    "chaturyuga": CHATURYUGA_YEARS,
    "manvantara": MANVANTARA_YEARS,
    "kalpa": KALPA_YEARS,
    "brahma_ahoratra": BRAHMA_AHORATRA_YEARS,
    "brahma_year": BRAHMA_YEAR_YEARS,
    "parardha": PARARDHA_YEARS,
    "dviparardha": DVIPARARDHA_YEARS,
}


def convert_kala(amount: float | str, from_unit: str, to_unit: str) -> dict[str, Any]:
    fu = from_unit.strip().lower()
    tu = to_unit.strip().lower()
    if fu not in UNITS_IN_SECONDS:
        raise ValueError(f"Unknown from_unit '{from_unit}'. Valid: {sorted(UNITS_IN_SECONDS)}")
    if tu not in UNITS_IN_SECONDS:
        raise ValueError(f"Unknown to_unit '{to_unit}'. Valid: {sorted(UNITS_IN_SECONDS)}")
    if isinstance(amount, bool):
        raise TypeError("amount must be a finite numeric value, not bool.")
    try:
        qty = Fraction(str(amount).strip())
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError(f"amount '{amount}' is not a valid finite rational/decimal value.") from exc
    if fu in MACRO_UNITS_IN_HUMAN_YEARS and tu in MACRO_UNITS_IN_HUMAN_YEARS:
        exact = qty * MACRO_UNITS_IN_HUMAN_YEARS[fu] / MACRO_UNITS_IN_HUMAN_YEARS[tu]
    else:
        exact = qty * UNITS_IN_SECONDS[fu] / UNITS_IN_SECONDS[tu]

    return {
        "input": f"{amount} {fu}",
        "target_unit": tu,
        "exact_fraction": f"{exact.numerator}/{exact.denominator}" if exact.denominator != 1 else str(exact.numerator),
        "float_value": float(exact),
    }


def verify_kalpa_zero_remainder() -> dict[str, Any]:
    fourteen_manvantaras_cy = 14 * 71
    fifteen_sandhis_cy = Fraction(15 * 4, 10)  # 15 * 0.4 = 6
    total_cy = fourteen_manvantaras_cy + fifteen_sandhis_cy
    assert total_cy == 1000
    assert KALPA_YEARS == CHATURYUGA_YEARS * 1000
    return {
        "manvantaras_chaturyugas": fourteen_manvantaras_cy,
        "sandhis_chaturyugas": int(fifteen_sandhis_cy),
        "total_chaturyugas": int(total_cy),
        "kalpa_human_years": int(KALPA_YEARS),
        "zero_remainder_verified": True,
    }


def current_cosmic_address(ce_year: int = 2026) -> dict[str, Any]:
    if isinstance(ce_year, bool) or not isinstance(ce_year, int) or ce_year < 1:
        raise ValueError(f"ce_year must be a positive CE integer (>= 1); got {ce_year!r}.")
    # Traditional Kali Yuga epoch start: 3102 BCE (no year 0 -> 3102 + ce_year - 1)
    kali_elapsed = 3102 + ce_year - 1
    completed_manvantaras = 6
    completed_sandhis = 7  # 1 opening Sandhi + 6 inter-Manvantara Sandhis
    completed_cy_in_vaivasvata = 27
    prior_yugas_in_28th_cy = KRITA_YUGA_YEARS + TRETA_YUGA_YEARS + DVAPARA_YUGA_YEARS  # 3,888,000

    elapsed_in_kalpa = (
        completed_manvantaras * MANVANTARA_YEARS
        + completed_sandhis * MANVANTARA_SANDHI_YEARS
        + completed_cy_in_vaivasvata * CHATURYUGA_YEARS
        + prior_yugas_in_28th_cy
        + kali_elapsed
    )
    elapsed_in_brahma_life = PARARDHA_YEARS + elapsed_in_kalpa
    kalpa_pct = float(elapsed_in_kalpa / KALPA_YEARS) * 100.0

    return {
        "ce_year": ce_year,
        "parardha": "Second Parardha (Brahma Year 51, Day 1)",
        "kalpa": "Shveta-Varaha Kalpa",
        "manvantara": "7th — Vaivasvata Manu",
        "chaturyuga": 28,
        "yuga": "Kali Yuga",
        "kali_yuga_elapsed_years": kali_elapsed,
        "kali_yuga_remaining_years": int(KALI_YUGA_YEARS) - kali_elapsed,
        "kalpa_elapsed_human_years": int(elapsed_in_kalpa),
        "kalpa_progress_percent": round(kalpa_pct, 6),
        "brahma_lifespan_elapsed_human_years": int(elapsed_in_brahma_life),
    }


def scale_ladder_summary() -> dict[str, Any]:
    paramanu_s = float(PARAMANU_SEC)
    dviparardha_s = float(UNITS_IN_SECONDS["dviparardha"])
    orders_paramanu_to_dviparardha = math.log10(dviparardha_s / paramanu_s)
    orders_paramanu_vs_planck = math.log10(paramanu_s / PLANCK_TIME_SECONDS)

    rows: list[dict[str, Any]] = []
    for name, sec in UNITS_IN_SECONDS.items():
        rows.append(
            {
                "unit": name,
                "seconds": float(sec),
                "human_years": float(MACRO_UNITS_IN_HUMAN_YEARS[name]) if name in MACRO_UNITS_IN_HUMAN_YEARS else None,
            }
        )

    return {
        "scripture": "Bhagavata Purana Canto 3, Chapter 11 (verses 1-38)",
        "paramanu_kala_microseconds": round(paramanu_s * 1e6, 6),
        "planck_time_seconds": PLANCK_TIME_SECONDS,
        "unit_count": len(UNITS_IN_SECONDS),
        "orders_paramanu_above_planck": round(orders_paramanu_vs_planck, 2),
        "orders_paramanu_to_dviparardha": round(orders_paramanu_to_dviparardha, 2),
        "kalpa_identity": verify_kalpa_zero_remainder(),
        "current_address_2026": current_cosmic_address(2026),
        "ladder_units": rows,
    }


def run_self_test() -> dict[str, Any]:
    ident = verify_kalpa_zero_remainder()
    assert ident["zero_remainder_verified"] is True
    assert convert_kala(1, "dviparardha", "human_year")["exact_fraction"] == "311040000000000"
    assert convert_kala(1, "nimesha", "paramanu")["exact_fraction"] == "16200"
    assert convert_kala(1, "solar_day", "yama")["exact_fraction"] == "8"
    assert current_cosmic_address(2026)["kali_yuga_elapsed_years"] == 5127
    summary = scale_ladder_summary()
    assert 38.0 < summary["orders_paramanu_above_planck"] < 40.0
    assert 26.0 < summary["orders_paramanu_to_dviparardha"] < 27.0
    return {
        "self_test_status": "PASS",
        "unit_count": summary["unit_count"],
        "orders_paramanu_to_dviparardha": summary["orders_paramanu_to_dviparardha"],
        "orders_paramanu_above_planck": summary["orders_paramanu_above_planck"],
        "kalpa_human_years": ident["kalpa_human_years"],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Bhagavata Purana 3.11 Exact Kala Scale Calculator")
    parser.add_argument("--self-test", action="store_true", help="Run built-in exact arithmetic verification")
    parser.add_argument("--summary", action="store_true", help="Print complete Kala ladder & identities as JSON")
    parser.add_argument("--address", action="store_true", help="Print current cosmic address")
    parser.add_argument("--ce-year", type=int, default=2026, help="CE year for Kali Yuga calculation")
    parser.add_argument("--convert", nargs=2, metavar=("AMOUNT", "FROM_UNIT"), help="Amount and source unit")
    parser.add_argument("--to", dest="to_unit", type=str, help="Target unit for conversion")
    args = parser.parse_args()

    if args.self_test:
        print(json.dumps(run_self_test(), indent=2))
        return

    if args.summary:
        print(json.dumps(scale_ladder_summary(), indent=2))
        return
    if args.address:
        print(json.dumps(current_cosmic_address(args.ce_year), indent=2))
        return
    if args.convert and args.to_unit:
        print(json.dumps(convert_kala(args.convert[0], args.convert[1], args.to_unit), indent=2))
        return
    parser.print_help()


if __name__ == "__main__":
    main()
