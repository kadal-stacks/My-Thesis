from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path


CURATOR_DIR = Path(__file__).resolve().parents[3] / "02_Code" / "Journal Curator"
SCRIPT = CURATOR_DIR / "journal_curator_V-1-3.py"
spec = importlib.util.spec_from_file_location("journal_curator_issn_tests", SCRIPT)
curator = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = curator
assert spec.loader is not None
spec.loader.exec_module(curator)


class IssnValidationTests(unittest.TestCase):
    def test_valid_numeric_and_x_check_digits(self):
        self.assertTrue(curator.is_valid_issn("0028-0836"))
        self.assertTrue(curator.is_valid_issn("0000-006X"))

    def test_invalid_checksum_and_incorrect_length_are_rejected(self):
        self.assertFalse(curator.is_valid_issn("0028-0835"))
        self.assertFalse(curator.is_valid_issn("1234-567"))
        self.assertFalse(curator.is_valid_issn("00-28-0836"))

    def test_arbitrary_numeric_text_is_not_extracted_as_issn(self):
        issns, diagnostics = curator.extract_labeled_issns(
            "Article identifier 0028-0836; volume 12345678"
        )
        self.assertEqual([], issns)
        self.assertTrue(any("ignored unlabeled" in item for item in diagnostics))

    def test_only_explicitly_labeled_pdf_issns_are_extracted(self):
        issns, diagnostics = curator.extract_labeled_issns(
            "ISSN: 0028-0836\ne-ISSN: 0036-8075"
        )
        self.assertEqual(["0028-0836", "0036-8075"], issns)
        self.assertEqual([], diagnostics)

    def test_duplicate_normalized_issns_are_deduplicated(self):
        issns, diagnostics = curator.extract_labeled_issns(
            "ISSN: 0028-0836\np-ISSN: 0028 0836"
        )
        self.assertEqual(["0028-0836"], issns)
        self.assertEqual([], diagnostics)

    def test_invalid_labeled_issn_keeps_rejection_provenance(self):
        issns, diagnostics = curator.extract_labeled_issns("ISSN: 0009-0008")
        self.assertEqual([], issns)
        self.assertTrue(any("pdf_text" in item and "0009-0008" in item for item in diagnostics))

    def test_valid_crossref_metadata_is_preserved_after_validation(self):
        valid, rejected = curator.validate_issn_candidates(["0028-0836"], "crossref")
        self.assertEqual(["0028-0836"], valid)
        self.assertEqual([], rejected)
        valid, rejected = curator.validate_issn_candidates(["1234-5678"], "crossref")
        self.assertEqual([], valid)
        self.assertTrue(rejected)

    def test_orcid_numeric_x_and_invalid_checksums(self):
        self.assertTrue(curator.is_valid_orcid("0009-0008-1966-0793"))
        self.assertTrue(curator.is_valid_orcid("0000-0000-0000-001X"))
        self.assertFalse(curator.is_valid_orcid("0000-0000-0000-0010"))
        self.assertFalse(curator.is_valid_orcid("0000-0002-1825-009X"))
        self.assertFalse(curator.is_valid_orcid("0000-0000-0000-001"))

    def test_orcid_normalization_and_duplicate_removal(self):
        valid, diagnostics = curator.validate_orcid_candidates(
            ["0000-0000-0000-001x", "https://orcid.org/0000-0000-0000-001X"],
            "test_metadata",
        )
        self.assertEqual(["0000-0000-0000-001X"], valid)
        self.assertEqual([], diagnostics)

        record = curator.PaperRecord(filename="orcid.pdf", file_path="orcid.pdf")
        curator.add_author_orcids(record, valid, "pdf_author_metadata")
        self.assertEqual(["0000-0000-0000-001X"], record.author_orcids)
        self.assertEqual([], record.issns)

    def test_article_a_orcids_never_become_issn_candidates(self):
        # Exact ORCID identifiers extracted from the local BTW 2025 PDF.
        article_a_page_fixture = """Authors
        ORCID: 0009-0008-1966-0793
        ORCID: 0000-0003-4286-3448
        ORCID: 0000-0003-1344-3663
        """
        orcids, diagnostics = curator.validate_orcid_candidates(
            curator.extract_orcid_candidates(article_a_page_fixture), "article_a_fixture",
        )
        raw_issns, valid_issns, issn_diagnostics = curator.extract_labeled_issn_details(
            article_a_page_fixture,
        )
        self.assertEqual([
            "0009-0008-1966-0793",
            "0000-0003-4286-3448",
            "0000-0003-1344-3663",
        ], orcids)
        self.assertEqual([], diagnostics)
        self.assertEqual([], raw_issns)
        self.assertEqual([], valid_issns)
        self.assertEqual(3, sum("excluded author ORCID" in item for item in issn_diagnostics))

        fragments = ["0009-0008", "1966-0793", "0000-0003", "4286-3448", "1344-3663"]
        valid, rejected = curator.validate_issn_candidates(fragments, "legacy_report")
        self.assertEqual([], valid)
        self.assertEqual(5, len(rejected))

    def test_print_electronic_and_issn_l_labels_are_supported_and_deduplicated(self):
        raw, valid, diagnostics = curator.extract_labeled_issn_details(
            "Print ISSN: 0028-0836\nElectronic ISSN: 0036-8075\n"
            "p-ISSN: 0028 0836\ne-ISSN: 0036-8075\nISSN-L: 0028-0836"
        )
        self.assertEqual(["0028-0836", "0036-8075"], valid)
        self.assertEqual(["0028-0836", "0036-8075"], raw)
        self.assertEqual([], diagnostics)


