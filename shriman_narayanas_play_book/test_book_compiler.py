import unittest
import zipfile
from pathlib import Path

from shriman_narayanas_play_book.build_unabridged_book import (
    DEFAULT_OUT_DIR,
    DEFAULT_SOURCE,
    build_book,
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
        manifest = build_book(DEFAULT_SOURCE, DEFAULT_OUT_DIR)

        self.assertEqual(manifest["turns_parsed"], 129)
        self.assertEqual(manifest["acts_count"], 9)
        self.assertGreaterEqual(manifest["glossary_entries"], 25)
        self.assertGreaterEqual(len(manifest["artifact_repairs"]), 8)

        md_path = DEFAULT_OUT_DIR / manifest["outputs"]["markdown"]["path"]
        html_path = DEFAULT_OUT_DIR / manifest["outputs"]["html"]["path"]
        epub_path = DEFAULT_OUT_DIR / manifest["outputs"]["epub"]["path"]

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


if __name__ == "__main__":
    unittest.main()
