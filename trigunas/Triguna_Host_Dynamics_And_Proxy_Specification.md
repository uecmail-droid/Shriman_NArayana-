# Host Triguna Dynamics, Measurable Biological Proxies & Three-Determinant Architecture

**Source:** Extracted from `@gemini/antigravity/scratch/exports/Independent_RD_Audit.md` (Prompts #22 & #25, L634–L767, L1411–L1418)  
**Program:** Siddha & Ayurveda Whole-System Computational Research Program (Post-v4.0 Expansion Track)  
**Target Module Path:** `09_Phase5_Disease_Expansion_Roadmap/Triguna_Host_Dynamics_And_Proxy_Specification.md`  
**Coupled Layers:** Domain 1 (Host Constitution / `domain1_ayurgenomics.py`), Domain 2 (Dual-Track PBPK & `gutMGene v2.0`), Domain 5 (Chronobiology / `Aushadha Sevana Kala`), and Phase 5 *Ahara*–*Vihara* / *Pathiyam* Engine  
**Governance Boundary:** Strictly sandboxed from the frozen `v4.0.0` publication baseline (`44/44` passing unit tests in `08_Phase4_Publication_And_Grant/`).

---

## 1. Epistemic & Governance Invariants

This specification formalizes *Triguna* (*Sattva*, *Rajas*, *Tamas*) host dynamics for computational systems modeling under four non-negotiable program invariants:

1. **Non-Quantifiability & Proxy Honesty Invariant:** *Sattva*, *Rajas*, and *Tamas* represent foundational, pre-material operating tendencies across nature—not isolated chemical molecules. The pipeline never claims to measure a "Sattva compound" directly; it measures **triangulated physiological, autonomic, metabolic, and behavioral shadows** cast in living systems.
2. **Strict Separation of Computational Verification from Biological Proof:** Automated verification gates enforce mathematical consistency, schema validity, and safety boundaries; clinical causality remains gated under Tiers 1–3 empirical validation.
3. **Strict Lacto-Vegetarian Charter Compliance (Gate 104):** All *Ahara* and *Anupanam* carrier mappings strictly exclude non-vegetarian or slaughter-derived materials, restricting animal-origin inputs exclusively to safe, pasteurized *Pasu* dairy transport media (e.g., A2 *Pasu Paal*, capped *Bilona Pasu Ney*, diluted *Pasu Mor*).
4. **Zero-PII Privacy Lock (Invariant 5):** Host state records store only de-identified physiological vectors and longitudinal proxy summaries.

---

## 2. Embodied Three-Strand Dynamics: Slow Baselines vs. Fast Transients

Inside a living human organism, the three *gunas* never operate in isolation; all three strands remain continuously braided, trading relative dominance across two distinct timescales.

### 2.1 Dual-Timescale State Decomposition

At any time $t$, an individual host's active functional state is represented on a strictly interior 3-simplex:

$$\mathbf{g}(t) = \bar{\mathbf{g}}(t_{\text{slow}}) + \Delta\mathbf{g}(t_{\text{fast}})$$

Subject to:

$$\mathbf{g}(t) = [g_S(t),\, g_R(t),\, g_T(t)], \quad g_S + g_R + g_T = 1, \quad g_k(t) > 0 \;\; \forall k \in \{S, R, T\}$$

* **Slow Resting Baseline ($\bar{\mathbf{g}}$ — months to years):** The entrenched physiological and cognitive attractor state reinforced by constitutional inheritance, habitual *Ahara*–*Vihara*, circadian alignment, and chronic environmental exposure.
* **Fast Transient Perturbation ($\Delta\mathbf{g}(t)$ — seconds to hours):** Acute temporary shifts triggered by meals, emotional spikes, sleep debt, or sensory stressors (e.g., a brief flare of anger followed rapidly by compassion or dullness).
* **Domain 1 Modeling Implication:** Single-timepoint host sampling conflates fast transients with resting constitution. Reclassifying a host's Domain 1 prior requires longitudinal sampling plus **perturbation-recovery latency** (how rapidly the system returns to baseline after a physiological or cognitive shock).

### 2.2 Structural Trajectories & Failure Regimes

Healthy living stability does not eliminate *Rajas* or *Tamas*; it anchors execution energy (*Rajas*) and structural rest/braking (*Tamas*) under a governing foundation of clarity and physiological fidelity (*Sattva*). When the resting baseline drifts away from that foundation, unchecked trajectories diverge into opposite terminal failure modes:

| Operating Regime | Governing Foundation | Functional Role When Anchored in Clarity | Unchecked Terminal Trajectory |
| :--- | :--- | :--- | :--- |
| **Sattvic Mode** | Truth / undistorted feedback fidelity | Homeostatic regulation, rapid stress recovery, clear perception, protective care (*Anbu* → *Karunai*) | Open stability and systemic resilience |
| **Rajasic Mode** | Restless craving, overdrive, reactive friction | Clean execution energy, metabolic mobilization, purposeful action | **Outward Overheating & Destruction:** chronic hyper-inflammation, sympathetic exhaustion, breakdown of tissue and relationships |
| **Tamasic Mode** | Avoidance, inertia, sensory fog | Deep restorative sleep, structural grounding, mechanical damping/brakes | **Inward Collapse (*Vizhchi*):** metabolic clogging, clearance failure, apathy, progressive internal degeneration |

---

## 3. Triangulated Measurable Biological Proxies & Counter-Metrics

To prevent single-metric distortion (Goodhart's Law), host regime inference requires **multi-plane triangulation** paired with **explicit counter-metrics** and **stress-recovery probes**.

| Observation Plane | Sattvic Shadow (Coherence & Recovery) | Rajasic Shadow (Heat & Overdrive) | Tamasic Shadow (Drag & Stagnation) | Mandatory Counter-Metric / Guardrail |
| :--- | :--- | :--- | :--- | :--- |
| **Autonomic & Circadian (Domain 5)** | High resting HRV; rapid post-stress vagal recovery; stable sleep-wake acrophase alignment | Low HRV; elevated sympathetic tone; restless insomnia; cortisol phase flattening | Blunted diurnal amplitude; hypersomnia or daytime lethargy; delayed sleep onset | Pair resting HR/HRV with **post-perturbation recovery time** (guards against mistaking parasympathetic collapse for calm) |
| **Metabolic & Inflammatory (Domains 1–2)** | Stable post-prandial glucose; low baseline hs-CRP; intact redox clearance (NFE2L2/KEAP1 axis) | Glycemic volatility; acid-peptic irritation; elevated pro-inflammatory cytokines (IL-6, TNF-α, NLRP3 activation) | Insulin resistance; hepatic steatosis / lipid accumulation; sluggish thyroid/metabolic clearance | Pair fasting biomarkers with **post-prandial excursion & inflammatory resolution kinetics** |
| **Gut-Microbiome & Transport (Domain 2 Track B)** | Regular transit; robust postbiotic conversion (`gutMGene v2.0`, e.g., Ellagic acid → Urolithin A, SCFA balance) | Accelerated motility, mucosal irritation, stress-induced barrier permeability | Slow transit, dysbiotic fermentation, poor luminal clearance | Pair microbial diversity with **functional metabolite output & mucosal barrier integrity** |
| **Ahara & Behavioral Execution (Phase 5G/5H)** | Fresh, measured lacto-vegetarian intake; deliberate, truthful speech; steady focus without post-task agitation | Hyper-stimulating/rushed intake; reactive speech; urgency addiction and chronic comparison | Stale/ultra-processed or late-night overeating; procrastination; withdrawal and silent resentment | Pair output volume with **error rate, subjective clarity, and next-day recovery debt** |

### 3.1 The Modern Rajas–Tamas Ping-Pong Loop (Mechanistic Rationale for *Pathiyam*)

Modern urban and digital environments systematically alternate between **daytime Rajasic escalation** (algorithmic outrage, notification fragmentation, artificial urgency, stimulant overuse) and **nighttime Tamasic collapse** (circadian disruption under artificial light, late-night ultra-processed intake, passive numbing consumption)—bypassing the Sattvic recovery zone altogether.

Within the 8-layer pipeline, this explains why classical Siddha *Pathiyam* (dietary and behavioral discipline) is modeled as an **active mechanistic co-factor** rather than optional advice: multi-herb polypharmacology cannot sustain network-level rebalancing if daily host inputs continuously drive autonomic overdrive and metabolic stagnation against the formulation.

---

## 4. Three-Factor Host Determinant Model (Genetics + Karma + Environment)

Standard biomedical models partition individual host variance into two buckets (genome and environment), leaving persistent inter-individual baseline differences unexplained—even among siblings sharing parental lineage and household upbringing. This architecture explicitly models **three distinct layers of host determination** while keeping measurable parameters cleanly separated from non-reducible priors:

| Determinant | Classical Correlate | Computational Representation | Modifiability & Role |
| :--- | :--- | :--- | :--- |
| **1. Genetic & Epigenetic Hardware** | *Beeja* / Inherited *Prakriti* & *Udal Thegi* | Quantifiable Domain 1 priors: TRISUTRA Ayurgenomics gene modules, pharmacogenomic scalars (e.g., Pitta CYP2C19 extensive-metabolizer bias), baseline receptor expression | **Starting Biological Coordinates:** sets structural predispositions and enzymatic capacities |
| **2. Prior-Birth Karmic Inheritance** | *Samskara* / *Vasana* / *Prarabdha* | Explicit **latent individual prior / random effect ($\eta_i$)** in hierarchical longitudinal modeling; never fabricated as a wet-lab biomarker | **Starting Behavioral/Constitutional Tendency:** accounts for persistent baseline variance across genetically and environmentally similar hosts |
| **3. Surroundings, *Ahara*–*Vihara* & Interactions** | *Desha*, *Kala*, *Pathiyam*, *Kayakarpam*, *Satsanga* | Time-varying forcing inputs $\mathbf{u}(t)$ acting via epigenetic expression, gut-microbiome remodeling, circadian entrainment, and neuroplasticity | **Primary Dynamic Steering Lever:** determines which inherited tendencies are amplified, quieted, or gradually re-tuned over time |

### 4.1 Baseline Evolution Rule

$$\bar{\mathbf{g}}_i(t + \Delta t) = \mathcal{F}\!\Big(\underbrace{\theta_{\text{gen}, i}}_{\text{Genetics}},\; \underbrace{\eta_{\text{karma}, i}}_{\text{Latent Prior}},\; \underbrace{\int_{t}^{t+\Delta t} \mathbf{u}_{\text{env/ahara/vihara}, i}(\tau)\, d\tau}_{\text{Sustained Steering Inputs}}\Big)$$

Initial coordinates $(\theta_{\text{gen}, i}, \eta_{\text{karma}, i})$ constrain where a host starts, while sustained *Ahara*, *Vihara*, circadian discipline, safe *Yoga* (cleared under Gate 79), and company (*Satsanga*) govern the rate and direction of slow-baseline drift.

---

## 5. Data Contract & Verification Gates (Sandboxed Phase 5 Candidates)

### 5.1 Host Triguna State Schema (`host_triguna_state.v1`)

```json
{
  "schema_version": "host_triguna_state.v1",
  "host_cohort_id": "ANON-COHORT-001",
  "epistemic_tag": "PROXY_INFERRED_NOT_DIRECT_GUNA_ASSAY",
  "slow_baseline_simplex": {
    "sattva": 0.48,
    "rajas": 0.30,
    "tamas": 0.22
  },
  "fast_transient_delta": {
    "sattva": -0.06,
    "rajas": 0.08,
    "tamas": -0.02,
    "sampling_window_minutes": 90
  },
  "triangulated_proxies": {
    "autonomic_hrv_recovery_min": 14.5,
    "circadian_caf_alignment": 1.82,
    "metabolic_hscrp_mg_l": 0.9,
    "gut_track_b_urolithin_status": "PRODUCER",
    "counter_metric_audit_passed": true
  },
  "determinant_separation": {
    "genetic_prior_source": "Domain1_TRISUTRA_CYP_Panel",
    "latent_karmic_variance_modeled": true,
    "environmental_pathiyam_adherence_score": 0.85
  },
  "safety_charter_checks": {
    "zero_pii_verified": true,
    "gate104_strict_lacto_veg_verified": true,
    "gate79_yoga_contraindications_cleared": true
  }
}
```

### 5.2 Deterministic Verification Gates

* **Gate TG-01 (Simplex Conservation & Non-Isolation Invariant):** Verifies $g_S + g_R + g_T = 1.0 \pm 10^{-6}$ and enforces $g_k > 0$ for all three strands in both $\bar{\mathbf{g}}$ and $\mathbf{g}(t)$, rejecting any state claiming complete elimination of a strand in an embodied host.
* **Gate TG-02 (Baseline vs. Transient Separation Gate):** Blocks updates to a host's permanent Domain 1 constitutional prior from any single-timepoint reading; requires a multi-day longitudinal window ($\ge 7$ days), $\ge 3$ distinct sampling days, and at least one perturbation-recovery measurement.
* **Gate TG-03 (Proxy Honesty & Counter-Metric Gate):** Requires at least three independent biological/behavioral observation planes, at least one paired counter-metric, and the explicit `PROXY_INFERRED_NOT_DIRECT_GUNA_ASSAY` metadata tag; rejects any payload claiming direct chemical assay of a *Guna* or encoding karmic variance as a fabricated lab marker.
* **Gate TG-04 (Program Charter Inheritance Gate):** Enforces `zero_pii_verified == true`, Gate 104 strict lacto-vegetarian compliance across all *Ahara*/*Anupanam* hooks, and Gate 79 *Yoga*/*Pranayama* safety clearance before linking host recommendations to downstream `siddha_verifier` outputs.

---

## Appendix A: Three-Tower Behavioral Architecture for Qualitative Host Auditing

### A.1 Purpose & Audit Boundary
This qualitative behavioral map serves strictly as a longitudinal complement to the Section 3 biological proxies—never as a replacement for physiological markers or clinical triage.

### A.2 Floor-by-Floor Behavioral Comparison Matrix

| Level | Sattvic Building (Clarity) | Rajasic Building (Heat & Motion) | Tamasic Building (Weight & Shadow) |
| :--- | :--- | :--- | :--- |
| **Foundation** | Truth (*Unmai*) — undistorted sight | Craving & Ego (*Aasai* / *Ahangaram*) | Avoidance & Fog (*Ariyaamai* / *Mayakkam*) |
| **Ground Floor** | *Anbu* — spacious, unforced love for life | Compulsive Drive (*Veri*) | Inertia (*Sombal* / *Mandham*) |
| **Second Floor** | *Paasam* — loyal, protective care without chains | Possessive *Patru* — conditional control | Blind Clinging (*Kuruttu Paasam*) — enabling out of fear |
| **Third Floor** | *Nesam* — tender warmth and unguarded friendship | Rivalry (*Potti* / *Poramai*) | Indifference (*Alatchiyam*) |
| **Upper Floors** | Forbearance (*Porumai*), gratitude (*Nandri*), humility (*Adakkam*) | Anger (*Kovam*), impatience, boastfulness, anxiety | Stubbornness (*Pidivaadham*), apathy, self-pity, silent grudges |
| **Terminal Summit** | ***Karunai*** — open roof; universal compassion with clear sight | **Total Destruction** — outward explosion tearing apart world and self | **Total Inward *Vizhchi*** — silent vertical implosion under dead weight |

### A.3 Qualitative Host Audit Heuristics
1. **Truth-to-*Anbu* Verification:** Audit whether stated clarity produces *Anbu* and patience over time rather than coldness or pride.
2. **Bridge-Crossing Detection:** Catch early drift when protective *Paasam* shifts into Rajasic control (*Patru*) or Tamasic enabling (*Kuruttu Paasam*).
3. **Subordinated Machinery Check:** Separate healthy subordinated Rajas (clean execution) and Tamas (restorative sleep/brakes) from unanchored drift.
4. **Longitudinal Window Discipline:** Evaluate multi-week resting baselines rather than brief transient spikes (aligned with Gates TG-01 and TG-02).
