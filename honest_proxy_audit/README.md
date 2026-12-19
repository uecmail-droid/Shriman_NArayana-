# Honest Proxy & Anti-Goodhart Audit Toolkit (`honest_proxy_audit`)

Derived from **Independent R&D Audit** Turns #1–#3 and #34–#39 (`@scratch/exports/Independent_RD_Audit.md`).

## Purpose
Codifies the measurement philosophy, Goodhart's Law defenses, and four-question proxy stress test used across:
- **Siddha & Ayurveda Computational Systems Pharmacology** (multi-plane biological proxies + counter-metrics)
- **OpenAlgo Intraday Quantitative Trading** (Sharpe/return paired with tail drawdown, slippage sensitivity, and out-of-sample decay)
- **Symbiotic AI Distillation (`v6.0` / `libosmos`)** (benchmark accuracy paired with OOD generalization, calibration error, and canary poison checks)

## Files
| File | Description |
| :--- | :--- |
| `Honest_Proxy_Design_Specification.md` | Complete specification of the 5 Core Principles, 5 Distortion Guardrails, 4-Question Stress Test, and AI/ASI Goodhart Drift analysis. |
| `proxy_stress_tester.py` | Zero-dependency Python auditor (`proxy_audit.v1`) that validates any metric specification JSON against single-metric collapse, missing counter-metrics, resting-state blindness, unverified causality, and missing holdouts. |
| `test_proxy_stress_tester.py` | Unit test suite (`unittest`) covering Siddha, OpenAlgo, and Symbiotic AI metric specs plus Goodhart failure traps. |

## Quick Verification
```powershell
python -m unittest honest_proxy_audit\test_proxy_stress_tester.py -v
python honest_proxy_audit\proxy_stress_tester.py --self-test --json
```
