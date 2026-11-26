# Data Contracts

**Version:** 0.1  
**Status:** Proposed canonical contracts for MVP  
**Updated:** 2026-11-26

This document is the canonical source for normalized records exchanged between ingestion, quality audit, SQLite, retrieval, and evidence workflows. Existing JSONL/CSV artifacts are legacy-compatible inputs until migrations are implemented.

## 1. Global Rules

- UTF-8 text.
- PDF page numbers are 1-based physical PDF page numbers, not printed page labels.
- Source identity is content-addressed by full SHA-256. Store the full 64-character digest; never use a truncated output filename suffix as identity.
- Canonical paths are project-relative POSIX paths. Absolute machine-specific paths are not portable identifiers.
- Timestamps use ISO 8601 with timezone.
- Unknown values remain null/empty with an explicit status where appropriate. Never infer missing bibliographic facts.
- Every normalized record carries a schema version.
- Source content, extracted finding, researcher interpretation, and AI synthesis remain separate.

## 2. Source Record

| Field | Type | Required | Description |
|---|---|---:|---|
| schema_version | string | Yes | Initially 1.0 |
| source_id | string | Yes | sha256:<full-lowercase-sha256> |
| relative_path | string | Yes | Path relative to project root |
| filename | string | Yes | Original filename |
| sha256 | string | Yes | Full SHA-256 |
| size_bytes | integer | Yes | Source file size |
| page_count | integer | Yes | Physical page count |
| discovered_at | datetime | Yes | First inventory timestamp |
| last_seen_at | datetime | Yes | Most recent inventory timestamp |
| processing_status | enum | Yes | discovered, profiled, extracted, quality_review, indexed, error |
| quality_status | enum | Yes | not_assessed, pass, review_required, fail |

Byte-identical duplicates may share a content-derived source_id. Preserve every project path as a separate source-location record or alias.

## 3. Bibliographic Metadata

Fields: title; ordered authors; publication_year; venue; volume; issue; pages; doi; url; publication_type; verification_status; verification_source; verified_at; notes.

verification_status values: candidate, verified, rejected, unknown.

Candidate extraction and verified overrides must remain distinct. A candidate never becomes verified solely because a DOI or title string was extracted.

## 4. Extracted Page Record

One JSONL object per physical PDF page.

| Field | Type | Required |
|---|---|---:|
| schema_version | string | Yes |
| page_id | string | Yes |
| source_id | string | Yes |
| source_sha256 | string | Yes |
| source_relative_path | string | Yes |
| filename | string | Yes |
| page_number | integer | Yes |
| text | string | Yes |
| text_char_count | integer | Yes |
| extraction_method | enum | Yes |
| extracted_at | datetime | Yes |
| extractor_version | string | Yes |

extraction_method initially allows pymupdf_text and ocr. OCR records must be distinguishable from native PDF text.

Illustrative record (digest and timestamp are placeholders, not real records):

    {
      "schema_version": "1.0",
      "page_id": "sha256:<digest>:p00001",
      "source_id": "sha256:<digest>",
      "source_sha256": "<full digest>",
      "source_relative_path": "01_Literature/source_PDFs/example.pdf",
      "filename": "example.pdf",
      "page_number": 1,
      "text": "Extracted page text...",
      "text_char_count": 25,
      "extraction_method": "pymupdf_text",
      "extracted_at": "2026-11-26T00:00:00Z",
      "extractor_version": "record-the-actual-version"
    }

### Compatibility with Existing JSONL

Current records use source_file, source_relative_path, sha256, page_number, and text.

The first schema migration must map these fields without re-extracting PDFs. Derive source_id from the existing full SHA-256. Do not pretend that legacy records contain extraction_method, extractor_version, or extraction timestamp; mark unavailable provenance as unknown.

## 5. Evidence Record

| Field | Type | Required |
|---|---|---:|
| evidence_id | string (UUID) | Yes |
| schema_version | string | Yes |
| source_id | string | Yes |
| page_number | integer | Yes |
| evidence_type | enum | Yes |
| source_excerpt | string | Yes |
| extracted_finding | string/null | No |
| researcher_interpretation | string/null | No |
| ai_synthesis | string/null | No |
| verification_status | enum | Yes |
| locator_note | string/null | No |
| created_at | datetime | Yes |
| updated_at | datetime | Yes |

Initial evidence_type values: direct_quote, numerical_finding, methodology, research_result, limitation, supporting_statement, contradictory_finding, research_gap_candidate.

Initial verification_status values: unverified, source_checked, researcher_verified, rejected.

Evidence must include a page number and source identity. Multi-page evidence must be represented by linked records or an explicitly modeled page range.

## 6. Literature Matrix Record

Minimum fields: matrix_entry_id; source_id; research_objective; methodology; sample_or_dataset; variables_or_focus; instruments_or_data_sources; analysis_method; main_findings; limitations; relevance_to_current_research; supporting_evidence_ids; verification_status; updated_at.

Unknown fields remain null or explicitly not_reported. Do not infer details from an abstract when full text is required.

## 7. Search Result Contract

Every retrieval result must include source_id, filename, page_number, matched_excerpt, context_text, match_type, bibliographic_metadata_status, and quality_status.

A hit must resolve to a local source PDF and physical page. Search must never return a naked paragraph without provenance.

## 8. SQLite Baseline

Proposed logical tables:
- schema_meta: schema version and migration state.
- sources: content-addressed source record.
- source_locations: project-relative paths and aliases.
- bibliographic_metadata: candidate and verified metadata with status.
- pages: extracted page text and provenance.
- page_fts: FTS5 virtual table over eligible page text.
- evidence: structured evidence records.
- literature_matrix: curated research information.
- processing_runs: operation, tool version, timestamps, status, and summary.

Use foreign keys and uniqueness constraints. Exact DDL and migrations must be implemented and tested before the database is authoritative. SQLite FTS5 support must be checked at runtime.

## 9. Versioning and Migration

- Version contracts independently from application version.
- Database changes require numbered migrations.
- Source PDFs and legacy JSONL are immutable inputs during migration.
- Migrations must be idempotent or guarded by schema version.
- Back up the database before destructive schema changes.
- Never overwrite the only copy of legacy extraction outputs.
- A failed import must leave the previous valid database usable.

## 10. Known Legacy Limitations

Current extraction manifests store absolute Windows paths in output_file and input_directory. New canonical records use project-relative paths. Legacy readers must resolve JSONL by a safe relative path or filename within the configured extraction directory; they must not assume that the original machine path exists.
