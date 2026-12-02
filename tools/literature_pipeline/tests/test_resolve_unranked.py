from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[3] / "02_Code" / "Journal Curator" / "resolve_unranked.py"
spec = importlib.util.spec_from_file_location("resolve_unranked", SCRIPT)
resolver = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(resolver)


class SelectUnrankedTests(unittest.TestCase):
    def test_classifies_explicit_first_page_thesis_imprint_as_non_journal(self):
        curator = resolver._load_curator_module()
        first_page = """
        THESIS
        ESTIMATING DIURNAL PATTERNS OF LAND SURFACE TEMPERATURE
        Submitted by
        In partial fulfillment of the requirements
        For the Degree of Master of Science
        Colorado State University
        """
        venue = curator.classify_venue(
            filename="misleading-year-2026.pdf",
            first_page_text=first_page,
        )
        self.assertEqual("THESIS_OR_REPORT", venue)

    def test_classifies_indonesian_skripsi_title_page_as_non_journal(self):
        curator = resolver._load_curator_module()
        first_page = """
        UNIVERSITAS INDONESIA
        DETEKSI ANOMALI DAN KLASIFIKASI KONDISI KERUSAKAN
        SKRIPSI
        Diajukan sebagai salah satu syarat memperoleh gelar
        Sarjana
        FAKULTAS MATEMATIKA DAN ILMU PENGETAHUAN ALAM
        PROGRAM STUDI SARJANA FISIKA
        """
        venue = curator.classify_venue(
            filename="Skripsi - Author 2026.pdf",
            first_page_text=first_page,
        )
        self.assertEqual("THESIS_OR_REPORT", venue)

    def test_does_not_classify_incidental_thesis_word_as_non_journal(self):
        curator = resolver._load_curator_module()
        first_page = (
            "This paper tests a thesis about temperature reconstruction. "
            "Department of Atmospheric Science, University Research Center."
        )
        venue = curator.classify_venue(
            filename="paper.pdf",
            journal_title="Journal of Meteorological Research",
            first_page_text=first_page,
        )
        self.assertEqual("JOURNAL", venue)

    def test_selects_yearpass_unranked_candidates_and_validates_legacy_issns(self):
        xml = """<?xml version="1.0"?>
<JournalCurationReport>
  <Papers>
    <Paper status="FAIL">
      <Filename>current-unranked.pdf</Filename><FilePath>current-unranked.pdf</FilePath>
      <VenueCategory>JOURNAL</VenueCategory><Year>2024</Year><YearPass>true</YearPass>
      <JournalTitle>Journal of Testing</JournalTitle><ISSNs>0028-0836</ISSNs>
      <ScimagoQuartile>UNRANKED</ScimagoQuartile><SourceSHA256>abc123</SourceSHA256>
    </Paper>
    <Paper status="FAIL">
      <Filename>old-unranked.pdf</Filename><Year>2018</Year><YearPass>false</YearPass>
      <VenueCategory>JOURNAL</VenueCategory><JournalTitle>Old Journal</JournalTitle>
      <ScimagoQuartile>UNRANKED</ScimagoQuartile>
    </Paper>
    <Paper status="PASS">
      <Filename>ranked.pdf</Filename><Year>2025</Year><YearPass>true</YearPass>
      <VenueCategory>JOURNAL</VenueCategory><JournalTitle>Ranked Journal</JournalTitle>
      <ScimagoQuartile>Q2</ScimagoQuartile>
    </Paper>
    <Paper status="FAIL">
      <Filename>thesis.pdf</Filename><Year>2025</Year><YearPass>true</YearPass>
      <VenueCategory>THESIS_OR_REPORT</VenueCategory><JournalTitle>Repository</JournalTitle>
      <ScimagoQuartile>UNRANKED</ScimagoQuartile>
    </Paper>
    <Paper status="FAIL">
      <Filename>no-journal-identity.pdf</Filename><Year>2025</Year><YearPass>true</YearPass>
      <ISSNs>0009-0008, 1966-0793</ISSNs><ScimagoQuartile>UNRANKED</ScimagoQuartile>
    </Paper>
    <Paper status="FAIL">
      <Filename>conference.pdf</Filename><Year>2025</Year><YearPass>true</YearPass>
      <JournalTitle>Conference Proceedings on Testing</JournalTitle>
      <ScimagoQuartile>UNRANKED</ScimagoQuartile>
    </Paper>
  </Papers>
</JournalCurationReport>
"""
        with tempfile.TemporaryDirectory() as tmp:
            report = Path(tmp) / "report.xml"
            report.write_text(xml, encoding="utf-8")
            audit = resolver.audit_unranked_records(report)
            selected = audit["selected_journal_records"]

        self.assertEqual(1, len(selected))
        self.assertEqual("current-unranked.pdf", selected[0]["filename"])
        self.assertEqual("abc123", selected[0]["source_sha256"])
        self.assertEqual(["0028-0836"], selected[0]["issns"])
        self.assertEqual(6, audit["summary"]["total_records"])
        self.assertEqual(5, audit["summary"]["year_pass_records"])
        self.assertEqual(5, audit["summary"]["unranked_records"])
        self.assertEqual(4, audit["summary"]["yearpass_unranked_records"])
        self.assertEqual(1, audit["summary"]["selected_journal_records"])
        self.assertEqual(1, audit["summary"]["skipped_conference_records"])
        self.assertEqual(1, audit["summary"]["skipped_non_journal_records"])
        self.assertEqual(1, audit["summary"]["skipped_unknown_venue_records"])
        self.assertEqual(4, sum(audit["summary"][key] for key in (
            "selected_journal_records", "skipped_conference_records",
            "skipped_non_journal_records", "skipped_unknown_venue_records",
            "skipped_missing_identifier_records",
        )))

    def test_missing_journal_and_invalid_issn_is_unresolved_without_network(self):
        record = {
            "filename": "no-journal-identity.pdf", "title": "Paper title only",
            "journal_title": "", "publisher": "", "issns": ["0009-0008"],
            "rejected_issns": [], "venue_category": "JOURNAL",
        }
        curator = resolver._load_curator_module()
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(resolver, "_load_curator_module", return_value=curator):
                with patch.object(curator, "ScimagoDatabase") as db_cls:
                    db_cls.return_value.lookup_live_web.return_value = None
                    with patch.object(curator, "query_scopus_serial_api") as scopus_query:
                        results = resolver.resolve_records(
                            [record], api_key="", output_checkpoint=Path(tmp) / "checkpoint.jsonl",
                            delay_seconds=0,
                        )
                        scopus_query.assert_not_called()
        self.assertEqual("insufficient_identifiers", results[0]["scopus_api_status"])
        self.assertEqual("unresolved", results[0]["scimago_resolution_status"])
        self.assertIn("resolver_input: rejected '0009-0008'", results[0]["scimago_resolution_diagnostic"])
        self.assertEqual("UNRANKED", results[0]["resolved_scimago_quartile"])

    def test_non_journal_direct_input_skips_scopus_and_scimago(self):
        record = {
            "filename": "conference.pdf", "journal_title": "", "issns": [],
            "venue_category": "CONFERENCE_PROCEEDINGS",
        }
        curator = resolver._load_curator_module()
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(resolver, "_load_curator_module", return_value=curator):
                with patch.object(curator, "ScimagoDatabase") as db_cls:
                    with patch.object(curator, "query_scopus_serial_api") as scopus_query:
                        results = resolver.resolve_records(
                            [record], api_key="never-used", output_checkpoint=Path(tmp) / "checkpoint.jsonl",
                            delay_seconds=0,
                        )
                        scopus_query.assert_not_called()
                        db_cls.return_value.lookup_live_web.assert_not_called()
        self.assertEqual("not_attempted", results[0]["scopus_api_status"])
        self.assertEqual("skipped_non_journal", results[0]["scimago_resolution_status"])
        self.assertEqual("CONFERENCE_PROCEEDINGS", results[0]["venue_category"])


if __name__ == "__main__":
    unittest.main()
