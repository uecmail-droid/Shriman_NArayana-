# Neon Projects Workspace (`C:\dev\geminiweb`)

Dedicated local research, software, and publication workspace derived from the 129-turn **Independent R&D Audit / *Shriman Narayana's Play*** archive (`@scratch/exports/Independent_RD_Audit.md`).

## Project Modules

| Folder | Scope | Executable / Interactive Deliverables |
| :--- | :--- | :--- |
| **`trigunas/`** | *Triguna* host dynamics, Siddha pharmacology integration, & *The Braided Strands* PDF | `host_triguna_state_validator.py` (`v1.0.2`), `test_host_triguna_state_validator.py`, `Triguna_Audit_Synthesis.md`, `Triguna_Host_Dynamics_And_Proxy_Specification.md`, `The Braided Strands_ A Book on the Trigunas.pdf` |
| **`honest_proxy_audit/`** | Anti-Goodhart measurement philosophy, 5 Core Principles, & 4-Question Stress Test | `proxy_stress_tester.py` (`proxy_audit.v1`), `test_proxy_stress_tester.py`, `Honest_Proxy_Design_Specification.md` |
| **`responsive_achit_ai_safety/`** | 3-Tier *Achit* taxonomy, 10 ASI/AGI destruction modes, & Symbiotic v6.0 / `libosmos` governance | `ood_abstention_and_killswitch_guard.py` (`symbiotic_governance.v1`), `test_ood_abstention_and_killswitch_guard.py`, `Responsive_Achit_And_ASI_Governance.md` |
| **`emperumanar_darshanam/`** | 10-Stage *Visishtadvaita* Master Reference (*Shriman Narayana* & *Shri Ramanuja*) & AI Drift Benchmark | `siddhanta_eval_suite.json`, `run_siddhanta_drift_audit.py`, `test_siddhanta_drift_audit.py`, `Emperumanar_Darshanam_10_Stage_Master_Reference.md` |
| **`mahabharata_causal_network/`** | 20-Node *Mahabharata* psychological causal network, 4 deterministic loops, & *Satvika Tyaga* | `mahabharata_guna_network.graphml` (Cytoscape), `mahabharata_causal_explorer.html` (browser interactive), `test_mahabharata_network.py`, `Mahabharata_20_Node_Causal_Network.md` |
| **`kala_and_cosmology/`** | *Pralaya*, *Srishti*, *Archiradi Margam*, 5-Rule Epistemic Bridge, & *Bhagavata Purana* 3.11 *Kala* | `kala_scale_calculator.py`, `test_kala_scale_calculator.py`, `kala_scale_explorer.html` (browser interactive), `Srishti_Pralaya_Archiradi_And_Epistemic_Bridge.md` |
| **`shriman_narayanas_play_book/`** | Zero-loss 129-turn unabridged book compiler (9 Acts + Master Sanskrit/Tamil Glossary) | `build_unabridged_book.py`, `test_book_compiler.py`, `Shriman_Narayanas_Play_Unabridged_Edition.{md,html,epub}`, `book_build_manifest.json` |

## Run Full Workspace Verification
```powershell
pytest -v
```
or with standard library `unittest`:
```powershell
python -m unittest discover -s . -p "test_*.py" -v
```
