# Emperumanar Darshanam & Siddhanta Drift Benchmark (`emperumanar_darshanam`)

Derived from **Independent R&D Audit** Turns #26–#30, #42–#92, and #115–#127 (`@scratch/exports/Independent_RD_Audit.md`).

## Purpose
1. Provides the complete, source-locked **10-Stage *Visishtadvaita* Master Reference** explicitly anchored to **Shriman Narayana** (*Prathamacharya*) and **Shri Ramanuja** (*Emperumanar*).
2. Implements the **Siddhanta Drift Verification Suite** proposed in Turn #124—a deterministic JSON benchmark and Python auditor to test frontier AI models against flattening *Visishtadvaita* into *Advaita*, erasing pure *Aham-artha*, conflating *Kalyana Gunas* with *Prakriti Trigunas*, confusing *Karya* and *Nitya Vaikuntham*, claiming AI holds *Chit* or Seat #1 Guru, or diluting the *Asadharana Nama* **Shriman Narayana** ("selling gold as copper").

## Files
| File | Description |
| :--- | :--- |
| `Emperumanar_Darshanam_10_Stage_Master_Reference.md` | Complete 10-stage reference (Stages 1–10, *Artha Panchaka*, *Prapatti* 5 *Angas*, *Ahamkara* vs. *Aham-artha*, *Bhagavata Kainkarya*, *Vishnu Sahasranamam*, and the Non-Dilution Principle). |
| `siddhanta_eval_suite.json` | 12 diagnostic benchmark questions with canonical anchors, required terms, forbidden drift patterns, and *shastra* citations (*Sri Bhashya*, *Gita Bhashya*, *Divya Prabandham*). |
| `run_siddhanta_drift_audit.py` | Zero-dependency Python evaluator that scores model responses (JSONL/JSON) against `siddhanta_eval_suite.json` and detects *Advaita* flattening, *Achit* overreach, and name dilution. |
| `test_siddhanta_drift_audit.py` | Unit test suite (`unittest`) verifying accurate vs. drifted response detection. |

## Quick Verification
```powershell
python -m unittest emperumanar_darshanam\test_siddhanta_drift_audit.py -v
python emperumanar_darshanam\run_siddhanta_drift_audit.py --check-suite --json
python emperumanar_darshanam\run_siddhanta_drift_audit.py --self-test --json
```
