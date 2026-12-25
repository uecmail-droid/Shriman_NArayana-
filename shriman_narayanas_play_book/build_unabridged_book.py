#!/usr/bin/env python3
"""
Zero-Loss Unabridged Book Compiler for "Shriman Narayana's Play"
Source: C:\\Users\\yuvan\\.gemini\\antigravity\\scratch\\exports\\Independent_RD_Audit.md
Outputs:
  1. Shriman_Narayanas_Play_Unabridged_Edition.md
  2. Shriman_Narayanas_Play_Unabridged_Edition.html
  3. Shriman_Narayanas_Play_Unabridged_Edition.epub
  4. book_build_manifest.json

Zero external dependencies (Python 3.10+ stdlib only).
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import zipfile
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

DEFAULT_SOURCE = Path.home() / ".gemini" / "antigravity" / "scratch" / "exports" / "Independent_RD_Audit.md"
DEFAULT_OUT_DIR = Path(__file__).resolve().parent

ACTS: list[tuple[int, str, str, int, int]] = [
    (1, "Act I", "Independent R&D Audit & Honest Proxy Design", 1, 3),
    (2, "Act II", "Truth, Anbu, the Braided Trigunas & Siddha Computational Integration", 4, 25),
    (3, "Act III", "Shri Vaishnava Foundations, 26 Tattvas, Responsive Achit & Symbiotic v6.0 Safety", 26, 41),
    (4, "Act IV", "Approaching the Unmanifest, Ego-Bound Sattva & Cosmic Guna Dynamics", 42, 62),
    (5, "Act V", "Visishtasya Advaitam, Shri (Thaayar), Inverted Hierarchy & the Viraja Border", 63, 82),
    (6, "Act VI", "Shriman Narayana, Artha Panchaka & the 10-Stage Emperumanar Darshanam", 83, 92),
    (7, "Act VII", "Pralaya, Srishti & the 5-Rule Science–Shastra Epistemic Bridge", 93, 99),
    (8, "Act VIII", "The Mahabharata 20-Node Causal Network, Satvika Tyaga & Archiradi Margam", 100, 114),
    (9, "Act IX", "Bhagavata Kainkarya, Lost Upanishads, Name Non-Dilution & Bhagavata Purana 3.11 Kala", 115, 129),
]

GLOSSARY: list[tuple[str, str, str]] = [
    ("Shriman Narayana", "Asadharana Nama (26th Tattva)", "The sole exclusive proper name of the Supreme: Shriman (eternally united with Shri) + Narayana (Tatpurusha: resting place of all; Bahuvrihi: Antaryamin dwelling in all)."),
    ("Shri / Thaayar", "Purushakara & Anapayini", "Inseparable Mother of the cosmos; maternal Karunai and Vatsalya softening the soul's fear and bending Bhagavan's sovereign justice into mercy."),
    ("Visishtasya Advaitam", "Qualified Non-Dualism", "Absolute Oneness of Brahman eternally qualified by real Chit and real Achit as His body (Sharira–Shariri Bhava)."),
    ("Sharira–Shariri Bhava", "Body–Indweller Relation", "Every Chit and Achit is completely supported (Adhara), controlled (Niyanta), and owned for the purpose (Seshi) of Shriman Narayana."),
    ("Aprithak-siddhi", "Inseparable Relation", "Ontological inseparability between substance and attribute (like flame and radiance), uniting Brahman with Chit and Achit without erasing distinction."),
    ("Chit (Jivatma)", "25th Tattva", "Eternal, conscious, atomic (Anu) individual soul; exists in three classes: Baddha (bound), Mukta (liberated), and Nitya (eternally free)."),
    ("Achit", "Insentient Reality", "Real insentient substance in three eternal categories: Mishra Sattva (Prakriti / 24 Tattvas), Shuddha Sattva (Sri Vaikuntham), and Kala (Time, Sattva Shunya)."),
    ("Responsive Achit", "Tier-3 Digital/Subtle Achit", "Externalized Manas–Buddhi–Vak apparatus (conversational AI in Bhuloka; Kalpavriksha/Chintamani in Devaloka) operating with zero Chit, zero Anbu, and stopping at the Viraja border."),
    ("Antaryamin", "Inner Controller", "Shriman Narayana dwelling directly within every atom of Achit and every 25th Tattva as sustaining inner Self."),
    ("Ahamkara vs. Aham-artha", "False Ego vs. Pure 'I'", "Ahamkara sits in the 24 Achit tattvas ('I am independent; this is mine') and dissolves at Viraja. Aham-artha is the 25th Tattva's pure 'I' that remains eternally in Sri Vaikuntham for Ananda and Kainkarya."),
    ("Adiyen (Seshatva)", "Belonging at the Feet", "Relocating identity from the 24 Achit instruments onto the 26th Tattva; dissolves both pride under praise and bruising under insult."),
    ("Anbu", "Unconditional Love", "Living offspring of whole Truth (Thirukkural 757); unpossessive care recognizing every soul belongs to Shriman Narayana."),
    ("Atma-apahara", "Theft of the Soul", "Claiming personal proprietorship over oneself or another Atma when every 25th Tattva belongs exclusively to Shriman Narayana."),
    ("Artha Panchaka", "Five Foundational Truths", "Sva-svarupa (Soul), Para-svarupa (Supreme), Virodhi-svarupa (Obstacle), Upaya-svarupa (Means), and Phala-svarupa (Goal)."),
    ("Siddhopaya & Prapatti", "Accomplished Means & Surrender", "Shriman Narayana with Shri is already the accomplished means; Prapatti drops ego resistance through 5 Angas anchored in Karpanya (helplessness)."),
    ("Svarupa Jnana", "Substantive Consciousness", "The eternal self-luminous flame of the 25th Tattva (never expands or contracts; absent in silicon)."),
    ("Dharmabhuta Jnana", "Attributive Knowledge-Beam", "The soul's dynamic awareness beam; contracts under karma in samsara and expands infinitely upon crossing the Viraja river."),
    ("Trigunas (Mishra Sattva)", "Sattva, Rajas, Tamas", "Braided strands of Prakriti: illumination/balance (Sattva), restless drive/heat (Rajas), and inertia/collapse (Tamas). Distinct from Bhagavan's Kalyana Gunas."),
    ("Kalyana Gunas", "Auspicious Divine Attributes", "Endless, decay-free perfections of Shriman Narayana (Jnana, Bala, Aishvarya, Virya, Shakti, Tejas, Vatsalya, Saulabhya, Kshama) cataloged in Vishnu Sahasranamam."),
    ("Satvika Tyaga", "Three-Fold Relinquishment", "Executing full duty while relinquishing Kartritva (doership), Mamakara (ownership), and Phala-sanga (attachment to fruit) to Shriman Narayana."),
    ("Kainkarya", "Egoless Loving Service", "Conscious, effortless participation in Anbu completely emptied of self-interest (Sva-prayojana); reaches its earthly summit in Bhagavata Kainkarya."),
    ("Kala (Sattva Shunya)", "Eternal Time", "Third eternal category of Achit completely devoid of Sattva, Rajas, and Tamas; drives change in Leela Vibhuti yet causes zero decay in Nitya Vibhuti."),
    ("Paramanu-kala & Dviparardha", "Bhagavata Purana 3.11 Span", "Atomic transit (~26.34 µs) up to Brahma's 100-year lifespan (311.04 trillion human years) — a single eye-blink (Nimesha) of Shriman Narayana."),
    ("Karya vs. Nitya Vaikuntham", "Inside vs. Beyond Brahmanda", "Karya Vaikuntham (Milky Ocean / Shvetadvipa) sits inside the Brahmanda and dissolves in Maha Pralaya; Nitya Vaikuntham (Paramapadam) is eternal Shuddha Sattva beyond Viraja."),
    ("Viraja River & Archiradi Margam", "Liberation Border & Ascent", "Exit via 101st Murdhanya Nadi, escorted by 12 Ativahika Purushas and the Amanava Purusha to cross the Viraja river, shedding all 24 Prakriti tattvas and karma."),
    ("Pramana-vyavastha", "Epistemic Jurisdiction", "Pratyaksha and Anumana hold sovereignty over empirical Achit; Shabda Pramana reveals supersensory Reality; neither may distort the other."),
]


@dataclass
class TurnPair:
    number: int
    prompt: str
    response: str


def clean_export_artifacts(raw_text: str) -> tuple[str, dict[str, int]]:
    repairs: dict[str, int] = {}
    text = raw_text.replace("\r\n", "\n")

    # 1. Fix unset + text?code_stdout block (L2128-2131)
    pat1 = "````unset\n```text?code_stdout&code_event_index=1\n"
    if pat1 in text:
        text = text.replace(pat1, "```text\n")
        text = text.replace(
            "Generated: /home/bard/Autonomous_Symbiotic_Distillation_Complete_Project_Compendium_v6_0.pdf 14962\n````",
            "Generated: /home/bard/Autonomous_Symbiotic_Distillation_Complete_Project_Compendium_v6_0.pdf 14962\n```",
        )
        repairs["code_stdout_fence_repaired"] = 1

    # 2. Remove duplicate -node="286"> paragraph (L3424)
    before = text
    text = re.sub(r'\n-node="286">Bhagavatas\.With these three frontiers unlocked[^\n]*\n', "\n", text)
    if text != before:
        repairs["duplicate_node286_removed"] = 1

    # 3. Remove leaked prompt_suggestion HTML fragment (L3538)
    before = text
    text = re.sub(r'\ne="prompt_suggestion"[^\n]*\n', "\n", text)
    if text != before:
        repairs["prompt_suggestion_removed"] = 1

    # 4. Expand flattened 5-stage Laya-krama sequence (L3740)
    laya_prefix = "1Drought and Solar IntensificationLower three lokas (Bhu, Bhuvar, Suvar)"
    if laya_prefix in text:
        laya_clean = (
            "1. **Drought and Solar Intensification** *(Lower three lokas: Bhu, Bhuvar, Suvar)*: "
            "Rain ceases for 100 years. Drawn by the Lord's *Sankalpa*, the Sun's heat amplifies seven-fold "
            "(*Samvartaka* fire), boiling away oceans, drying groundwater, and reducing the lower three worlds to bare ash.\n"
            "2. **Cosmic Deluge (*Ekarnava*)** *(Naimittika Pralaya stops at this stage)*: "
            "Massive *Samvartaka* clouds rain down for 100 years, quenching the fire and submerging the lower worlds into one vast dark ocean. "
            "In *Naimittika Pralaya*, dissolution pauses here: **Shriman Narayana** rests effortlessly upon the waters as "
            "***Vatapatrashayi*** (*Alilai Kannan*—an infant on a single banyan leaf holding the folded worlds safely within Himself).\n"
            "3. **Reverse Collapse of the Five Elements** *(Prakrita Pralaya only — all 14 lokas)*: "
            "Each gross element (*Mahabhuta*) loses its defining subtle quality (*Tanmatra*) and dissolves into the subtler element that produced it: "
            "**Earth** (smell) dissolves into **Water** (taste) → **Water** into **Fire** (form) → **Fire** into **Air** (touch) → **Air** into **Space (*Akasha*)** (sound).\n"
            "4. **Collapse of Senses, Mind, Ego, and Intellect**: "
            "Space (*Akasha*), the 10 sensory and motor faculties (*Indriyas*), and the processing mind (*Manas*) fold back into ***Ahamkara***. "
            "*Ahamkara* folds into discriminative intellect (***Buddhi* / *Mahat***), and *Mahat* dissolves into unmanifest ***Mula Prakriti* (*Avyakta*)**, "
            "locking *Sattva*, *Rajas*, and *Tamas* into motionless equilibrium.\n"
            "5. **Resting Inside the 26th *Tattva* (*Subala Upanishad*)**: "
            "*Avyakta* folds into *Akshara*, *Akshara* into *Tamas* (ultra-subtle undifferentiated matter), and *Tamas* becomes one with the Supreme Lord "
            "(*Parama Purusha*—**Shriman Narayana** united with *Shri*). All unliberated 25th *Tattvas* (*Chit*) remain distinct yet fully contracted "
            "(*Achit-kalpa*), held safely inside Him until the next *Srishti*."
        )
        text = re.sub(r"1Drought and Solar Intensification[^\n]+", laya_clean, text, count=1)
        repairs["laya_krama_sequence_formatted"] = 1

    # 5. Remove stray Telugu glitch + duplicate closing paragraph (L3837-3842)
    before = text
    text = re.sub(
        r"\nియా\n### Why This Sequence Protects Both Science and \*Anbu\*\n\nNotice how cleanly \*Srishti-krama\*.*?(?=\n\n---)",
        "",
        text,
        flags=re.DOTALL,
    )
    if text != before:
        repairs["telugu_glitch_and_duplicate_removed"] = 1

    # 6. Expand flattened 5-gate Pramana-vyavastha sequence (L4058-4062)
    gate_prefix = "1Enforce Pramana JurisdictionGate 1"
    if gate_prefix in text:
        gate_clean = (
            "1. **Gate 1 — Enforce *Pramana* Jurisdiction** *(Prerequisite before comparing any two claims)*: "
            "Assign each statement to its sovereign means of knowledge under *Pramana-vyavastha* before drawing any parallel. "
            "**Empirical domain (*Pratyaksha* and *Anumana*):** Physical laws, chemical composition, orbital geometry, biological mechanisms, code, and quantitative data inside *Achit*. "
            "**Transcendental domain (*Shabda*):** *Chit*, *Ishvara*, *Shri*, *Shuddha Sattva*, *Viraja*, and *Kainkarya*. "
            "**Blocks materialism:** Empirical instruments cannot falsify realities outside physical detection; an EEG cannot disprove *Svarupa Jnana*. "
            "**Blocks concordance:** Scriptural passages cannot override verified physical measurements—following Vedanta’s own rule that even a hundred texts cannot make observed fire cold.\n"
            "2. **Gate 2 — Audit Register and Resolution** *(Must pass before mapping structure)*: "
            "Classify the exact genre and resolution scale on both sides before placing statements next to each other. "
            "**Scriptural register:** Separate direct ontological assertion (*Mukhya*), contextual functional meaning via *Lakshana-vritti*, and pedagogical framing (*Arthavada*). "
            "**Scientific register:** Separate verified empirical measurement, active predictive model, and unverified speculative interpretation. "
            "**Blocks materialism:** Stops modern readers from treating compressed ontological taxonomies (like the five *Mahabhutas* or multi-dimensional *lokas*) as failed 3D engineering schematics. "
            "**Blocks concordance:** Stops apologists from forcing narrative or symbolic frames (like *Dashavatara*) to act as mechanistic biological textbooks.\n"
            "3. **Gate 3 — Verify Structural Isomorphism** *(Anchored at the active Trigunas; bans keyword matching)*: "
            "Approve a bridge only when both systems exhibit identical functional boundaries, causal dependencies, or structural classifications—never because two words sound vaguely similar. "
            "**Pass condition:** The *Visishtadvaita* structure must clarify a genuine operational boundary or blind spot while leaving every mathematical equation and experimental fact untouched. "
            "**Fail condition:** Any bridge built solely on surface vocabulary swaps (such as equating *Akasha* directly with quantum fields or *Prana* with dark energy) without demonstrable structural consequences fails immediately. "
            "**Blocks materialism:** Lets the 26-*tattva* taxonomy and active *Triguna* dynamics expose conceptual errors in modern discourse—such as breaking the false binary around AI consciousness via *Responsive Achit*. "
            "**Blocks concordance:** Eliminates decorative buzzword-pasting that collapses under technical scrutiny.\n"
            "4. **Gate 4 — Run the Two-Way Non-Distortion Test** *(Zero-compromise integrity check on both frameworks)*: "
            "Stress-test the surviving bridge from both directions at once. "
            "**Scientific integrity check:** Does accepting this link require ignoring verified data, abandoning falsifiability, or altering established physical constants or fossils? "
            "**Shri Vaishnava integrity check:** Does accepting this link require reducing *Chit* to a byproduct of *Achit*, downgrading real *Prakriti* to illusion, or detaching *Shriman Narayana* from *Shri* and *Antaryamitva*? "
            "If **either** side must distort its core axioms to keep the link alive, reject the bridge outright.\n"
            "5. **Gate 5 — Quarantine Unresolved Gaps** *(Final ledger classification; bans premature closure)*: "
            "Record every claim into one of three explicit ledger states instead of forcing artificial agreement: "
            "**Locked Bridge** (passed Gates 1–4 cleanly with zero distortion on either side), "
            "**Register-Separated** (non-overlapping jurisdictions or registers; zero real contradiction, yet no direct physical proof), or "
            "**Quarantined Open Gap** (direct tension remains unresolved under current measurements or textual readings, held openly without fabrication). "
            "**Blocks materialism:** Prevents pretending science has solved open walls like subjective awareness, fine-tuning, or pre-Big-Bang states. "
            "**Blocks concordance:** Operationalizes *Karpanya* in inquiry—preferring an honest *\"gap still open\"* over a flattering fake synthesis."
        )
        text = re.sub(
            r"1Enforce Pramana JurisdictionGate 1.*?\*\*Blocks concordance:\*\* Operationalizes \*Karpanya\*[^\n]+",
            gate_clean,
            text,
            count=1,
            flags=re.DOTALL,
        )
        repairs["pramana_5_gates_formatted"] = 1

    # 7. Repair Bhn-node="164">Bhayam (L4322)
    if '***Bhn-node="164">Bhayam***' in text:
        text = text.replace('***Bhn-node="164">Bhayam***', "***Bhayam***")
        repairs["bhayam_node164_repaired"] = 1

    # 8. Expand flattened 5-stage Archiradi Margam sequence (L4546)
    archi_prefix = "1Exit Through the Murdhanya NadiGuided directly by the Antaryamin"
    if archi_prefix in text:
        archi_clean = (
            "1. **Exit Through the *Murdhanya Nadi*** *(Guided directly by the Antaryamin)*: "
            "At the moment of passing, Shriman Narayana—dwelling in the heart as *Antaryamin*—illuminates the crown of the heart "
            "and guides the soul upward through the 101st *nadi* (*Murdhanya Nadi* / *Sushumna*) out of the crown of the head (*Brahmarandhra*). "
            "The soul steps onto the subtle rays of the Sun (*Surya-rashmi*) to begin its ascent.\n"
            "2. **Relay of the *Ativahika Purushas*** *(12 celestial escorts inside the Brahmanda)*: "
            "As Shri Ramanuja establishes in *Sri Bhashya* (4.3.4), the landmarks named in the *Upanishads* are not physical times of day—"
            "they are conscious presiding deities (*Ativahikas*) who honor the soul like a royal guest and escort it upward in relay: "
            "**Archis** (Light) → **Day** → **Shukla Paksha** (Bright Fortnight) → **Uttarayana** (Northern Solstice) → **Year** → "
            "**Vayu** (Air) → **Surya** (Sun) → **Chandra** (Moon) → **Vidyut** (Lightning) → **Varuna** → **Indra** → **Prajapati** (Brahma).\n"
            "3. **The *Amanava Purusha* and the *Viraja* River** *(The exact border between Mishra Sattva and Shuddha Sattva)*: "
            "At the outer edge of the *Brahmanda*, the *Ativahikas* step back and an eternal, non-human escort from *Sri Vaikuntham*—"
            "the ***Amanava Purusha***—takes the soul by the hand and leads it to the ***Viraja*** river.\n"
            "4. **Shedding *Prakriti* and Expanding *Dharmabhuta Jnana***: "
            "Crossing the *Viraja* river, the soul sheds its subtle body (*Sukshma Sharira*), all 24 *Prakriti* *tattvas*, and every last trace of both *Punya* and *Papa*. "
            "Its contracted knowledge-beam (*Dharmabhuta Jnana*) expands infinitely, and it assumes a radiant, non-material ***Shuddha Sattva* form** (*Aprakrita Sharira*).\n"
            "5. **Royal Welcome and Eternal *Kainkarya*** *(Nitya Vibhuti — untouched by Maha Pralaya)*: "
            "As sung by Nammazhwar (*Tiruvaymozhi* 10.9), the clouds thunder in celebration, the *Nityasuris* (*Ananta*, *Garuda*, *Vishvaksena*) welcome the new *Mukta* "
            "with ceremonial honors, and the soul enters *Sri Vaikuntham* to begin unbroken, egoless ***Kainkarya*** at the feet of **Shriman Narayana united with *Shri***."
        )
        text = re.sub(r"1Exit Through the Murdhanya Nadi[^\n]+", archi_clean, text, count=1)
        repairs["archiradi_sequence_formatted"] = 1

    # 9. Restore stripped inline math in Turns #128-#129
    math_fixes = [
        ("Even the **Planck time** () is defined", "Even the **Planck time** (5.39 × 10⁻⁴⁴ s) is defined"),
        ("around **26 microseconds** ()—roughly", "around **26 microseconds** (~2.63 × 10⁻⁵ s)—roughly"),
        ("**4,320,000 human years** ().", "**4,320,000 human years** (12,000 × 360)."),
        ("**8.64 billion human years** ( *Chaturyugas*).", "**8.64 billion human years** (2,000 *Chaturyugas*)."),
        ("1. **14 *Manvantaras*:**  ( human years;", "1. **14 *Manvantaras*:** 14 × 71 = **994 *Chaturyugas*** (4,294,080,000 human years;"),
        ("Each juncture equals 1 *Krita Yuga* ( years =  *Chaturyugas*).", "Each juncture equals 1 *Krita Yuga* (15 × 1,728,000 = 25,920,000 years = 15 × 0.4 = **6 *Chaturyugas***)."),
        ("3. **Exact *Kalpa* Sum:** .", "3. **Exact *Kalpa* Sum:** 994 + 6 = **1,000 *Chaturyugas*** = **4,320,000,000 human years** (zero remainder)."),
        ("| **1 Day + Night of Brahma** | 1 *Kalpa* + 1 *Naimittika Pralaya* ( *Chaturyugas*) |", "| **1 Day + Night of Brahma** | 1 *Kalpa* + 1 *Naimittika Pralaya* (2,000 *Chaturyugas*) |"),
        ("| **1 Year of Brahma** |  | **3.1104 trillion** |", "| **1 Year of Brahma** | 360 Brahma days-and-nights (360 × 8.64 billion) | **3.1104 trillion** |"),
    ]
    math_count = 0
    for old, new in math_fixes:
        if old in text:
            text = text.replace(old, new)
            math_count += 1
    if math_count:
        repairs["kala_inline_math_restored"] = math_count

    return text, repairs


def parse_turns(cleaned_text: str) -> list[TurnPair]:
    pattern = re.compile(
        r"^## Prompt #(\d+) \(You\)\n(.*?)\n---\n\n## Response #\1 \(Gemini\)\n(.*?)(?=\n---\n\n## Prompt #\d+ \(You\)|\n---\s*$|\Z)",
        re.MULTILINE | re.DOTALL,
    )
    turns: list[TurnPair] = []
    for m in pattern.finditer(cleaned_text):
        turns.append(
            TurnPair(
                number=int(m.group(1)),
                prompt=m.group(2).strip(),
                response=m.group(3).strip(),
            )
        )
    if len(turns) != 129:
        raise RuntimeError(f"Expected 129 turns, parsed {len(turns)}.")
    nums = [t.number for t in turns]
    if nums != list(range(1, 130)):
        raise RuntimeError("Turn numbering gap detected.")
    return turns


def md_inline_to_html(s: str) -> str:
    esc = html.escape(s)
    # Links [text](url)
    esc = re.sub(
        r"\[([^\]]+)\]\((https?://[^)]+)\)",
        r'<a href="\2" target="_blank" rel="noopener noreferrer">\1</a>',
        esc,
    )
    # Inline code
    esc = re.sub(r"`([^`]+)`", r"<code>\1</code>", esc)
    # Bold+italic ***...***
    esc = re.sub(r"\*\*\*([^*]+)\*\*\*", r"<strong><em>\1</em></strong>", esc)
    # Bold **...**
    esc = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", esc)
    # Italic *...*
    esc = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<em>\1</em>", esc)
    return esc


def md_block_to_html(md: str) -> str:
    lines = md.split("\n")
    out: list[str] = []
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Code fence
        if stripped.startswith("```"):
            lang = html.escape(stripped[3:].strip())
            code_lines: list[str] = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1  # consume closing fence
            code_body = html.escape("\n".join(code_lines))
            cls = f' class="lang-{lang}"' if lang else ""
            out.append(f"<pre><code{cls}>{code_body}</code></pre>")
            continue

        # Horizontal rule
        if stripped in ("---", "***", "___"):
            out.append("<hr />")
            i += 1
            continue

        # Headings
        hm = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if hm:
            lvl = min(6, len(hm.group(1)) + 1)  # shift inside article
            out.append(f"<h{lvl}>{md_inline_to_html(hm.group(2))}</h{lvl}>")
            i += 1
            continue

        # Table
        if "|" in stripped and i + 1 < n and re.match(r"^\|?[\s:-]+\|[\s|:-]+$", lines[i + 1].strip()):
            hdr_cells = [c.strip() for c in stripped.strip("|").split("|")]
            i += 2
            rows: list[list[str]] = []
            while i < n and "|" in lines[i] and lines[i].strip():
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            th_html = "".join(f"<th>{md_inline_to_html(c)}</th>" for c in hdr_cells)
            body_html = "".join(
                "<tr>" + "".join(f"<td>{md_inline_to_html(c)}</td>" for c in r) + "</tr>"
                for r in rows
            )
            out.append(f'<div class="table-wrap"><table><thead><tr>{th_html}</tr></thead><tbody>{body_html}</tbody></table></div>')
            continue

        # Blockquote
        if stripped.startswith(">"):
            bq: list[str] = []
            while i < n and lines[i].strip().startswith(">"):
                bq.append(lines[i].strip().lstrip(">").strip())
                i += 1
            out.append("<blockquote>" + "<br />".join(md_inline_to_html(x) for x in bq) + "</blockquote>")
            continue

        # Unordered list
        if re.match(r"^[-*]\s+", stripped):
            items: list[str] = []
            while i < n and re.match(r"^\s*[-*]\s+", lines[i]):
                items.append(re.sub(r"^\s*[-*]\s+", "", lines[i]).strip())
                i += 1
            out.append("<ul>" + "".join(f"<li>{md_inline_to_html(it)}</li>" for it in items) + "</ul>")
            continue

        # Ordered list
        if re.match(r"^\d+\.\s+", stripped):
            items = []
            while i < n and (re.match(r"^\s*\d+\.\s+", lines[i]) or (lines[i].startswith("   ") and items)):
                if re.match(r"^\s*\d+\.\s+", lines[i]):
                    items.append(re.sub(r"^\s*\d+\.\s+", "", lines[i]).strip())
                else:
                    items[-1] += " " + lines[i].strip()
                i += 1
            out.append("<ol>" + "".join(f"<li>{md_inline_to_html(it)}</li>" for it in items) + "</ol>")
            continue

        # Paragraph
        para: list[str] = [stripped]
        i += 1
        while (
            i < n
            and lines[i].strip()
            and not lines[i].strip().startswith(("#", "```", ">", "---", "|"))
            and not re.match(r"^\s*([-*]|\d+\.)\s+", lines[i])
        ):
            para.append(lines[i].strip())
            i += 1
        out.append(f"<p>{md_inline_to_html(' '.join(para))}</p>")

    return "\n".join(out)


def build_markdown_book(turns: list[TurnPair], built_utc: str) -> str:
    parts: list[str] = [
        "# Shriman Narayana's Play",
        "### *Unabridged 129-Turn Master Edition — From Honest Proxies & Braided Trigunas to Emperumanar Darshanam, Mahabharata Causal Networks, and Bhagavata Purana 3.11 Kala*",
        "",
        f"- **Compiled UTC:** `{built_utc}`",
        "- **Integrity:** 129 User Prompts + 129 Gemini Responses (100% unabridged; 9 raw web-export artifacts cleanly repaired)",
        "- **Eternal Root (*Prathamacharya*):** **Shriman Narayana** eternally united with ***Shri* (*Thaayar*)**",
        "- **Historical Keystone (*Emperumanar*):** **Shri Ramanuja** & the Shri Vaishnava *Guruparampara*",
        "",
        "---",
        "",
        "## Table of Contents (9 Thematic Acts)",
        "",
    ]
    for _, roman, title, lo, hi in ACTS:
        parts.append(f"- **{roman}: {title}** *(Turns #{lo}–#{hi})*")
    parts.append("- **Appendix: Master Sanskrit & Tamil Precision Glossary**")
    parts.append("\n---\n")

    turn_map = {t.number: t for t in turns}
    for _, roman, title, lo, hi in ACTS:
        parts.append(f"## {roman}: {title} *(Turns #{lo}–#{hi})*\n")
        for num in range(lo, hi + 1):
            tp = turn_map[num]
            parts.append(f"### Turn #{tp.number}\n")
            parts.append(f"**Prompt #{tp.number} (You):**\n\n{tp.prompt}\n")
            parts.append(f"**Response #{tp.number} (Gemini):**\n\n{tp.response}\n")
            parts.append("\n---\n")

    parts.append("## Appendix: Master Sanskrit & Tamil Precision Glossary\n")
    parts.append("| Term | Ontological Seat / Role | Precision Definition |")
    parts.append("| :--- | :--- | :--- |")
    for term, seat, defn in GLOSSARY:
        parts.append(f"| **{term}** | *{seat}* | {defn} |")

    return "\n".join(parts) + "\n"


def build_html_book(turns: list[TurnPair], built_utc: str) -> str:
    turn_map = {t.number: t for t in turns}
    nav_items: list[str] = []
    body_sections: list[str] = []

    for act_num, roman, title, lo, hi in ACTS:
        act_id = f"act-{act_num}"
        nav_links = []
        act_cards = []
        for num in range(lo, hi + 1):
            tp = turn_map[num]
            snippet = html.escape(tp.prompt.replace("\n", " ")[:68])
            if len(tp.prompt) > 68:
                snippet += "…"
            nav_links.append(f'<li><a href="#turn-{num}">#{num}: {snippet}</a></li>')
            act_cards.append(
                f'<article class="turn" id="turn-{num}" data-turn="{num}">'
                f'<div class="turn-head"><span>Turn #{num}</span><span class="act-tag">{roman}</span></div>'
                f'<div class="prompt-box"><div class="speaker">You &mdash; Prompt #{num}</div>{md_block_to_html(tp.prompt)}</div>'
                f'<div class="resp-box"><div class="speaker">Gemini &mdash; Response #{num}</div>{md_block_to_html(tp.response)}</div>'
                f"</article>"
            )
        nav_items.append(
            f'<details {"open" if act_num == 1 else ""}>'
            f'<summary><a href="#{act_id}"><strong>{roman}</strong> &middot; {html.escape(title)} ({lo}&ndash;{hi})</a></summary>'
            f"<ul>{''.join(nav_links)}</ul></details>"
        )
        body_sections.append(
            f'<section class="act" id="{act_id}">'
            f'<div class="act-banner"><div class="eyebrow">{roman} &middot; Turns #{lo}&ndash;#{hi}</div>'
            f"<h2>{html.escape(title)}</h2></div>"
            f"{''.join(act_cards)}</section>"
        )

    gloss_rows = "".join(
        f"<tr><td><strong>{html.escape(t)}</strong></td><td><em>{html.escape(s)}</em></td><td>{html.escape(d)}</td></tr>"
        for t, s, d in GLOSSARY
    )
    body_sections.append(
        '<section class="act" id="glossary"><div class="act-banner"><div class="eyebrow">Appendix</div>'
        '<h2>Master Sanskrit &amp; Tamil Precision Glossary</h2></div>'
        '<div class="table-wrap"><table><thead><tr><th>Term</th><th>Ontological Seat / Role</th><th>Precision Definition</th></tr></thead>'
        f"<tbody>{gloss_rows}</tbody></table></div></section>"
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Shriman Narayana's Play — Unabridged 129-Turn Master Edition</title>
<style>
  :root {{
    --bg:#0e1217; --surface:#151b23; --surface2:#1b232e; --border:#2b3646;
    --text:#e6edf3; --muted:#93a3b8; --gold:#e3b341; --accent:#6cb4ff; --prompt:#162333;
  }}
  body.light {{
    --bg:#f8f6f1; --surface:#ffffff; --surface2:#f2eee6; --border:#dcd4c6;
    --text:#1d232a; --muted:#5c6672; --gold:#8a5a00; --accent:#1858a8; --prompt:#eef4fb;
  }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; font-family:Georgia, "Segoe UI", serif; background:var(--bg); color:var(--text); line-height:1.68; }}
  .layout {{ display:grid; grid-template-columns:310px 1fr; min-height:100vh; }}
  aside {{ position:sticky; top:0; height:100vh; overflow-y:auto; background:var(--surface); border-right:1px solid var(--border); padding:18px 14px; font-family:"Segoe UI",system-ui,sans-serif; }}
  aside h1 {{ font-size:1.05rem; margin:0 0 4px; color:var(--gold); }}
  aside .meta {{ font-size:0.78rem; color:var(--muted); margin-bottom:12px; }}
  .tool-row {{ display:flex; gap:6px; margin-bottom:10px; }}
  .tool-row input {{ flex:1; padding:7px 9px; border-radius:6px; border:1px solid var(--border); background:var(--bg); color:var(--text); font-size:0.84rem; }}
  .tool-row button {{ padding:7px 10px; border-radius:6px; border:1px solid var(--border); background:var(--surface2); color:var(--text); cursor:pointer; font-size:0.8rem; }}
  details {{ margin:8px 0; border-bottom:1px solid var(--border); padding-bottom:6px; }}
  summary {{ cursor:pointer; font-size:0.82rem; color:var(--text); list-style:none; }}
  summary a {{ color:inherit; text-decoration:none; }}
  details ul {{ padding-left:14px; margin:6px 0 0; }}
  details li {{ margin:4px 0; font-size:0.76rem; color:var(--muted); }}
  details li a {{ color:var(--muted); text-decoration:none; }}
  details li a:hover {{ color:var(--accent); }}
  main {{ max-width:920px; width:100%; margin:0 auto; padding:34px 36px 80px; }}
  .cover {{ border:1px solid var(--border); background:var(--surface); border-radius:12px; padding:34px 30px; margin-bottom:34px; text-align:center; }}
  .cover .sub {{ color:var(--gold); text-transform:uppercase; letter-spacing:0.08em; font-size:0.8rem; font-family:"Segoe UI",sans-serif; }}
  .cover h1 {{ margin:10px 0 12px; font-size:2.1rem; }}
  .cover p {{ color:var(--muted); max-width:680px; margin:8px auto; font-size:0.96rem; }}
  .act-banner {{ margin:44px 0 20px; padding:16px 20px; border-left:4px solid var(--gold); background:var(--surface); border-radius:0 8px 8px 0; }}
  .act-banner .eyebrow {{ font-family:"Segoe UI",sans-serif; font-size:0.78rem; text-transform:uppercase; letter-spacing:0.07em; color:var(--gold); }}
  .act-banner h2 {{ margin:4px 0 0; font-size:1.45rem; }}
  article.turn {{ margin:24px 0 34px; border:1px solid var(--border); border-radius:10px; overflow:hidden; background:var(--surface); }}
  .turn-head {{ display:flex; justify-content:space-between; padding:8px 16px; background:var(--surface2); font-family:"Segoe UI",sans-serif; font-size:0.8rem; color:var(--muted); border-bottom:1px solid var(--border); }}
  .prompt-box {{ padding:16px 20px; background:var(--prompt); border-bottom:1px solid var(--border); }}
  .resp-box {{ padding:18px 22px; }}
  .speaker {{ font-family:"Segoe UI",sans-serif; font-size:0.75rem; font-weight:700; text-transform:uppercase; letter-spacing:0.06em; color:var(--gold); margin-bottom:6px; }}
  blockquote {{ border-left:3px solid var(--gold); margin:12px 0; padding:8px 14px; background:var(--surface2); border-radius:0 6px 6px 0; }}
  pre {{ background:#0b0f14; color:#e6edf3; padding:12px 14px; border-radius:8px; overflow-x:auto; font-size:0.84rem; }}
  code {{ font-family:Consolas, monospace; font-size:0.88em; background:var(--surface2); padding:1px 4px; border-radius:4px; }}
  pre code {{ background:transparent; padding:0; }}
  .table-wrap {{ overflow-x:auto; margin:14px 0; }}
  table {{ width:100%; border-collapse:collapse; font-size:0.88rem; font-family:"Segoe UI",sans-serif; }}
  th, td {{ border:1px solid var(--border); padding:8px 10px; text-align:left; vertical-align:top; }}
  th {{ background:var(--surface2); color:var(--gold); }}
  a {{ color:var(--accent); }}
  @media (max-width:960px) {{ .layout {{ grid-template-columns:1fr; }} aside {{ position:static; height:auto; }} main {{ padding:20px; }} }}
  @media print {{
    aside {{ display:none !important; }}
    .layout {{ display:block; }}
    body {{ background:#fff !important; color:#111 !important; }}
    article.turn {{ break-inside:avoid-page; border-color:#ccc; }}
    .act-banner {{ page-break-before:always; }}
  }}
</style>
</head>
<body>
<div class="layout">
  <aside>
    <h1>Shriman Narayana's Play</h1>
    <div class="meta">Unabridged &middot; 9 Acts &middot; 129 Turns</div>
    <div class="tool-row">
      <input id="q" type="search" placeholder="Filter turns (e.g. Viraja, Kala)..." />
      <button id="themeBtn" title="Toggle light/dark">Theme</button>
    </div>
    <div id="toc">
      {''.join(nav_items)}
      <div style="margin-top:10px;font-size:0.82rem;"><a href="#glossary"><strong>Appendix:</strong> Master Sanskrit &amp; Tamil Glossary</a></div>
    </div>
  </aside>
  <main>
    <div class="cover">
      <div class="sub">Emperumanar Darshanam &middot; Unabridged Master Dialogue Edition</div>
      <h1>Shriman Narayana's Play</h1>
      <p>From Honest Proxies, Goodhart's Law, and the Braided <em>Trigunas</em> through <em>Responsive Achit</em>, ASI Governance, the 20-Node <em>Mahabharata</em> Causal Network, <em>Archiradi Margam</em>, and the 21-Order <em>Bhagavata Purana</em> 3.11 <em>Kala</em> Architecture.</p>
      <p style="font-size:0.84rem;"><strong>Eternal Root:</strong> Shriman Narayana united with <em>Shri</em> &middot; <strong>Historical Keystone:</strong> Shri Ramanuja (<em>Emperumanar</em>) &middot; <strong>Compiled:</strong> {built_utc}</p>
    </div>
    {''.join(body_sections)}
  </main>
</div>
<script>
document.getElementById("themeBtn").addEventListener("click", () => document.body.classList.toggle("light"));
const q = document.getElementById("q");
const turns = Array.from(document.querySelectorAll("article.turn"));
q.addEventListener("input", () => {{
  const term = q.value.trim().toLowerCase();
  turns.forEach(el => {{
    el.style.display = (!term || el.textContent.toLowerCase().includes(term)) ? "" : "none";
  }});
}});
</script>
</body>
</html>
"""


