# Trigunas Workspace (`C:\dev\geminiweb\trigunas`)

Extracted and synthesized from `@gemini/antigravity/scratch/exports/Independent_RD_Audit.md` (5,080 lines; 129 prompt-response pairs; companion `.html` export in the same folder).

## Files in This Folder

| File | Description |
| :--- | :--- |
| `Triguna_Audit_Synthesis.md` | Full line-referenced synthesis across all 4 arcs of `Independent_RD_Audit.md` (honest proxy design, Three-Building model, Siddha Phase 5 integration, *Visishtadvaita* / 26 *Tattvas* / *Responsive Achit* / *Mahabharata* 20-node causal network / *Kala*). |
| `Triguna_Host_Dynamics_And_Proxy_Specification.md` | Standalone Phase 5 specification covering dual-timescale simplex dynamics, triangulated biological proxies, Genetics + Karma + Environment determinant model, `host_triguna_state.v1` schema, Gates TG-01 to TG-04, and Appendix A qualitative audit matrix. |
| `host_triguna_state_validator.py` | Zero-dependency Python validator (`v1.0.2`) implementing Gates TG-01 through TG-04 with 6 built-in deterministic self-test scenarios (including the `v1.0.2` embedded-tag TG-03 fix, symmetric TG-01 bounds, integral TG-02 sampling days, and NaN/whitespace proxy filtering). |
| `test_host_triguna_state_validator.py` | Unit test suite (`unittest`) covering all 4 gates, yellow-zone yoga alerts, embedded epistemic tag prose, NaN/whitespace plane filtering, and non-dict CLI output. |
| `The Braided Strands_ A Book on the Trigunas.pdf` | Reference PDF edition on the *Trigunas*. |

## Quick Verification
```powershell
python -m unittest trigunas\test_host_triguna_state_validator.py -v
python trigunas\host_triguna_state_validator.py --self-test --json
```
