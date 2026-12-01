from __future__ import annotations

import importlib.util
import sqlite3
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "evidence_candidate_extractor.py"
spec = importlib.util.spec_from_file_location("evidence_candidate_extractor", SCRIPT)
extractor = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(extractor)


class PassageTests(unittest.TestCase):
    def test_passage_split_preserves_searchable_text(self):
        text = (
            "Soft sensors can estimate process variables from correlated measurements. "
            "The model uses independent input variables and a validation dataset.\n\n"
            "A second paragraph discusses air temperature and sensor fault detection."
        )
        passages = extractor.split_page_passages(text)
        self.assertEqual(2, len(passages))
        self.assertIn("Soft sensors", passages[0])
        self.assertIn("sensor fault detection", passages[1])

    def test_profile_phrase_matching_is_deterministic(self):
        category = {
            "category_id": "soft_sensor",
            "phrases": ["soft sensor", "air temperature", "dew point"],
            "phrase_weights": {"soft sensor": 2.0},
        }
        score = extractor.score_passage(
            "The soft sensor estimates air temperature.", category
        )
        self.assertEqual(["soft sensor", "air temperature"], score["matched_terms"])
        self.assertEqual(3.0, score["match_score"])


class SourceQualificationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.db = self.root / "test.sqlite3"
        self.digest = "a" * 64
        self.source_id = "sha256:" + self.digest
        conn = sqlite3.connect(self.db)
        conn.executescript(
            """
            CREATE TABLE sources(
                source_id TEXT PRIMARY KEY, sha256 TEXT, filename TEXT,
                source_relative_path TEXT, quality_status TEXT,
                metadata_verification_status TEXT, metadata_candidate_json TEXT
            );
            CREATE TABLE pages(
                source_id TEXT, page_number INTEGER, text TEXT,
                PRIMARY KEY(source_id,page_number)
            );
            """
        )
        conn.execute(
            "INSERT INTO sources VALUES(?,?,?,?,?,?,?)",
            (
                self.source_id, self.digest, "paper.pdf", "paper.pdf",
                "pass", "candidate", '{"pdf_metadata_title":"A Test Paper"}',
            ),
        )
        conn.execute(
            "INSERT INTO pages VALUES(?,?,?)",
            (
                self.source_id, 2,
                "Soft sensors estimate air temperature from independent meteorological variables. "
                "The paper evaluates the model using a held-out validation dataset.",
            ),
        )
        conn.commit()
        conn.close()

    def tearDown(self):
        self.temp.cleanup()

    def record(self):
        return {
            "filename": "paper.pdf",
            "file_path": "paper.pdf",
            "source_sha256": self.digest,
            "source_id": self.source_id,
            "year": "2024",
            "title": "A Test Paper",
            "authors": "Author A",
            "doi": "10.1234/example",
            "journal_title": "Journal of Testing",
            "publisher": "Publisher",
            "issns": ["1234-5678"],
            "curator_status": "PASS",
            "venue_category": "JOURNAL",
            "scimago_quartile": "Q2",
            "scimago_match_method": "ISSN_EXACT",
        }

    def profile(self):
        return {
            "profile_name": "test",
            "categories": [{
                "category_id": "soft_sensor_architecture",
                "label": "Soft-sensor architecture",
                "evidence_type": "methodology",
                "phrases": ["soft sensor", "air temperature", "validation dataset"],
            }],
        }

    def test_source_hash_resolves_exact_source_and_extracts_unverified_candidate(self):
        result = extractor.process_one_source(
            self.db, self.record(), self.profile(),
            max_per_source_category=4, max_passage_chars=1600,
            include_review_required=False,
        )
        self.assertEqual("", result["error"])
        self.assertEqual("sha256_exact", result["identity_match_method"])
        self.assertEqual(1, len(result["candidates"]))
        candidate = result["candidates"][0]
        self.assertEqual(self.source_id, candidate["source_id"])
        self.assertEqual(2, candidate["page_number"])
        self.assertEqual("methodology", candidate["evidence_type"])
        self.assertEqual("unverified", candidate["verification_status"])
        self.assertIsNone(candidate["extracted_finding"])
        self.assertIsNone(candidate["researcher_interpretation"])

    def test_hash_mismatch_is_not_recovered_by_filename(self):
        record = self.record()
        record["source_sha256"] = "b" * 64
        record["source_id"] = "sha256:" + "b" * 64
        conn = sqlite3.connect(self.db)
        conn.row_factory = sqlite3.Row
        try:
            source, reason = extractor.resolve_source(
                conn, record, include_review_required=False
            )
        finally:
            conn.close()
        self.assertIsNone(source)
        self.assertEqual("source_hash_not_in_database", reason)

    def test_review_required_is_excluded_without_opt_in(self):
        conn = sqlite3.connect(self.db)
        conn.execute("UPDATE sources SET quality_status='review_required'")
        conn.commit()
        conn.close()
        result = extractor.process_one_source(
            self.db, self.record(), self.profile(),
            max_per_source_category=4, max_passage_chars=1600,
            include_review_required=False,
        )
        self.assertEqual("source_quality_review_required_opt_in_needed", result["error"])
        self.assertEqual([], result["candidates"])

    def test_checkpoint_resume_does_not_duplicate_candidates(self):
        checkpoint = self.root / "candidates_checkpoint.jsonl"
        first, first_errors = extractor.run_extraction(
            self.db, [self.record()], self.profile(), workers=2,
            checkpoint_path=checkpoint,
        )
        resumed, resumed_errors = extractor.run_extraction(
            self.db, [self.record()], self.profile(), workers=2,
            checkpoint_path=checkpoint, resume_from_checkpoint=checkpoint,
        )
        self.assertEqual([], first_errors)
        self.assertEqual([], resumed_errors)
        self.assertEqual([x["candidate_id"] for x in first],
                         [x["candidate_id"] for x in resumed])
        self.assertEqual(1, len(resumed))

    def test_curator_xml_selection_requires_pass_and_yearpass(self):
        xml = """<JournalCurationReport><Papers>
          <Paper status="PASS">
            <Filename>paper.pdf</Filename><FilePath>paper.pdf</FilePath>
            <SourceSHA256>aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa</SourceSHA256>
            <YearPass>true</YearPass><VenueCategory>JOURNAL</VenueCategory>
            <ScimagoQuartile>Q2</ScimagoQuartile>
          </Paper>
          <Paper status="FAIL">
            <Filename>failed.pdf</Filename><YearPass>true</YearPass>
            <VenueCategory>JOURNAL</VenueCategory><ScimagoQuartile>Q1</ScimagoQuartile>
          </Paper>
          <Paper status="PASS">
            <Filename>old.pdf</Filename><YearPass>false</YearPass>
            <VenueCategory>JOURNAL</VenueCategory><ScimagoQuartile>Q1</ScimagoQuartile>
          </Paper>
        </Papers></JournalCurationReport>"""
        report = self.root / "curator.xml"
        report.write_text(xml, encoding="utf-8")
        sources = extractor.read_curator_sources(report)
        self.assertEqual(1, len(sources))
        self.assertEqual("paper.pdf", sources[0]["filename"])
        self.assertEqual(self.source_id, sources[0]["source_id"])


if __name__ == "__main__":
    unittest.main()
