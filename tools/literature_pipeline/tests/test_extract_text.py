from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

# Allow importing scripts/extract_text.py and its sibling common.py.
SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import extract_text


class FakePDF:
    """Minimal PDF context-manager replacement for unit tests."""

    def __init__(self, page_count: int):
        self.page_count = page_count

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        return False

    def __len__(self):
        return self.page_count


class ExistingExtractionValidationTests(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        base = Path(self.temp_dir.name)
        self.root = base / "pdfs"
        self.output_dir = base / "output"

        self.root.mkdir()
        self.output_dir.mkdir()

        self.pdf = self.root / "sample.pdf"
        self.pdf.write_bytes(b"%PDF-fake-content-for-unit-test")

        self.digest = extract_text.sha256_file(self.pdf)
        self.destination = (
            self.output_dir
            / extract_text.output_name(self.pdf, self.root, self.digest)
        )

    def write_jsonl(
        self,
        page_numbers=(1,),
        source_hash=None,
        texts=None,
    ):
        source_hash = source_hash or self.digest
        texts = texts or ["Sample extracted text"] * len(page_numbers)

        records = []
        for page_number, text in zip(page_numbers, texts):
            records.append({
                "source_file": self.pdf.name,
                "sha256": source_hash,
                "page_number": page_number,
                "text": text,
            })

        self.destination.write_text(
            "".join(
                json.dumps(record, ensure_ascii=False) + "\n"
                for record in records
            ),
            encoding="utf-8",
        )

    def run_existing_validation(self, pdf_page_count):
        with patch.object(
            extract_text,
            "open_pdf",
            return_value=FakePDF(pdf_page_count),
        ) as mocked_open:
            result = extract_text.extract_one(
                self.pdf,
                self.root,
                self.output_dir,
                overwrite=False,
            )

        mocked_open.assert_called_once_with(self.pdf)
        return result

    def test_valid_existing_jsonl_is_skipped(self):
        self.write_jsonl(page_numbers=(1, 2), texts=("Page one", "Page two"))

        result = self.run_existing_validation(pdf_page_count=2)

        self.assertEqual(result["status"], "skipped_existing")
        self.assertEqual(result["page_count"], 2)
        self.assertEqual(result["pages_extracted"], 2)
        self.assertEqual(result["error"], "")

    def test_malformed_jsonl_returns_error_without_overwriting(self):
        malformed = '{"page_number": 1,\n'
        self.destination.write_text(malformed, encoding="utf-8")

        result = self.run_existing_validation(pdf_page_count=1)

        self.assertEqual(result["status"], "error")
        self.assertIn("Existing JSONL validation failed:", result["error"])
        self.assertEqual(self.destination.read_text(encoding="utf-8"), malformed)

    def test_source_hash_mismatch_returns_error(self):
        self.write_jsonl(source_hash="0" * 64)

        result = self.run_existing_validation(pdf_page_count=1)

        self.assertEqual(result["status"], "error")
        self.assertIn("Source hash mismatch", result["error"])

    def test_page_count_mismatch_returns_error(self):
        self.write_jsonl(page_numbers=(1,))

        result = self.run_existing_validation(pdf_page_count=2)

        self.assertEqual(result["status"], "error")
        self.assertIn("Page count mismatch", result["error"])
        self.assertIn("PDF=2", result["error"])
        self.assertIn("JSONL=1", result["error"])

    def test_duplicate_or_out_of_order_page_number_returns_error(self):
        self.write_jsonl(page_numbers=(1, 1))

        result = self.run_existing_validation(pdf_page_count=2)

        self.assertEqual(result["status"], "error")
        self.assertIn("Invalid page number at line 2", result["error"])


if __name__ == "__main__":
    unittest.main()
