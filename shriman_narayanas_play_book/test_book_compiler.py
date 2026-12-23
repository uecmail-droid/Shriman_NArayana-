import hashlib
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from shriman_narayanas_play_book.build_unabridged_book import (
    DEFAULT_OUT_DIR,
    DEFAULT_SOURCE,
    build_book,
    verify_build_manifest,
)

FORBIDDEN_ARTIFACTS = (
    '-node="286">',
    'fonticon="prompt_suggestion"',
    "text?code_stdout",
    "ియా",
    'Bhn-node="164">',
    "1Drought and Solar Intensification",
    "1Enforce Pramana JurisdictionGate 1",
    "1Exit Through the Murdhanya NadiGuided",
)


class TestUnabridgedBookCompiler(unittest.TestCase):
    def test_build_zero_loss_book_and_verify_outputs(self) -> None:
        self.assertTrue(DEFAULT_SOURCE.exists(), f"Missing source file: {DEFAULT_SOURCE}")
        with tempfile.TemporaryDirectory() as tmp_out:
            out_dir = Path(tmp_out)
            manifest = build_book(DEFAULT_SOURCE, out_dir)

            self.assertEqual(manifest["turns_parsed"], 129)
            self.assertEqual(manifest["acts_count"], 9)
            self.assertGreaterEqual(manifest["glossary_entries"], 25)
            self.assertGreaterEqual(len(manifest["artifact_repairs"]), 8)

            md_path = out_dir / manifest["outputs"]["markdown"]["path"]
            html_path = out_dir / manifest["outputs"]["html"]["path"]
            epub_path = out_dir / manifest["outputs"]["epub"]["path"]

            md_text = md_path.read_text(encoding="utf-8")
            html_text = html_path.read_text(encoding="utf-8")

            # Verify all 129 turns present and zero export glitches survive
            self.assertIn("### Turn #1\n", md_text)
            self.assertIn("### Turn #129\n", md_text)
            self.assertIn("4,320,000,000 human years", md_text)
            for bad in FORBIDDEN_ARTIFACTS:
                self.assertNotIn(bad, md_text, f"Artifact leaked into Markdown: {bad}")
                self.assertNotIn(bad, html_text, f"Artifact leaked into HTML: {bad}")

            # Verify valid EPUB3 container layout
            with zipfile.ZipFile(epub_path, "r") as zf:
                names = zf.namelist()
                self.assertEqual(names[0], "mimetype")
                self.assertEqual(zf.getinfo("mimetype").compress_type, zipfile.ZIP_STORED)
                self.assertIn("META-INF/container.xml", names)
                self.assertIn("OEBPS/content.opf", names)
                self.assertIn("OEBPS/nav.xhtml", names)
                self.assertIn("OEBPS/act_01.xhtml", names)
                self.assertIn("OEBPS/act_09.xhtml", names)
                self.assertIn("OEBPS/glossary.xhtml", names)

    def test_epub_zip_headers_are_byte_deterministic(self) -> None:
        fixed_utc = "2026-12-21T00:00:00Z"
        with tempfile.TemporaryDirectory() as d1, tempfile.TemporaryDirectory() as d2:
            m1 = build_book(DEFAULT_SOURCE, Path(d1), built_utc=fixed_utc)
            m2 = build_book(DEFAULT_SOURCE, Path(d2), built_utc=fixed_utc)
            e1 = Path(d1) / m1["outputs"]["epub"]["path"]
            e2 = Path(d2) / m2["outputs"]["epub"]["path"]
            self.assertEqual(
                hashlib.sha256(e1.read_bytes()).hexdigest(),
                hashlib.sha256(e2.read_bytes()).hexdigest(),
            )
            with zipfile.ZipFile(e1, "r") as zf:
                for info in zf.infolist():
                    self.assertEqual(info.date_time, (2026, 1, 1, 0, 0, 0))

    def test_verify_build_manifest_passes_and_detects_tamper(self) -> None:
        checked_in = verify_build_manifest(DEFAULT_OUT_DIR)
        self.assertTrue(checked_in["ok"], checked_in)
        self.assertEqual(checked_in["outputs_checked"], 3)

        with tempfile.TemporaryDirectory() as tmp_out:
            out_dir = Path(tmp_out)
            manifest = build_book(DEFAULT_SOURCE, out_dir, built_utc="2026-12-21T00:00:00Z")
            ok_rep = verify_build_manifest(out_dir, check_source=True)
            self.assertTrue(ok_rep["ok"], ok_rep)

            md_path = out_dir / manifest["outputs"]["markdown"]["path"]
            md_path.write_bytes(md_path.read_bytes() + b"!")
            bad_rep = verify_build_manifest(out_dir)
            self.assertFalse(bad_rep["ok"])
            self.assertTrue(any("SHA256_MISMATCH:markdown" in e for e in bad_rep["errors"]), bad_rep)
            self.assertTrue(any("BYTE_MISMATCH:markdown" in e for e in bad_rep["errors"]), bad_rep)

            md_path.unlink()
            miss_rep = verify_build_manifest(out_dir)
            self.assertFalse(miss_rep["ok"])
            self.assertTrue(any("MISSING_OUTPUT:markdown" in e for e in miss_rep["errors"]), miss_rep)

            # Malformed bytes types (bool / str / negative) return ok=False without raising
            m_path = out_dir / "book_build_manifest.json"
            for bad_bytes in (True, "not-an-int", -1):
                corrupt = json.loads(m_path.read_text(encoding="utf-8"))
                corrupt["outputs"]["markdown"]["bytes"] = bad_bytes
                m_path.write_text(json.dumps(corrupt), encoding="utf-8")
                mal_rep = verify_build_manifest(out_dir)
                self.assertFalse(mal_rep["ok"])
                self.assertTrue(any("MALFORMED_OUTPUT_ENTRY:markdown" in e for e in mal_rep["errors"]), mal_rep)

            # Non-object valid JSON manifest returns ok=False without AttributeError
            m_path.write_text("[]", encoding="utf-8")
            arr_rep = verify_build_manifest(out_dir)
            self.assertFalse(arr_rep["ok"])
            self.assertEqual(arr_rep["errors"], ["MANIFEST_NOT_OBJECT"])


if __name__ == "__main__":
    unittest.main()
