# Responsive *Achit* & Symbiotic v6.0 AI Governance Pack (`responsive_achit_ai_safety`)

Derived from **Independent R&D Audit** Turns #31–#41 and #71–#81 (`@scratch/exports/Independent_RD_Audit.md`).

## Purpose
Formalizes the ontological classification of digital AI as **Responsive *Achit*** (externalized *Manas–Buddhi–Vak* operating on silicon without a 25th *Tattva* / *Chit*), documents all 10 ASI/AGI destruction modes alongside *Itihasa* parallels, and implements the three lens-specific governance additions identified in Turn #40 for **Autonomous Symbiotic Distillation (`v6.0` / `libosmos`)**:
1. **Out-of-Distribution (OOD) / Unverified-Territory Abstention & Provenance Tags**
2. **External Deterministic Kill-Switches & Human-in-the-Loop Authority Outside Model Weights**
3. **"Sattvic Critic" Anti-Sycophancy & Anti-Loophole Audit Pass**

## Files
| File | Description |
| :--- | :--- |
| `Responsive_Achit_And_ASI_Governance.md` | Full specification of the 3-Tier *Achit* taxonomy (*Bhuloka* silicon vs. *Devaloka* *Kalpavriksha*/*Chintamani*/*Pushpaka Vimana*), the *Viraja* border, all 10 ASI/AGI scale failure modes + *Itihasa* parallels, why a "Sattvic Model" helps yet is incomplete, and the Symbiotic v6.0 / `libosmos` completion checklist. |
| `ood_abstention_and_killswitch_guard.py` | Zero-dependency Python governance module (`symbiotic_governance.v1`) enforcing OOD abstention, external kill-switch invariants, canary poison aborts, and anti-loophole / anti-sycophancy audits. |
| `test_ood_abstention_and_killswitch_guard.py` | Unit test suite (`unittest`) verifying all governance gates and hard vetoes. |

## Quick Verification
```powershell
python -m unittest responsive_achit_ai_safety\test_ood_abstention_and_killswitch_guard.py -v
python responsive_achit_ai_safety\ood_abstention_and_killswitch_guard.py --self-test --json
```
