from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "thesis_copilot.py"
spec = importlib.util.spec_from_file_location("thesis_copilot", SCRIPT)
tc = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(tc)


class AuditTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.outdir = self.root / "text"
        self.outdir.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def write_jsonl(self, name, rows):
        path = self.outdir / name
        path.write_text("".join(json.dumps(x) + "\n" for x in rows), encoding="utf-8")
        return path

    def item(self, name, pages, digest="a" * 64):
        return {"filename": "fixture.pdf", "page_count": pages, "profile_page_count": pages,
                "sha256": digest, "profile_sha256": digest, "output_file": name}

    def test_valid_multipage_document(self):
        rows = [
            {"page_number": 1, "sha256": "a" * 64, "text": "Introduction to the physical model and its assumptions."},
            {"page_number": 2, "sha256": "a" * 64, "text": "Methods describe the sensor and the calibration experiment."},
        ]
        self.write_jsonl("valid.jsonl", rows)
        result = tc.audit_document(self.item("valid.jsonl", 2), self.outdir)
        self.assertEqual("pass", result["status"])

    def test_profiling_and_extraction_page_count_mismatch_fails(self):
        rows = [
            {"page_number": 1, "sha256": "a" * 64, "text": "First substantive page with enough content."},
            {"page_number": 2, "sha256": "a" * 64, "text": "Second substantive page with enough content."},
        ]
        self.write_jsonl("count-mismatch.jsonl", rows)
        item = self.item("count-mismatch.jsonl", 2)
        item["profile_page_count"] = 3
        result = tc.audit_document(item, self.outdir)
        self.assertEqual("fail", result["status"])
        self.assertTrue(any(
            "profiling_extraction_page_count_mismatch" in issue
            for issue in result["structural_issues"]
        ))

    def test_missing_manifest_source_hash_fails(self):
        self.write_jsonl("missing-hash.jsonl", [
            {"page_number": 1, "sha256": "a" * 64, "text": "A substantive page of source text."}
        ])
        item = self.item("missing-hash.jsonl", 1)
        item["extraction_sha256"] = None
        result = tc.audit_document(item, self.outdir)
        self.assertEqual("fail", result["status"])
        self.assertIn("missing_or_invalid_extraction_manifest_sha256", result["structural_issues"])

    def test_missing_profiling_record_fails(self):
        self.write_jsonl("orphan-extraction.jsonl", [
            {"page_number": 1, "sha256": "a" * 64, "text": "A substantive page of source text."}
        ])
        item = self.item("orphan-extraction.jsonl", 1)
        item["profile_record_missing"] = True
        result = tc.audit_document(item, self.outdir)
        self.assertEqual("fail", result["status"])
        self.assertIn("missing_profiling_manifest_record", result["structural_issues"])

    def test_missing_expected_page_count_fails(self):
        self.write_jsonl("missing-count.jsonl", [
            {"page_number": 1, "sha256": "a" * 64, "text": "A substantive page of source text."}
        ])
        item = self.item("missing-count.jsonl", 1)
        item["page_count"] = None
        result = tc.audit_document(item, self.outdir)
        self.assertEqual("fail", result["status"])
        self.assertIn("missing_or_invalid_expected_page_count", result["structural_issues"])

    def test_empty_page_is_reported_but_not_automatically_failure(self):
        rows = [
            {"page_number": 1, "sha256": "a" * 64, "text": ""},
            {"page_number": 2, "sha256": "a" * 64, "text": "A substantive scientific page with distinct content."},
        ]
        self.write_jsonl("empty.jsonl", rows)
        result = tc.audit_document(self.item("empty.jsonl", 2), self.outdir)
        self.assertIn(1, result["empty_pages"])
        self.assertEqual("review_required", result["status"])
        self.assertIn("empty_pages_present", result["content_warnings"])

    def test_low_text_pages_require_human_review(self):
        self.write_jsonl("low-text.jsonl", [
            {"page_number": 1, "sha256": "a" * 64, "text": "tiny"},
            {"page_number": 2, "sha256": "a" * 64,
             "text": "A substantive scientific page with enough distinct content."},
        ])
        result = tc.audit_document(self.item("low-text.jsonl", 2), self.outdir)
        self.assertEqual([1], result["low_text_pages"])
        self.assertEqual("review_required", result["status"])
        self.assertIn("low_text_pages_present", result["content_warnings"])

    def test_malformed_jsonl_fails(self):
        (self.outdir / "bad.jsonl").write_text('{"page_number":1}\n{broken\n', encoding="utf-8")
        result = tc.audit_document(self.item("bad.jsonl", 1), self.outdir)
        self.assertEqual("fail", result["status"])
        self.assertTrue(any("jsonl_parse_error" in x for x in result["structural_issues"]))

    def test_duplicate_missing_out_of_range_and_noninteger_pages_fail(self):
        rows = [
            {"page_number": 1, "sha256": "a" * 64, "text": "one"},
            {"page_number": 1, "sha256": "a" * 64, "text": "duplicate"},
            {"page_number": 3, "sha256": "a" * 64, "text": "outside"},
            {"page_number": "x", "sha256": "a" * 64, "text": "bad number"},
        ]
        self.write_jsonl("pages.jsonl", rows)
        result = tc.audit_document(self.item("pages.jsonl", 2), self.outdir)
        self.assertEqual("fail", result["status"])
        joined = " ".join(result["structural_issues"])
        self.assertIn("duplicate_page_numbers", joined)
        self.assertIn("missing_pages", joined)
        self.assertIn("out_of_range_pages", joined)
        self.assertIn("invalid_page_number", joined)

    def test_hash_mismatch_fails(self):
        self.write_jsonl("hash.jsonl", [{"page_number": 1, "sha256": "b" * 64, "text": "text"}])
        result = tc.audit_document(self.item("hash.jsonl", 1), self.outdir)
        self.assertEqual("fail", result["status"])
        self.assertIn("manifest_page_hash_mismatch", result["structural_issues"])

    def test_missing_page_hash_is_structural_failure(self):
        self.write_jsonl("nohash.jsonl", [{"page_number": 1, "text": "text"}])
        result = tc.audit_document(self.item("nohash.jsonl", 1), self.outdir)
        self.assertEqual("fail", result["status"])
        self.assertTrue(any("missing_or_invalid_source_hash" in x for x in result["structural_issues"]))

    def test_profile_and_extraction_manifest_hash_mismatch_fails(self):
        self.write_jsonl("profile-hash.jsonl", [{"page_number": 1, "sha256": "a" * 64, "text": "text"}])
        item = self.item("profile-hash.jsonl", 1)
        item["profile_sha256"] = "b" * 64
        result = tc.audit_document(item, self.outdir)
        self.assertEqual("fail", result["status"])
        self.assertIn("profiling_extraction_manifest_hash_mismatch", result["structural_issues"])

    def test_repeated_watermark_is_review_required(self):
        text = "Unauthenticated | Downloaded 11/22/26 07:13 AM UTC"
        rows = [{"page_number": n, "sha256": "a" * 64, "text": text} for n in range(1, 7)]
        self.write_jsonl("watermark.jsonl", rows)
        result = tc.audit_document(self.item("watermark.jsonl", 6), self.outdir)
        self.assertEqual("review_required", result["status"])
        self.assertIn("watermark_dominated_document", result["content_warnings"])

    def test_short_notice_page_is_review_required(self):
        self.write_jsonl("notice.jsonl", [{
            "page_number": 1, "sha256": "a" * 64,
            "text": "This article is available online. Early Access version. Published online."
        }])
        result = tc.audit_document(self.item("notice.jsonl", 1), self.outdir)
        self.assertEqual("review_required", result["status"])
        self.assertIn("notice_dominated_short_document", result["content_warnings"])

    def test_windows_absolute_path_resolves_by_basename(self):
        resolved = tc.safe_manifest_output(
            r"C:\Users\SomeUser\Documents\Skripsi\01_Literature\extracted\text\paper.jsonl",
            self.outdir,
        )
        self.assertEqual(self.outdir.resolve() / "paper.jsonl", resolved)

    def test_path_traversal_is_rejected(self):
        with self.assertRaises(ValueError):
            tc.safe_manifest_output("../../outside.jsonl", self.outdir)

    def test_relative_nested_output_path_is_preserved(self):
        nested = self.outdir / "section"
        nested.mkdir()
        resolved = tc.safe_manifest_output("section/paper.jsonl", self.outdir)
        self.assertEqual(nested.resolve() / "paper.jsonl", resolved)


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.db = self.root / "test.sqlite3"
        self.fts = tc.db_init(self.db)
        self.sid = "sha256:" + "c" * 64
        self.conn = tc.connect(self.db)
        self.conn.execute(
            "INSERT INTO sources VALUES(?,?,?,?,?,?,?,?,?,?,?)",
            (self.sid, "c" * 64, "paper.pdf", "paper.pdf", 123, 1, "ok", "pass",
             json.dumps({"pdf_metadata_title": "Test paper"}), "candidate", tc.stamp())
        )
        self.conn.execute(
            "INSERT INTO pages VALUES(?,?,?,?,?,?,?,?,?)",
            (self.sid + ":p000001", self.sid, 1,
             "This is a source excerpt about soft sensors and process monitoring.",
             68, "unknown_legacy", None, None, "pass")
        )
        if self.fts:
            self.conn.execute("INSERT INTO pages_fts VALUES(?,?,?,?,?)",
                               (self.sid + ":p000001", self.sid, "paper.pdf", 1,
                                "This is a source excerpt about soft sensors and process monitoring."))
        self.conn.commit()

    def tearDown(self):
        self.conn.close()
        self.tmp.cleanup()

    def test_search_has_page_provenance(self):
        if not self.fts:
            self.skipTest("SQLite build does not include FTS5")
        rows = tc.do_search(self.db, "soft sensors", 5, False, None)
        self.assertEqual(1, len(rows))
        self.assertEqual(1, rows[0]["page_number"])
        self.assertEqual(self.sid, rows[0]["source_id"])

    def test_nonliteral_evidence_requires_a_locator_note(self):
        with self.assertRaisesRegex(ValueError, "must not be empty"):
            tc.add_evidence(
                self.db, self.sid, 1, "direct_quote", "   ",
                None, None, False
            )
        with self.assertRaises(ValueError):
            tc.add_evidence(
                self.db, self.sid, 1, "direct_quote", "corrected transcription",
                None, None, True
            )
        eid = tc.add_evidence(
            self.db, self.sid, 1, "direct_quote", "corrected transcription",
            None, None, True, "Transcription manually checked against the PDF image."
        )
        c = tc.connect(self.db)
        try:
            note = c.execute("SELECT locator_note FROM evidence WHERE evidence_id=?", (eid,)).fetchone()[0]
            self.assertIn("checked against the PDF", note)
        finally:
            c.close()

    def test_evidence_round_trip_and_context_pack(self):
        eid = tc.add_evidence(
            self.db, self.sid, 1, "supporting_statement",
            "soft sensors and process monitoring", "Identifies the topic",
            "Potentially relevant to the research question", False
        )
        tc.evidence_update(self.db, eid, "Finding", "Interpretation", "source_checked")
        pack = tc.context_pack(self.db, [eid], 5000)
        self.assertIn(eid, pack)
        self.assertIn("Physical PDF page: 1", pack)
        self.assertIn("source excerpt", pack.lower())

    def test_matrix_and_draft_validation(self):
        eid = tc.add_evidence(
            self.db, self.sid, 1, "methodology",
            "soft sensors and process monitoring", None, None, False
        )
        mid = tc.matrix_add(
            self.db, self.sid,
            {"methodology": "Documented in source", "main_findings": "Not yet verified"},
            [eid], "candidate"
        )
        self.assertTrue(mid)
        count = tc.matrix_export(self.db, self.root / "matrix.csv")
        self.assertEqual(1, count)
        did = tc.draft_create(self.db, "Bab II", "Bab II", None)
        tc.draft_section(self.db, did, "Soft Sensor", "A draft paragraph.", [eid], None)
        check = tc.draft_check(self.db, did)
        self.assertEqual("review_required", check["status"])
        self.assertTrue(any(x["issue"] == "evidence_not_verified" for x in check["findings"]))

    def test_docx_export_creates_copy_and_preserves_template(self):
        did = tc.draft_create(self.db, "Draft title", "Bab I", None)
        tc.draft_section(self.db, did, "Background", "A paragraph.", [], None)
        template = self.root / "template.docx"
        output = self.root / "generated.docx"
        document = ET.Element("{%s}document" % tc.W)
        body = ET.SubElement(document, "{%s}body" % tc.W)
        p = ET.SubElement(body, "{%s}p" % tc.W)
        r = ET.SubElement(p, "{%s}r" % tc.W)
        t = ET.SubElement(r, "{%s}t" % tc.W)
        t.text = "Template content"
        sect = ET.SubElement(body, "{%s}sectPr" % tc.W)
        with zipfile.ZipFile(template, "w") as z:
            z.writestr("word/document.xml", ET.tostring(document, encoding="utf-8", xml_declaration=True))
            z.writestr("[Content_Types].xml", "<Types/>")
        before = template.read_bytes()
        result = tc.export_docx(self.db, did, template, output)
        self.assertTrue(output.is_file())
        self.assertEqual(before, template.read_bytes())
        self.assertTrue(result["template_preserved"])
        with zipfile.ZipFile(output) as z:
            xml = ET.fromstring(z.read("word/document.xml"))
            text = "".join(x.text or "" for x in xml.findall(".//{%s}t" % tc.W))
            self.assertIn("Draft title", text)
            self.assertIn("Background", text)


    def test_docx_exports_section_evidence_as_citation_placeholder(self):
        eid = tc.add_evidence(
            self.db, self.sid, 1, "supporting_statement",
            "soft sensors and process monitoring", "Relevant finding", None, False
        )
        tc.evidence_update(self.db, eid, None, None, "researcher_verified")
        tc.metadata_verify(
            self.db, self.sid, "Verified paper title", "Author One; Author Two", "2024",
            "Publisher article page", "Journal of Testing", None
        )
        did = tc.draft_create(self.db, "Citation trace test", "Bab II", None)
        tc.draft_section(self.db, did, "Related work", "A claim supported by this paper.", [eid], None)
        template = self.root / "citation-template.docx"
        output = self.root / "citation-output.docx"
        with zipfile.ZipFile(template, "w") as z:
            z.writestr(
                "word/document.xml",
                "<w:document xmlns:w='%s'><w:body><w:sectPr/></w:body></w:document>" % tc.W
            )
        tc.export_docx(self.db, did, template, output)
        with zipfile.ZipFile(output) as z:
            xml = ET.fromstring(z.read("word/document.xml"))
            text = "".join(x.text or "" for x in xml.findall(".//{%s}t" % tc.W))
        self.assertIn("[CITATION TO FORMAT:", text)
        self.assertIn("Author One; Author Two", text)
        self.assertIn("2024", text)
        self.assertIn("PDF p. 1", text)

    def test_docx_refuses_unknown_section_evidence(self):
        did = tc.draft_create(self.db, "Unknown evidence test", None, None)
        missing = "12345678-1234-1234-1234-123456789012"
        section_id = tc.draft_section(self.db, did, "Unsupported", "Claim.", [], None)
        c = tc.connect(self.db)
        try:
            c.execute(
                "UPDATE draft_sections SET evidence_ids=? WHERE section_id=?",
                (json.dumps([missing]), section_id)
            )
            c.commit()
        finally:
            c.close()
        template = self.root / "unknown-template.docx"
        output = self.root / "unknown-output.docx"
        with zipfile.ZipFile(template, "w") as z:
            z.writestr(
                "word/document.xml",
                "<w:document xmlns:w='%s'><w:body/></w:document>" % tc.W
            )
        with self.assertRaisesRegex(ValueError, "unknown evidence IDs"):
            tc.export_docx(self.db, did, template, output)
        self.assertFalse(output.exists())

    def test_docx_preserves_template_namespace_prefixes(self):
        did = tc.draft_create(self.db, "Namespace preservation", None, None)
        template = self.root / "namespace-template.docx"
        output = self.root / "namespace-output.docx"
        source_xml = (
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<w:document xmlns:w="' + tc.W + '" '
            'xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" '
            'xmlns:w14="http://schemas.microsoft.com/office/word/2010/wordml" '
            'mc:Ignorable="w14"><w:body><w:sectPr/></w:body></w:document>'
        )
        with zipfile.ZipFile(template, "w") as z:
            z.writestr("word/document.xml", source_xml)
        tc.export_docx(self.db, did, template, output)
        with zipfile.ZipFile(output) as z:
            output_xml = z.read("word/document.xml").decode("utf-8")
        self.assertIn('mc:Ignorable="w14"', output_xml)
        self.assertIn('xmlns:w14="http://schemas.microsoft.com/office/word/2010/wordml"', output_xml)
        self.assertIn("<w:sectPr", output_xml)

    def test_docx_cannot_overwrite_template(self):
        did = tc.draft_create(self.db, "Title", None, None)
        template = self.root / "template.docx"
        with zipfile.ZipFile(template, "w") as z:
            z.writestr("word/document.xml", "<w:document xmlns:w='%s'><w:body/></w:document>" % tc.W)
        with self.assertRaises(ValueError):
            tc.export_docx(self.db, did, template, template)

    def test_docx_does_not_overwrite_existing_generated_output(self):
        did = tc.draft_create(self.db, "Title", None, None)
        template = self.root / "template.docx"
        output = self.root / "existing.docx"
        with zipfile.ZipFile(template, "w") as z:
            z.writestr("word/document.xml", "<w:document xmlns:w='%s'><w:body/></w:document>" % tc.W)
        output.write_bytes(b"existing artifact")
        with self.assertRaises(FileExistsError):
            tc.export_docx(self.db, did, template, output)
        self.assertEqual(b"existing artifact", output.read_bytes())




class ImportTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.db = self.root / "corpus.sqlite3"
        (self.root / tc.PROFILE).parent.mkdir(parents=True, exist_ok=True)
        (self.root / tc.EXTRACTION).parent.mkdir(parents=True, exist_ok=True)
        (self.root / tc.METADATA).parent.mkdir(parents=True, exist_ok=True)
        outdir = self.root / tc.EXTRACTED
        outdir.mkdir(parents=True, exist_ok=True)

        good_hash = "d" * 64
        review_hash = "e" * 64
        good_output = outdir / "good.jsonl"
        review_output = outdir / "review.jsonl"
        good_rows = [
            {"source_file": "good.pdf", "source_relative_path": "good.pdf",
             "sha256": good_hash, "page_number": 1,
             "text": "Soft sensor calibration and process monitoring."},
            {"source_file": "good.pdf", "source_relative_path": "good.pdf",
             "sha256": good_hash, "page_number": 2,
             "text": "The experiment compares two model configurations."},
        ]
        review_rows = [
            {"source_file": "review.pdf", "source_relative_path": "review.pdf",
             "sha256": review_hash, "page_number": 1,
             "text": "Review-only watermark fixture."},
        ]
        good_output.write_text("".join(json.dumps(x) + "\n" for x in good_rows), encoding="utf-8")
        review_output.write_text("".join(json.dumps(x) + "\n" for x in review_rows), encoding="utf-8")

        profiles = [
            {"filename": "good.pdf", "relative_path": "good.pdf", "size_bytes": 100,
             "sha256": good_hash, "page_count": 2, "status": "ok"},
            {"filename": "review.pdf", "relative_path": "review.pdf", "size_bytes": 50,
             "sha256": review_hash, "page_count": 1, "status": "ok"},
        ]
        extracts = [
            {"filename": "good.pdf", "relative_path": "good.pdf", "sha256": good_hash,
             "status": "ok", "page_count": 2, "pages_extracted": 2,
             "output_file": str(good_output)},
            {"filename": "review.pdf", "relative_path": "review.pdf", "sha256": review_hash,
             "status": "ok", "page_count": 1, "pages_extracted": 1,
             "output_file": str(review_output)},
        ]
        metadata = [
            {"filename": "good.pdf", "pdf_metadata_title": "Good paper",
             "pdf_metadata_author": "Candidate Author", "doi_candidates": [],
             "year_candidates_with_context": []}
        ]
        tc.writej(self.root / tc.PROFILE, {"documents": profiles})
        tc.writej(self.root / tc.EXTRACTION, {"documents": extracts})
        tc.writej(self.root / tc.METADATA, {"documents": metadata})
        tc.writej(self.root / tc.AUDIT_JSON, {"documents": [
            {"filename": "good.pdf", "status": "pass"},
            {"filename": "review.pdf", "status": "review_required"},
        ]})

    def tearDown(self):
        self.tmp.cleanup()

    def test_import_normalizes_pages_and_is_idempotent(self):
        first = tc.do_import(self.root, self.db, include_review=False)
        self.assertEqual(2, first["sources_imported"])
        self.assertEqual(2, first["pages_imported"])
        self.assertEqual(1, first["sources_skipped"])
        self.assertEqual([], first["errors"])

        second = tc.do_import(self.root, self.db, include_review=False)
        self.assertEqual(2, second["pages_imported"])
        check = tc.db_check(self.db)
        self.assertEqual("ok", check["integrity_check"])
        self.assertEqual([], check["foreign_key_violations"])
        self.assertTrue(check["fts_page_count_matches"])
        self.assertEqual(2, check["counts"]["pages"])
        self.assertEqual(2, check["counts"]["source_locations"])

        rows = tc.do_search(self.db, "calibration", 10, False, None)
        self.assertEqual(1, len(rows))
        self.assertEqual("good.pdf", rows[0]["filename"])
        blocked = tc.do_search(self.db, "watermark", 10, False, None)
        self.assertEqual([], blocked)


    def test_reimport_unchanged_source_preserves_curated_evidence(self):
        tc.do_import(self.root, self.db, include_review=False)
        sid = "sha256:" + "d" * 64
        eid = tc.add_evidence(
            self.db, sid, 1, "supporting_statement", "Soft sensor calibration",
            "Curated finding", "Researcher interpretation", False
        )
        second = tc.do_import(self.root, self.db, include_review=False)
        self.assertEqual([], second["errors"])
        c = tc.connect(self.db)
        try:
            preserved = c.execute(
                "SELECT evidence_id FROM evidence WHERE evidence_id=?", (eid,)
            ).fetchone()
            self.assertIsNotNone(preserved)
            self.assertEqual(2, c.execute(
                "SELECT COUNT(*) FROM pages WHERE source_id=?", (sid,)
            ).fetchone()[0])
            self.assertEqual("ok", tc.db_check(self.db)["integrity_check"])
        finally:
            c.close()

    def test_reimport_refuses_to_replace_pages_referenced_by_evidence(self):
        tc.do_import(self.root, self.db, include_review=False)
        sid = "sha256:" + "d" * 64
        tc.add_evidence(
            self.db, sid, 1, "supporting_statement", "Soft sensor calibration",
            "Curated finding", None, False
        )
        path = self.root / tc.EXTRACTED / "good.jsonl"
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
        rows[0]["text"] = "Changed source-page text after evidence curation."
        path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "after evidence was curated"):
            tc.do_import(self.root, self.db, include_review=False)
        c = tc.connect(self.db)
        try:
            old_text = c.execute(
                "SELECT text FROM pages WHERE source_id=? AND page_number=1", (sid,)
            ).fetchone()[0]
            self.assertEqual(
                "Soft sensor calibration and process monitoring.", old_text
            )
            self.assertEqual(1, c.execute(
                "SELECT COUNT(*) FROM evidence WHERE source_id=?", (sid,)
            ).fetchone()[0])
        finally:
            c.close()

    def test_stale_extraction_hash_removes_previously_indexed_pages(self):
        tc.do_import(self.root, self.db, include_review=False)
        extracts = tc.loadj(self.root / tc.EXTRACTION)
        extracts["documents"][0]["sha256"] = "f" * 64
        tc.writej(self.root / tc.EXTRACTION, extracts)
        result = tc.do_import(self.root, self.db, include_review=False)
        self.assertTrue(any("manifest hash mismatch" in x["error"] for x in result["errors"]))
        c = tc.connect(self.db)
        try:
            sid = "sha256:" + "d" * 64
            self.assertEqual(0, c.execute(
                "SELECT COUNT(*) FROM pages WHERE source_id=?", (sid,)
            ).fetchone()[0])
            self.assertEqual(0, c.execute(
                "SELECT COUNT(*) FROM pages_fts WHERE source_id=?", (sid,)
            ).fetchone()[0])
        finally:
            c.close()

    def test_reaudit_removes_pages_when_source_becomes_review_required(self):
        tc.do_import(self.root, self.db, include_review=False)
        audit = tc.loadj(self.root / tc.AUDIT_JSON)
        audit["documents"][0]["status"] = "review_required"
        tc.writej(self.root / tc.AUDIT_JSON, audit)
        tc.do_import(self.root, self.db, include_review=False)
        c = tc.connect(self.db)
        try:
            pages = c.execute("SELECT COUNT(*) FROM pages WHERE source_id=?",
                              ("sha256:" + "d" * 64,)).fetchone()[0]
            fts = c.execute("SELECT COUNT(*) FROM pages_fts WHERE source_id=?",
                            ("sha256:" + "d" * 64,)).fetchone()[0]
            self.assertEqual(0, pages)
            self.assertEqual(0, fts)
        finally:
            c.close()

    def test_review_required_can_only_be_searched_by_explicit_opt_in(self):
        tc.do_import(self.root, self.db, include_review=True)
        default_hits = tc.do_search(self.db, "watermark", 10, False, None)
        opt_in_hits = tc.do_search(self.db, "watermark", 10, True, None)
        self.assertEqual([], default_hits)
        self.assertEqual(1, len(opt_in_hits))
        self.assertEqual("review_required", opt_in_hits[0]["quality_status"])

    def test_researcher_metadata_verification_is_explicit_and_recorded(self):
        tc.do_import(self.root, self.db, include_review=False)
        sid = "sha256:" + "d" * 64
        tc.metadata_verify(
            self.db, sid, "Verified title", "Author One; Author Two", "2024",
            "Publisher article page", "Journal of Testing", "10.1234/example"
        )
        c = tc.connect(self.db)
        try:
            source = c.execute("SELECT metadata_verification_status FROM sources WHERE source_id=?", (sid,)).fetchone()
            self.assertEqual("verified", source["metadata_verification_status"])
            verified = c.execute(
                "SELECT COUNT(*) FROM bibliographic_metadata WHERE source_id=? AND verification_status='verified'",
                (sid,)
            ).fetchone()[0]
            self.assertEqual(5, verified)
        finally:
            c.close()


if __name__ == "__main__":
    unittest.main()