def _xhtml_page(title: str, body_html: str) -> str:
    return (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<!DOCTYPE html>\n'
        '<html xmlns="http://www.w3.org/1999/xhtml" xml:lang="en">\n'
        "<head>\n"
        f"  <title>{html.escape(title)}</title>\n"
        '  <link rel="stylesheet" type="text/css" href="styles.css" />\n'
        "</head>\n"
        f"<body>\n{body_html}\n</body>\n"
        "</html>\n"
    )


def build_epub_book(turns: list[TurnPair], epub_path: Path, built_utc: str) -> None:
    turn_map = {t.number: t for t in turns}
    book_uid = "urn:uuid:95bfae7c-d6ed-c640-a129-shrimannarayana"

    css = (
        "body{font-family:Georgia,serif;line-height:1.6;margin:1.2em;color:#1a1a1a;}\n"
        "h1,h2,h3{color:#5c3c00;}\n"
        ".turn{border-top:1px solid #ccc;margin:1.4em 0;padding-top:0.8em;}\n"
        ".prompt{background:#f2f6fb;padding:0.7em 0.9em;border-left:3px solid #2a5d9f;margin-bottom:0.8em;}\n"
        ".speaker{font-weight:bold;font-size:0.85em;text-transform:uppercase;color:#5c3c00;margin-bottom:0.3em;}\n"
        "table{border-collapse:collapse;width:100%;font-size:0.88em;margin:0.8em 0;}\n"
        "th,td{border:1px solid #bbb;padding:5px 7px;text-align:left;}\n"
        "blockquote{border-left:3px solid #8a5a00;padding-left:0.8em;font-style:italic;}\n"
        "pre{background:#f4f4f4;padding:0.7em;overflow-x:auto;font-size:0.82em;}\n"
    )

    chapters: list[tuple[str, str, str]] = []
    title_body = (
        "<h1>Shriman Narayana's Play</h1>"
        "<p><em>Unabridged 129-Turn Master Edition</em></p>"
        "<p><strong>Eternal Root (Prathamacharya):</strong> Shriman Narayana united with <em>Shri</em> (<em>Thaayar</em>)</p>"
        "<p><strong>Historical Keystone (Emperumanar):</strong> Shri Ramanuja &amp; the Shri Vaishnava Tradition</p>"
        f"<p><strong>Compiled:</strong> {html.escape(built_utc)} &middot; 129 Prompts / 129 Responses (Zero-Loss Archive)</p>"
    )
    chapters.append(("titlepage.xhtml", "Title Page", _xhtml_page("Shriman Narayana's Play", title_body)))

    for act_num, roman, title, lo, hi in ACTS:
        blocks = [f"<h1>{html.escape(roman)}: {html.escape(title)}</h1>", f"<p><em>Turns #{lo}&ndash;#{hi}</em></p>"]
        for num in range(lo, hi + 1):
            tp = turn_map[num]
            blocks.append(
                f'<div class="turn" id="turn-{num}">'
                f'<div class="prompt"><div class="speaker">Prompt #{num} (You)</div>{md_block_to_html(tp.prompt)}</div>'
                f'<div class="response"><div class="speaker">Response #{num} (Gemini)</div>{md_block_to_html(tp.response)}</div>'
                "</div>"
            )
        fname = f"act_{act_num:02d}.xhtml"
        chapters.append((fname, f"{roman}: {title}", _xhtml_page(f"{roman}: {title}", "\n".join(blocks))))

    gloss_rows = "".join(
        f"<tr><td><strong>{html.escape(t)}</strong></td><td><em>{html.escape(s)}</em></td><td>{html.escape(d)}</td></tr>"
        for t, s, d in GLOSSARY
    )
    gloss_html = (
        "<h1>Appendix: Master Sanskrit &amp; Tamil Precision Glossary</h1>"
        f"<table><thead><tr><th>Term</th><th>Ontological Seat</th><th>Definition</th></tr></thead><tbody>{gloss_rows}</tbody></table>"
    )
    chapters.append(("glossary.xhtml", "Appendix: Master Sanskrit & Tamil Glossary", _xhtml_page("Glossary", gloss_html)))

    nav_li = "\n".join(f'      <li><a href="{fn}">{html.escape(label)}</a></li>' for fn, label, _ in chapters)
    nav_xhtml = (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<!DOCTYPE html>\n'
        '<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="en">\n'
        "<head><title>Table of Contents</title></head>\n"
        '<body><nav epub:type="toc" id="toc"><h1>Contents</h1><ol>\n'
        f"{nav_li}\n"
        "</ol></nav></body></html>\n"
    )

    ncx_points = "\n".join(
        f'    <navPoint id="np-{idx}" playOrder="{idx}"><navLabel><text>{html.escape(label)}</text></navLabel><content src="{fn}" /></navPoint>'
        for idx, (fn, label, _) in enumerate(chapters, start=1)
    )
    toc_ncx = (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1">\n'
        f'  <head><meta name="dtb:uid" content="{book_uid}" /></head>\n'
        "  <docTitle><text>Shriman Narayana's Play</text></docTitle>\n"
        f"  <navMap>\n{ncx_points}\n  </navMap>\n"
        "</ncx>\n"
    )

    manifest_items = [
        '    <item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav" />',
        '    <item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml" />',
        '    <item id="css" href="styles.css" media-type="text/css" />',
    ]
    spine_items = []
    for idx, (fn, _, _) in enumerate(chapters, start=1):
        cid = f"ch{idx:02d}"
        manifest_items.append(f'    <item id="{cid}" href="{fn}" media-type="application/xhtml+xml" />')
        spine_items.append(f'    <itemref idref="{cid}" />')

    content_opf = (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="uid">\n'
        '  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">\n'
        f'    <dc:identifier id="uid">{book_uid}</dc:identifier>\n'
        "    <dc:title>Shriman Narayana's Play (Unabridged 129-Turn Master Edition)</dc:title>\n"
        "    <dc:language>en</dc:language>\n"
        "    <dc:creator>Independent R&amp;D Dialogue Archive (Emperumanar Darshanam)</dc:creator>\n"
        f'    <meta property="dcterms:modified">{built_utc}</meta>\n'
        "  </metadata>\n"
        "  <manifest>\n" + "\n".join(manifest_items) + "\n  </manifest>\n"
        '  <spine toc="ncx">\n' + "\n".join(spine_items) + "\n  </spine>\n"
        "</package>\n"
    )

    container_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">\n'
        "  <rootfiles>\n"
        '    <rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml" />\n'
        "  </rootfiles>\n"
        "</container>\n"
    )

    def _write_deterministic(zf: zipfile.ZipFile, name: str, data: str, compress_type: int) -> None:
        info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
        info.compress_type = compress_type
        info.external_attr = 0o644 << 16
        zf.writestr(info, data.encode("utf-8"))

    with zipfile.ZipFile(epub_path, "w") as zf:
        # EPUB3 spec mandates uncompressed mimetype as first zip entry; fixed ZipInfo timestamps keep output reproducible.
        _write_deterministic(zf, "mimetype", "application/epub+zip", zipfile.ZIP_STORED)
        _write_deterministic(zf, "META-INF/container.xml", container_xml, zipfile.ZIP_DEFLATED)
        _write_deterministic(zf, "OEBPS/content.opf", content_opf, zipfile.ZIP_DEFLATED)
        _write_deterministic(zf, "OEBPS/nav.xhtml", nav_xhtml, zipfile.ZIP_DEFLATED)
        _write_deterministic(zf, "OEBPS/toc.ncx", toc_ncx, zipfile.ZIP_DEFLATED)
        _write_deterministic(zf, "OEBPS/styles.css", css, zipfile.ZIP_DEFLATED)
        for fn, _, content in chapters:
            _write_deterministic(zf, f"OEBPS/{fn}", content, zipfile.ZIP_DEFLATED)


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_book(
    source: Path = DEFAULT_SOURCE,
    out_dir: Path = DEFAULT_OUT_DIR,
    built_utc: str | None = None,
) -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    raw = source.read_text(encoding="utf-8")
    cleaned, repairs = clean_export_artifacts(raw)
    turns = parse_turns(cleaned)
    stamp = built_utc or datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")

    md_path = out_dir / "Shriman_Narayanas_Play_Unabridged_Edition.md"
    html_path = out_dir / "Shriman_Narayanas_Play_Unabridged_Edition.html"
    epub_path = out_dir / "Shriman_Narayanas_Play_Unabridged_Edition.epub"
    manifest_path = out_dir / "book_build_manifest.json"

    md_content = build_markdown_book(turns, stamp)
    md_path.write_text(md_content, encoding="utf-8")

    html_content = build_html_book(turns, stamp)
    html_path.write_text(html_content, encoding="utf-8")

    build_epub_book(turns, epub_path, stamp)

    manifest = {
        "book_title": "Shriman Narayana's Play — Unabridged 129-Turn Master Edition",
        "built_utc": stamp,
        "source_path": str(source),
        "source_sha256": _sha256_file(source),
        "turns_parsed": len(turns),
        "acts_count": len(ACTS),
        "glossary_entries": len(GLOSSARY),
        "artifact_repairs": repairs,
        "outputs": {
            "markdown": {"path": md_path.name, "bytes": md_path.stat().st_size, "sha256": _sha256_file(md_path)},
            "html": {"path": html_path.name, "bytes": html_path.stat().st_size, "sha256": _sha256_file(html_path)},
            "epub": {"path": epub_path.name, "bytes": epub_path.stat().st_size, "sha256": _sha256_file(epub_path)},
        },
    }
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


