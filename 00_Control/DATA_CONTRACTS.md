# Data Contracts

**Version:** 0.2  
**Status:** Proposed canonical contracts for MVP  
**Updated:** 2026-11-26

This document is the canonical source for normalized records exchanged between ingestion, quality audit, SQLite, retrieval, and evidence workflows. Existing JSONL/CSV artifacts are legacy-compatible inputs until migrations are implemented.

## 1. Global Rules

- UTF-8 text.
- PDF page numbers are 1-based physical PDF page numbers, not printed page labels.
- Source identity is content-addressed by full SHA-256. Store the full 64-character digest; never use a truncated output filename suffix as identity.
- Canonical source paths are POSIX-style paths relative to the configured corpus root, never machine-specific absolute paths. The local corpus-root location is configuration, not a portable record field.
- Timestamps use ISO 8601 with timezone. Missing historical timestamps remain null.
- Unknown values remain null or use an explicit unknown enum; never invent provenance or bibliographic facts.
- Every normalized record carries a schema version.
- Source content, extracted finding, researcher interpretation, and AI synthesis remain separate.

## 2. Source Record

| Field | Type | Required | Description |
|---|---|---:|---|
| schema_version | string | Yes | Initially 1.0 |
| source_id | string | Yes | sha256:<full-lowercase-sha256> |
| source_relative_path | string | Yes | POSIX path relative to configured corpus root |
| filename | string | Yes | Original filename |
| sha256 | string | Yes | Full SHA-256 |
| size_bytes | integer | Yes | Source file size |
| page_count | integer | Yes | Physical page count |
| discovered_at | datetime/null | Yes | Null only for legacy records with unavailable time |
| last_seen_at | datetime/null | Yes | Null only for legacy records with unavailable time |
| processing_status | enum | Yes | discovered, profiled, extracted, quality_review, indexed, error |
| quality_status | enum | Yes | not_assessed, pass, review_required, fail |

Byte-identical duplicates may share a content-derived source_id. Preserve every path as a separate source-location record or alias. The MVP corpus uses one configured source root; support for multiple roots must use explicit root identifiers rather than absolute paths in canonical records.

## 3. Bibliographic Metadata

Fields: title; ordered authors; publication_year; venue; volume; issue; pages; doi; url; publication_type; verification_status; verification_source; verified_at; notes.

verification_status values:
- candidate: machine-extracted suggestion, not yet checked.
- verified: checked against the article itself or a trusted bibliographic record; verification_source is required.
- rejected: candidate was checked and found incorrect or inapplicable.
- unknown: no reliable value is available.

Candidate extraction and verified overrides must remain distinct. A candidate never becomes verified solely because a DOI or title string was extracted.

## 4. Extracted Page Record

One JSONL object per physical PDF page.

| Field | Type | Required | Description |
|---|---|---:|---|
| schema_version | string | Yes | Canonical record version |
| page_id | string | Yes | Deterministic source/page identity |
| source_id | string | Yes | Content-addressed source identity |
| source_sha256 | string | Yes | Full source digest |
| source_relative_path | string | Yes | Path relative to configured corpus root |
| filename | string | Yes | Original filename |
| page_number | integer | Yes | 1-based physical page number |
| text | string | Yes | Extracted page text; may be empty |
| text_char_count | integer | Yes | Count derived from normalized text |
| extraction_method | enum | Yes | pymupdf_text, ocr, unknown_legacy |
| extracted_at | datetime/null | Yes | Null if historical time was not recorded |
| extractor_version | string/null | Yes | Null if historical version was not recorded |

Deterministic page identity format:

    sha256:<full-lowercase-sha256>:p<6-digit-1-based-page-number>

Example page suffix: p000001. This ID is derived from the source digest and physical page number; it does not claim that the PDF's printed page label is the same.

Legacy compatibility:
- Current JSONL fields: source_file, source_relative_path, sha256, page_number, text.
- source_relative_path is currently relative to the configured input PDF root.
- The canonical normalized record keeps this corpus-root-relative path. The configured local corpus root supplies the machine-specific base directory.
- Derive source_id and page_id from the full SHA-256 and page_number.
- Derive text_char_count from text.
- Historical extracted_at and extractor_version are unavailable in legacy JSONL and must remain null.
- Set extraction_method to unknown_legacy unless provenance for the specific record is independently established. Do not infer a tool version from the current script alone.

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

Initial verification_status values:
- unverified: captured but not checked against the source.
- source_checked: user or agent has located and checked the passage in the original PDF.
- researcher_verified: researcher accepts the evidence and its interpretation for use.
- rejected: passage or interpretation is not suitable for the intended claim.

Evidence must include a page number and source identity. Multi-page evidence must be represented by linked records or an explicitly modeled page range. Source excerpt is a transcription or bounded excerpt of the selected source passage; interpretation must not be placed in that field.

## 6. Literature Matrix Record

Minimum fields: matrix_entry_id; source_id; research_objective; methodology; sample_or_dataset; variables_or_focus; instruments_or_data_sources; analysis_method; main_findings; limitations; relevance_to_current_research; supporting_evidence_ids; verification_status; updated_at.

Unknown fields remain null or explicitly not_reported. Do not infer details from an abstract when full text is required. Every substantive matrix field should be linked to supporting evidence when the relevant page is available.

## 7. Search Result Contract

Every retrieval result must include source_id, filename, page_number, matched_excerpt, context_text, match_type, bibliographic_metadata_status, and quality_status.

A hit must resolve to a local source PDF and physical page. Search must never return a naked paragraph without provenance. Review-required or failed sources must remain discoverable as inventory records but should be clearly labelled and excluded from default evidence retrieval unless the user explicitly includes them.

## 8. SQLite Baseline

Proposed logical tables:
- schema_meta: schema version and migration state.
- sources: content-addressed source record.
- source_locations: corpus-root-relative paths and aliases.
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
- A legacy import must be reproducible from the same source JSONL and explicit configuration.

## 10. Known Legacy Limitations

Current extraction manifests store absolute Windows paths in output_file and input_directory. The JSONL records store source_relative_path relative to the input PDF root.

When resolving legacy output_file:
1. Prefer the output filename (basename) under the configured extraction directory.
2. Resolve and normalize the candidate path.
3. Confirm it remains inside the configured extraction directory.
4. Do not open arbitrary absolute paths from a manifest.
5. If the expected output is absent, report a missing output; do not search the entire drive.

The local corpus-root and extraction-directory paths belong in local configuration and must not be committed when they contain machine-specific locations.