class PublicationTypeClassificationTests(unittest.TestCase):
    def test_article_a_proceedings_imprint_is_conference_not_journal(self):
        imprint = (
            "Fast, Parameter-free Time Series Anomaly Detection\n"
            "M. Klette et al. (Hrsg.): BTW 2025,\n"
            "Lecture Notes in Informatics (LNI), Gesellschaft für Informatik, Bonn 2025"
        )
        hints = curator.extract_pdf_publication_hints(imprint)
        category = curator.classify_venue(
            filename="Fast, Parameter-free Time Series Anomaly Detection.pdf",
            first_page_text=imprint,
            publication_type=hints["publication_type"],
            conference_name=hints["conference_name"],
        )
        self.assertEqual("conference-paper", hints["publication_type"])
        self.assertEqual("BTW 2025", hints["conference_name"])
        self.assertEqual("CONFERENCE_PROCEEDINGS", category)

    def test_article_b_and_third_record_remain_journals(self):
        self.assertEqual(
            "JOURNAL",
            curator.classify_venue(
                source_type="journal-article",
                container_title="Artificial Intelligence for the Earth Systems",
                journal_title="Artificial Intelligence for the Earth Systems",
            ),
        )
        self.assertEqual(
            "JOURNAL",
            curator.classify_venue(
                source_type="journal-article",
                container_title="Ultimatics : Jurnal Teknik Informatika",
                journal_title="Ultimatics : Jurnal Teknik Informatika",
            ),
        )

    def test_year_issn_shaped_filename_or_unknown_metadata_do_not_make_a_journal(self):
        self.assertEqual("UNKNOWN", curator.classify_venue(filename="AWS_2022_2085-4552.pdf"))
        self.assertEqual("UNKNOWN", curator.classify_venue(venue_title="2085-4552"))

    def test_preprint_and_thesis_types_remain_distinct(self):
        self.assertEqual(
            "PREPRINT_OR_REPOSITORY",
            curator.classify_venue(source_type="posted-content", container_title="arXiv"),
        )
        self.assertEqual(
            "THESIS_OR_REPORT",
            curator.classify_venue(source_type="dissertation"),
        )


if __name__ == "__main__":
    unittest.main()