def verify_build_manifest(
    out_dir: Path = DEFAULT_OUT_DIR,
    *,
    check_source: bool = False,
) -> dict[str, Any]:
    """Verify SHA-256 digests and exact byte sizes recorded in `book_build_manifest.json`."""
    manifest_path = out_dir / "book_build_manifest.json"
    if not manifest_path.is_file():
        return {"ok": False, "manifest_path": str(manifest_path), "errors": ["MISSING_MANIFEST"]}
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, UnicodeDecodeError) as exc:
        return {"ok": False, "manifest_path": str(manifest_path), "errors": [f"INVALID_MANIFEST_JSON:{exc}"]}
    if not isinstance(manifest, dict):
        return {"ok": False, "manifest_path": str(manifest_path), "errors": ["MANIFEST_NOT_OBJECT"]}

    errors: list[str] = []
    outputs = manifest.get("outputs")
    checked = 0
    if not isinstance(outputs, dict) or not outputs:
        errors.append("MISSING_OUTPUTS_SECTION")
    else:
        for label, entry in outputs.items():
            if (
                not isinstance(entry, dict)
                or "path" not in entry
                or "sha256" not in entry
                or "bytes" not in entry
                or not isinstance(entry["path"], str)
                or not isinstance(entry["sha256"], str)
                or isinstance(entry["bytes"], bool)
                or not isinstance(entry["bytes"], int)
                or entry["bytes"] < 0
            ):
                errors.append(f"MALFORMED_OUTPUT_ENTRY:{label}")
                continue
            rel_name = entry["path"]
            target = (out_dir / rel_name).resolve(strict=False)
            try:
                target.relative_to(out_dir.resolve(strict=False))
            except ValueError:
                errors.append(f"PATH_ESCAPE:{label}:{rel_name}")
                continue
            if not target.is_file():
                errors.append(f"MISSING_OUTPUT:{label}:{rel_name}")
                continue
            checked += 1
            actual_bytes = target.stat().st_size
            expected_bytes = entry["bytes"]
            if actual_bytes != expected_bytes:
                errors.append(f"BYTE_MISMATCH:{label}:got={actual_bytes}:exp={expected_bytes}")
            actual_sha = _sha256_file(target).lower()
            expected_sha = entry["sha256"].lower()
            if actual_sha != expected_sha:
                errors.append(f"SHA256_MISMATCH:{label}")

    if check_source:
        src_raw = manifest.get("source_path")
        exp_src_sha = str(manifest.get("source_sha256") or "").lower()
        if not src_raw or not exp_src_sha:
            errors.append("MISSING_SOURCE_METADATA")
        else:
            src_path = Path(str(src_raw))
            if not src_path.is_file():
                errors.append(f"MISSING_SOURCE:{src_path}")
            else:
                act_src_sha = _sha256_file(src_path).lower()
                if act_src_sha != exp_src_sha:
                    errors.append("SHA256_MISMATCH:source")

    return {
        "ok": len(errors) == 0,
        "manifest_path": str(manifest_path),
        "outputs_checked": checked,
        "source_checked": check_source,
        "errors": errors,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Shriman Narayana's Play Unabridged Book (MD/HTML/EPUB3)")
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE, help="Path to Independent_RD_Audit.md")
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR, help="Output directory")
    parser.add_argument(
        "--verify-manifest",
        action="store_true",
        help="Verify SHA-256 and byte sizes in book_build_manifest.json without rebuilding",
    )
    parser.add_argument(
        "--verify-source",
        action="store_true",
        help="Also verify source_sha256 when running --verify-manifest",
    )
    args = parser.parse_args()
    if args.verify_manifest:
        report = verify_build_manifest(args.out_dir, check_source=args.verify_source)
        print(json.dumps(report, indent=2))
        raise SystemExit(0 if report["ok"] else 1)
    manifest = build_book(args.source, args.out_dir)
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
