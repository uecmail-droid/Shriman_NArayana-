# Mahabharata 20-Node Causal Network & *Satvika Tyaga* Explorer (`mahabharata_causal_network`)

Derived from **Independent R&D Audit** Turns #50–#55 and #100–#108 (`@scratch/exports/Independent_RD_Audit.md`).

## Purpose
Maps the finite, deterministic psychological causal network operating inside the *Mahabharata* and *Bhagavad Gita*:
- **1 Root Switch:** *Ahangaram + Mamakara* vs. *Adiyen + Anbu*
- **12 Binding Circuit Nodes** (*Shad-Ripu* + *Dambha*, *Bhayam*, *Shoka*, *Sammoha/Buddhi-nasha*)
- **1 Critical Pivot Bridge:** *Dharma* (ego-bound vs. anchored in *Adiyen*)
- **7 Liberating Antidote Nodes** (compressing *Gita* 16.1–3 *Daivi Sampad*)
- **4 Master Deterministic Causal Loops** (Blocked-Desire Crash, Fulfilled-Desire Trap, Comparison Spiral, Single-Switch Reversal)
- **Cytoscape `.graphml` Export** compatible directly with your local Cytoscape installation
- **Interactive HTML Explorer** (zero external dependencies; open directly in any browser)

## Files
| File | Description |
| :--- | :--- |
| `Mahabharata_20_Node_Causal_Network.md` | Complete reference covering all 20 nodes, 4 deterministic circuits, *Garvam*/*Bhayam* & *Moha*/*Krodha* deep-dives, *Atma-apahara* in the dice hall, 14 character dossiers, *Kalyana Gunas* vs. interleaving *Trigunas*, and the *Satvika Tyaga* operational guide. |
| `mahabharata_guna_network.graphml` | Standards-compliant Cytoscape GraphML file encoding all 20 nodes, 26 directed causal/antidote edges, circuit labels, *Triguna* drivers, and *Mahabharata* case studies. |
| `mahabharata_causal_explorer.html` | Self-contained interactive visual graph explorer (filter by Binding / Pivot / Liberating circuit, highlight any of the 4 deterministic loops, live search + Reset/`Esc`, and click nodes or inspector jump-links to walk triggers, consequences, and *Mahabharata* case studies). |
| `test_mahabharata_network.py` | Unit test suite (`unittest`) validating GraphML XML schema, 20-node / 26-edge / 4-loop integrity, and 1-to-1 node/edge parity with `mahabharata_causal_explorer.html`. |

## Quick Verification
```powershell
python -m unittest mahabharata_causal_network\test_mahabharata_network.py -v
```
