from __future__ import annotations

import importlib.util
import json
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

    def test_v13_structural_passage_detectors_are_conservative(self):
        self.assertTrue(extractor.is_reference_section_heading("References"))
        self.assertTrue(extractor.is_reference_section_heading("9. References"))
        self.assertFalse(extractor.is_reference_section_heading(
            "The references are discussed in the following paragraph."
        ))
        self.assertTrue(extractor.is_appendix_section_heading("Appendix A"))
        self.assertTrue(extractor.is_metadata_only_passage(
            "Keywords—soft sensor, air temperature, relative humidity"
        ))
        self.assertTrue(extractor.is_metadata_only_passage("Nomenclature"))
        self.assertFalse(extractor.is_metadata_only_passage(
            "The nomenclature of the sensor is discussed below."
        ))
        self.assertTrue(extractor.is_reviewer_comment_passage(
            "Reviewer 1: Please clarify the validation split."
        ))
        self.assertFalse(extractor.is_reviewer_comment_passage(
            "The reviewer can inspect the validation split."
        ))
        self.assertTrue(extractor.is_metric_definition_passage(
            "RMSE is defined as the square root of the mean squared error."
        ))
        self.assertFalse(extractor.is_metric_definition_passage(
            "The model achieved an RMSE of 0.42 degrees Celsius."
        ))
        self.assertTrue(extractor.has_numeric_result_value(
            "The model achieved an RMSE of 0.42 degrees Celsius."
        ))
        self.assertFalse(extractor.has_numeric_result_value(
            "RMSE measures the square root of mean squared error."
        ))

    def test_structural_boundaries_are_preserved_only_when_opted_in(self):
        text = (
            "The main text explains a soft sensor method and its validation design. "
            "The estimate uses independent meteorological observations.\n\n"
            "References\n\n"
            "Smith et al. describe a soft sensor approach in a separate study."
        )
        legacy = extractor.split_page_passages(text)
        structural = extractor.split_page_passages(
            text, preserve_structural_boundaries=True
        )
        self.assertEqual(1, len(legacy))
        self.assertTrue(any(p.strip() == "References" for p in structural))
        self.assertTrue(any("main text explains" in p and "References" not in p for p in structural))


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
        self.assertEqual(self.digest, candidate["source_sha256"])
        self.assertEqual(2, candidate["page_number"])
        self.assertEqual("methodology", candidate["evidence_type"])
        self.assertEqual("soft_sensor_architecture", candidate["evidence_profile_category"])
        self.assertIn("air temperature", candidate["matched_terms"])
        page_conn = sqlite3.connect(self.db)
        try:
            page_text = page_conn.execute(
                "SELECT text FROM pages WHERE source_id=? AND page_number=2",
                (self.source_id,),
            ).fetchone()[0]
        finally:
            page_conn.close()
        self.assertIn(candidate["source_excerpt"], page_text)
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

    def test_malformed_known_hash_is_not_recovered_by_filename(self):
        record = self.record()
        record.update({"source_sha256": "not-a-sha256", "source_id": "", "source_hash_present": True, "source_hash_invalid": True})
        conn = sqlite3.connect(self.db)
        conn.row_factory = sqlite3.Row
        try:
            source, reason = extractor.resolve_source(conn, record)
        finally:
            conn.close()
        self.assertIsNone(source)
        self.assertEqual("source_hash_invalid", reason)

    def test_reference_filter_is_section_aware_across_pages_and_resumes_at_appendix(self):
        conn = sqlite3.connect(self.db)
        conn.execute(
            "UPDATE pages SET text=? WHERE source_id=? AND page_number=2",
            (
                "The soft sensor estimates air temperature from independent meteorological "
                "observations. This main-text paragraph describes the model and its evaluation "
                "on a held-out validation dataset.\\n\\nReferences\\n\\n"
                "Smith et al. describe a soft sensor for temperature estimation in a separate application.",
                self.source_id,
            ),
        )
        conn.executemany(
            "INSERT INTO pages VALUES(?,?,?)",
            [
                (
                    self.source_id, 3,
                    "Brown et al. describe a soft sensor method for sensor monitoring in a separate paper.",
                ),
                (
                    self.source_id, 4,
                    "Appendix A\n\nThe soft sensor uses an independent input check and "
                    "reports the supplementary validation procedure in this appendix.",
                ),
            ],
        )
        conn.commit()
        conn.close()

        profile = self.profile()
        profile["structural_filters"] = {
            "exclude_reference_sections": True,
            "exclude_metadata_only_passages": True,
            "exclude_reviewer_comments": True,
        }
        result = extractor.process_one_source(
            self.db, self.record(), profile,
            max_per_source_category=10, max_passage_chars=1600,
            include_review_required=False,
        )
        self.assertEqual("", result["error"])
        self.assertEqual([2, 4], [row["page_number"] for row in result["candidates"]])
        self.assertTrue(all("Smith et al." not in row["source_excerpt"] for row in result["candidates"]))

    def test_metadata_and_reviewer_passages_are_filtered_only_when_enabled(self):
        conn = sqlite3.connect(self.db)
        conn.execute(
            "UPDATE pages SET text=? WHERE source_id=? AND page_number=2",
            (
                "Keywords: soft sensor, air temperature, meteorological observations.\n\n"
                "Reviewer 1: The soft sensor validation should be clarified.",
                self.source_id,
            ),
        )
        conn.commit()
        conn.close()

        legacy = extractor.process_one_source(
            self.db, self.record(), self.profile(),
            max_per_source_category=10, max_passage_chars=1600,
            include_review_required=False,
        )
        filtered_profile = self.profile()
        filtered_profile["structural_filters"] = {
            "exclude_metadata_only_passages": True,
            "exclude_reviewer_comments": True,
        }
        filtered = extractor.process_one_source(
            self.db, self.record(), filtered_profile,
            max_per_source_category=10, max_passage_chars=1600,
            include_review_required=False,
        )
        self.assertGreater(len(legacy["candidates"]), 0)
        self.assertEqual([], filtered["candidates"])

    def test_numerical_results_can_require_values_and_exclude_metric_definitions(self):
        conn = sqlite3.connect(self.db)
        conn.execute(
            "UPDATE pages SET text=? WHERE source_id=? AND page_number=2",
            (
                "RMSE is defined as the square root of the mean squared error.\n\n"
                "The model achieved an RMSE of 0.42 degrees Celsius on the independent test set.",
                self.source_id,
            ),
        )
        conn.commit()
        conn.close()
        profile = {
            "profile_name": "numeric test",
            "structural_filters": {
                "exclude_reference_sections": True,
                "exclude_metadata_only_passages": True,
                "exclude_reviewer_comments": True,
            },
            "categories": [{
                "category_id": "numerical_results",
                "label": "Numerical results",
                "evidence_type": "numerical_finding",
                "phrases": ["rmse of", "rmse is defined as"],
                "required_any_phrases": ["rmse of", "rmse is defined as"],
                "retrieval_filters": {
                    "require_numeric_value": True,
                    "exclude_metric_definitions": True,
                },
            }],
        }
        result = extractor.process_one_source(
            self.db, self.record(), profile,
            max_per_source_category=10, max_passage_chars=1600,
            include_review_required=False,
        )
        self.assertEqual("", result["error"])
        self.assertEqual(1, len(result["candidates"]))
        self.assertIn("0.42", result["candidates"][0]["source_excerpt"])
        self.assertNotIn("defined as", result["candidates"][0]["source_excerpt"])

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

    def test_checkpoint_resume_rejects_changed_profile(self):
        checkpoint = self.root / "changed_profile_checkpoint.jsonl"
        extractor.run_extraction(
            self.db, [self.record()], self.profile(), workers=1,
            checkpoint_path=checkpoint,
        )
        changed_profile = self.profile()
        changed_profile["categories"][0]["phrases"].append("changed retrieval term")
        with self.assertRaisesRegex(ValueError, "inputs do not match"):
            extractor.run_extraction(
                self.db, [self.record()], changed_profile, workers=1,
                checkpoint_path=checkpoint, resume_from_checkpoint=checkpoint,
            )

    def test_legacy_checkpoint_without_metadata_is_rejected(self):
        checkpoint = self.root / "legacy_checkpoint.jsonl"
        checkpoint.write_text(
            json.dumps({"record_type": "source_complete", "source_key": self.source_id}) + "\n",
            encoding="utf-8",
        )
        with self.assertRaisesRegex(ValueError, "no compatible run metadata"):
            extractor.run_extraction(
                self.db, [self.record()], self.profile(), workers=1,
                checkpoint_path=checkpoint, resume_from_checkpoint=checkpoint,
            )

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

    def test_legacy_xml_infers_journal_and_uses_unique_filename_path(self):
        report = self.root / "legacy.xml"
        report.write_text("""<JournalCurationReport><Papers>
          <Paper status="PASS"><Filename>paper.pdf</Filename><FilePath>paper.pdf</FilePath>
            <YearPass>true</YearPass><JournalTitle>Journal of Testing</JournalTitle></Paper>
        </Papers></JournalCurationReport>""", encoding="utf-8")
        audit = extractor.audit_curator_report(report)
        self.assertEqual(1, audit["summary"]["total_curator_records"])
        self.assertEqual(1, audit["summary"]["venue_metadata_inferred_count"])
        self.assertEqual("JOURNAL", audit["selected_sources"][0]["venue_category"])
        eligible, stats = extractor.qualify_curator_sources(self.db, audit["selected_sources"])
        self.assertEqual(1, len(eligible))
        self.assertEqual("legacy_unique_filename_path", eligible[0]["identity_match_method"])
        self.assertEqual(0, stats["excluded_source_identity_count"])

    def test_legacy_unknown_and_nonjournal_venues_are_not_journal_eligible(self):
        report = self.root / "legacy_venues.xml"
        report.write_text("""<JournalCurationReport><Papers>
          <Paper status="PASS"><Filename>paper.pdf</Filename><YearPass>true</YearPass>
            <JournalTitle></JournalTitle></Paper>
          <Paper status="PASS"><Filename>paper.pdf</Filename><YearPass>true</YearPass>
            <JournalTitle>Conference Proceedings on Testing</JournalTitle></Paper>
        </Papers></JournalCurationReport>""", encoding="utf-8")
        audit = extractor.audit_curator_report(report)
        self.assertEqual([], audit["selected_sources"])
        counts = {item["reason"] for item in audit["excluded_records"]}
        self.assertIn("unknown_venue_unclassified", counts)
        self.assertIn("conference_venue_default_excluded", counts)
        self.assertEqual(1, audit["summary"]["conference_records_excluded_from_default_evidence"])
        self.assertEqual(1, audit["summary"]["unknown_venue_records_excluded"])
        self.assertEqual(1, audit["summary"]["non_journal_sources_require_opt_in"])

    def test_conference_is_evidence_eligible_only_with_explicit_opt_in(self):
        report = self.root / "conference_opt_in.xml"
        report.write_text("""<JournalCurationReport><Papers>
          <Paper status="PASS"><Filename>conference.pdf</Filename><YearPass>true</YearPass>
            <VenueCategory>CONFERENCE_PROCEEDINGS</VenueCategory>
            <PublicationType>conference-paper</PublicationType>
            <ConferenceName>BTW 2025</ConferenceName><ContainerTitle>BTW 2025</ContainerTitle>
          </Paper>
        </Papers></JournalCurationReport>""", encoding="utf-8")

        default_audit = extractor.audit_curator_report(report)
        self.assertEqual([], default_audit["selected_sources"])
        self.assertEqual(1, default_audit["summary"]["conference_records_excluded_from_default_evidence"])
        self.assertEqual(1, default_audit["summary"]["non_journal_sources_require_opt_in"])

        opted_in = extractor.audit_curator_report(report, include_non_journal=True)
        self.assertEqual(1, len(opted_in["selected_sources"]))
        self.assertEqual("CONFERENCE_PROCEEDINGS", opted_in["selected_sources"][0]["venue_category"])
        self.assertEqual("BTW 2025", opted_in["selected_sources"][0]["conference_name"])
        self.assertEqual(1, opted_in["summary"]["non_journal_sources_included_by_opt_in"])
        self.assertEqual(1, opted_in["summary"]["conference_records_excluded_from_default_evidence"])

    def test_unknown_or_unsupported_raw_venue_stays_excluded_with_opt_in(self):
        report = self.root / "unknown_venue.xml"
        report.write_text("""<JournalCurationReport><Papers>
          <Paper status="PASS"><Filename>unknown.pdf</Filename><YearPass>true</YearPass>
            <VenueCategory>UNRECOGNIZED_TYPE</VenueCategory></Paper>
        </Papers></JournalCurationReport>""", encoding="utf-8")
        audit = extractor.audit_curator_report(report, include_non_journal=True)
        self.assertEqual([], audit["selected_sources"])
        self.assertEqual(["UNKNOWN"], list(audit["summary"]["venue_category_counts"]))
        self.assertEqual(1, audit["summary"]["unknown_venue_records_excluded"])

    def test_thread_count_does_not_change_candidates_or_duplicate_them(self):
        second_id = "sha256:" + "c" * 64
        conn = sqlite3.connect(self.db)
        conn.execute(
            "INSERT INTO sources VALUES(?,?,?,?,?,?,?)",
            (second_id, "c" * 64, "paper2.pdf", "paper2.pdf", "pass", "candidate", "{}"),
        )
        conn.execute(
            "INSERT INTO pages VALUES(?,?,?)",
            (second_id, 1, "Soft sensors estimate air temperature from independent meteorological variables. "
             "The paper evaluates the model using a held-out validation dataset."),
        )
        conn.commit()
        conn.close()
        second = self.record()
        second.update({"filename": "paper2.pdf", "file_path": "paper2.pdf", "source_sha256": "c" * 64, "source_id": second_id})
        one, errors_one = extractor.run_extraction(
            self.db, [self.record(), second], self.profile(), workers=1,
            checkpoint_path=self.root / "workers1.jsonl",
        )
        two, errors_two = extractor.run_extraction(
            self.db, [self.record(), second], self.profile(), workers=2,
            checkpoint_path=self.root / "workers2.jsonl",
        )
        self.assertEqual([], errors_one)
        self.assertEqual([], errors_two)
        one_ids = [item["candidate_id"] for item in one]
        two_ids = [item["candidate_id"] for item in two]
        self.assertEqual(one_ids, two_ids)
        self.assertEqual(len(two_ids), len(set(two_ids)))

    def test_zero_candidate_counts_keep_all_profile_categories(self):
        output = extractor.write_outputs(
            [], [], self.root, "zero", 2,
            {"profile_name": "test", "categories": [
                {"category_id": "soft_sensor_architecture"},
                {"category_id": "sensor_fault_diagnosis"},
            ]},
            eligible_source_count=1,
            audit_summary={"total_curator_records": 1},
            sources_processed_count=1,
        )
        summary = json.loads(output["summary"].read_text(encoding="utf-8"))
        self.assertEqual(0, summary["candidate_count"])
        self.assertEqual({"soft_sensor_architecture": 0, "sensor_fault_diagnosis": 0}, summary["candidate_counts_by_category"])
        self.assertEqual(1, summary["sources_processed_without_candidates"])



class ResearchProfilePrecisionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        profile_path = Path(__file__).resolve().parents[1] / "config" / "evidence_profile_aws_soft_sensor_v1.json"
        cls.profile = extractor.load_profile(profile_path)
        cls.categories = {item["category_id"]: item for item in cls.profile["categories"]}

    def test_bearing_fault_diagnosis_is_not_sensor_fault_evidence(self):
        passage = (
            "The proposed method performs fault detection and fault diagnosis in rolling-element bearings. "
            "Vibration signals are used to identify defects in the bearing components."
        )
        score = extractor.score_passage(passage, self.categories["sensor_fault_diagnosis"])
        self.assertFalse(score["eligible"])
        self.assertEqual([], score["matched_terms"])

    def test_sensor_fault_with_explicit_sensor_anchor_is_eligible(self):
        passage = (
            "The sensor fault detection method uses residual analysis to identify sensor drift "
            "and isolate a faulty temperature sensor during operation."
        )
        score = extractor.score_passage(passage, self.categories["sensor_fault_diagnosis"])
        self.assertTrue(score["eligible"])
        self.assertIn("sensor fault detection", score["matched_terms"])
        self.assertIn("sensor drift", score["matched_terms"])

    def test_generic_component_temperature_is_not_meteorological_estimation(self):
        passage = (
            "Temperature estimation for bridge crack-width time series is performed using a constrained "
            "temporal convolutional network and temperature-coupled monitoring data."
        )
        score = extractor.score_passage(
            passage, self.categories["meteorological_temperature_estimation"]
        )
        self.assertFalse(score["eligible"])
        self.assertEqual([], score["matched_terms"])

    def test_meteorological_temperature_requires_domain_and_method_matches(self):
        generic = "The study discusses air temperature in the monitoring environment."
        generic_score = extractor.score_passage(
            generic, self.categories["meteorological_temperature_estimation"]
        )
        self.assertFalse(generic_score["eligible"])

        relevant = (
            "Air temperature reconstruction was evaluated using observations from automatic weather stations "
            "and a sparse weather station network."
        )
        relevant_score = extractor.score_passage(
            relevant, self.categories["meteorological_temperature_estimation"]
        )
        self.assertTrue(relevant_score["eligible"])
        self.assertIn("air temperature reconstruction", relevant_score["matched_terms"])
        self.assertIn("automatic weather stations", relevant_score["matched_terms"])

    def test_numerical_result_requires_result_specific_wording(self):
        generic = "The model was evaluated with RMSE as one of the reported metrics."
        generic_score = extractor.score_passage(generic, self.categories["numerical_results"])
        self.assertFalse(generic_score["eligible"])

        result = "The model achieved an RMSE of 0.84 °C and the MAE was 0.52 °C."
        result_score = extractor.score_passage(result, self.categories["numerical_results"])
        self.assertTrue(result_score["eligible"])
        self.assertIn("achieved an rmse", result_score["matched_terms"])
        self.assertIn("mae was", result_score["matched_terms"])


if __name__ == "__main__":
    unittest.main()
