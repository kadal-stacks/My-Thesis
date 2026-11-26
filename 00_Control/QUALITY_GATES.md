# Quality Gates

**Status:** Proposed testable gates for MVP  
**Updated:** 2026-11-26

A command completing with exit code 0 is not sufficient evidence that the research workflow is correct. Each gate needs an observable check.

## QG-01 — Source Integrity
Pass when every source has a full SHA-256 and stable identity; source PDFs remain unchanged; duplicate hashes are reported with all paths preserved.
Evidence: inventory report, checksum comparison, fixture test.

## QG-02 — Manifest and Provenance Integrity
Pass when every output identifies its source hash; every page has a 1-based physical page number; canonical paths are corpus-root-relative; missing legacy provenance is explicitly unknown rather than invented.
Evidence: manifest validation and schema tests.

## QG-03 — Extraction Structural Integrity
Pass when every JSONL file parses; observed records match expected page coverage unless a documented partial status exists; page numbers are unique and in range; manifest and page hashes agree; missing, duplicate, malformed, and empty records are reported.
Evidence: read-only extraction audit, including synthetic fixtures.

## QG-04 — Extraction Content Quality
Pass when no unresolved high-impact anomaly remains unreviewed for documents intended for indexing; watermark-only and repeated-boilerplate documents are flagged; low-text pages are reported with source and physical page number; thresholds are documented as heuristics.
Evidence: quality report and human review queue. Short pages alone are not failure evidence.

## QG-05 — Metadata Integrity
Pass when candidate and verified metadata are distinct; missing values remain unknown; a verified record has a verification source; publication year is not inferred from PDF creation date alone.
Evidence: schema validation and metadata override review.

## QG-06 — Database Integrity
Pass when schema version is recorded; foreign-key checks succeed; migrations are safely guarded; failed import does not corrupt the previous valid database; SQLite FTS5 support is checked at runtime.
Evidence: tests on temporary databases and migration fixtures.

## QG-07 — Search Traceability
Pass when every hit resolves to a source and physical page; excerpts can be reloaded from page records; filtering preserves provenance; a small relevance test set returns expected known documents for exact-term queries.
Evidence: retrieval tests and hand-checked query set.

## QG-08 — Evidence Integrity
Pass when every evidence item links to a source and page; source excerpt is separate from finding and interpretation; verification is explicit; unverified/rejected evidence is not exported as verified.
Evidence: schema constraints and round-trip tests.

## QG-09 — Context Pack Integrity
Pass when only selected evidence is included; each excerpt includes source identity, filename, page, and metadata verification state; context size is bounded; omissions/truncation are explicit; exporter adds no unsupported claim.
Evidence: deterministic export fixture.

## QG-10 — Draft and DOCX Integrity
Pass when generated documents are new outputs, never overwrites of official templates; citations resolve to known metadata; unsupported claims are flagged; structure and formatting are checked against confirmed UI requirements.
Evidence: DOCX inspection and manual template comparison.

## QG-11 — Offline and Resource Operation
Pass when core inventory, audit, import, and lexical retrieval work without network once dependencies are installed; all-page corpus is not loaded into RAM; processing is bounded and resumable; no hidden external API call occurs.
Evidence: network-disabled smoke test and resource-aware implementation review.

## First Audit Task Test Gate

The M1 auditor uses Python standard-library unittest and temporary directories. No new test dependency is needed. Minimum fixture coverage is specified in CODEX_HANDOFF.md. Real corpus findings are reported separately from synthetic test results. The auditor must not open source PDFs or rewrite existing extraction outputs.

## Gate Status at Baseline

| Gate | Status | Reason |
|---|---|---|
| QG-01 | Partial | Hashing exists; immutability not regression-tested |
| QG-02 | Partial | Hash and page number exist; absolute manifest paths remain |
| QG-03 | Not verified | No dedicated page-record audit |
| QG-04 | Review required | Notice-only and watermark-only candidates confirmed |
| QG-05 | Partial | Candidate and override artifacts exist; verification workflow not implemented |
| QG-06 | Not implemented | No SQLite store |
| QG-07 | Not implemented | No retrieval index |
| QG-08 | Not implemented | No evidence store |
| QG-09 | Not implemented | No context pack exporter |
| QG-10 | Not implemented | No DOCX generator |
| QG-11 | Partial | Scripts are local; complete offline behavior not tested |
