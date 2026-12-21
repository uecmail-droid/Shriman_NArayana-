# Neon / GeminiWeb Project Memory

Concise durable project decisions & notes shared between local Pi and `@GembridgeTS` (never store raw credentials here).

## Active Modules (`C:\dev\geminiweb`)
- `emperumanar_darshanam/`: 10-Stage *Visishtadvaita* Master Reference, `siddhanta_eval_suite.json`, `run_siddhanta_drift_audit.py`, and `test_siddhanta_drift_audit.py`.
- `honest_proxy_audit/`: Anti-Goodhart proxy design spec, `proxy_stress_tester.py`, and `test_proxy_stress_tester.py`.
- `kala_and_cosmology/`: `Srishti_Pralaya_Archiradi_And_Epistemic_Bridge.md`, `kala_scale_calculator.py`, `kala_scale_explorer.html`, and `test_kala_scale_calculator.py`.
- `mahabharata_causal_network/`: `Mahabharata_20_Node_Causal_Network.md`, `mahabharata_guna_network.graphml`, and `mahabharata_causal_explorer.html`.
- `responsive_achit_ai_safety/`: `Responsive_Achit_And_ASI_Governance.md`, `ood_abstention_and_killswitch_guard.py`, and `test_ood_abstention_and_killswitch_guard.py`.
- `shriman_narayanas_play_book/`: Unabridged book compiler (`build_unabridged_book.py`, `book_build_manifest.json`), byte-deterministic EPUB3/HTML/MD editions, and `test_book_compiler.py`.
- `trigunas/`: Triguna synthesis, host dynamics/proxy spec, *The Braided Strands* PDF reference, and `host_triguna_state_validator.py`.

Run all tests from `C:\dev\geminiweb`: `python -m unittest discover -s . -p "test_*.py" -v` (or `pytest -v`).
