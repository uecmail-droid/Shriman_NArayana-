# *Shriman Narayana's Play* — Unabridged 129-Turn Book Compiler (`shriman_narayanas_play_book`)

Zero-loss compiler turning the complete 5,080-line, 129-prompt / 129-response dialogue (`@scratch/exports/Independent_RD_Audit.md`) into publication-ready **Markdown**, **print-styled interactive HTML**, and **standards-compliant EPUB3** editions—organized into **9 Thematic Acts** with a **Master Sanskrit & Tamil Glossary**.

## Artifact Repairs Automated by the Compiler
1. Fixes broken `unset` / `text?code_stdout` fenced code block (Line 2128–2131).
2. Removes broken `-node="286">` duplicate paragraph (Line 3424).
3. Removes leaked `prompt_suggestion` UI icon markup (Line 3538).
4. Restores flattened 5-stage *Laya-krama* sequence into structured numbered steps (Line 3740).
5. Removes stray `ియా` glitch and duplicate *Srishti-krama* closing section (Lines 3837–3842).
6. Restores flattened 5-gate *Pramana-vyavastha* Epistemic Bridge sequence into numbered gates (Lines 4058–4062).
7. Repairs `***Bhn-node="164">Bhayam***` to `***Bhayam***` (Line 4322).
8. Restores flattened 5-stage *Archiradi Margam* sequence into structured numbered steps (Line 4546).
9. Restores stripped inline LaTeX arithmetic in Turns #128–#129 (*Paramanu-kala*, Planck time, *Chaturyuga*, *Manvantara*, and *Kalpa* identities).

## Generated Outputs
| File | Description |
| :--- | :--- |
| `Shriman_Narayanas_Play_Unabridged_Edition.md` | Clean, unabridged 9-Act Master Markdown Book + Sanskrit/Tamil Glossary. |
| `Shriman_Narayanas_Play_Unabridged_Edition.html` | Interactive browser book with live search, 9-Act / 129-turn sidebar index, dark/light reader toggle, and `@media print` book pagination (Ctrl+P → Save as PDF). |
| `Shriman_Narayanas_Play_Unabridged_Edition.epub` | Valid EPUB3 e-book (uncompressed `mimetype`, `content.opf`, `nav.xhtml`, `toc.ncx`, title page, 9 Act chapters, Glossary) ready for Kindle, Calibre, Apple Books, or Kobo. |
| `book_build_manifest.json` | Cryptographic SHA-256 checksums, turn counts, and artifact-repair audit log. |

## Quick Build & Verify
```powershell
python shriman_narayanas_play_book\build_unabridged_book.py
python -m unittest shriman_narayanas_play_book\test_book_compiler.py -v
```
