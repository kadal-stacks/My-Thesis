# Quality Gates

**Updated:** 2026-11-26  
**Status:** Testable gates implemented in code; local validation pending.

| Gate | Pass condition | Evidence / current status |
|---|---|---|
| QG-01 Source integrity | Full SHA-256 identity; original PDFs unchanged; duplicate paths preserved | Existing profiler computes hashes. Local hash comparison and immutability check pending |
| QG-02 Provenance | Page IDs derive from full hash and physical page number; portable relative paths; unknown historical provenance remains unknown | Importer implements canonical IDs; real corpus check pending |
| QG-03 Structural extraction | JSONL parses; page coverage is complete; page numbers unique/in-range; profiling/extraction page counts and hashes agree | Auditor and synthetic tests committed; local run pending |
| QG-04 Content quality | Empty/low-text pages and watermark/notice/boilerplate patterns are surfaced for human review | Heuristics committed; inspect real report and false positives/negatives |
| QG-05 Metadata | Candidate/verified values separated; verified values require a verification source | metadata-verify command committed; no local metadata verification claimed |
| QG-06 Database | Schema version, integrity and foreign keys checked; imports are transaction-bound | SQLite schema and db-check committed; Windows runtime pending |
| QG-07 Search | FTS5 returns exact source/page identity and excerpt; default excludes review_required and fail | FTS5 implementation committed; runtime and relevance smoke test pending |
| QG-08 Evidence | Evidence links to source/page; excerpt is checked against page text; verification state explicit | CRUD implementation and tests committed; test execution pending |
| QG-09 Context pack | Only selected evidence exported; provenance and verification preserved; size capped | Exporter and tests committed; local test pending |
| QG-10 Draft/DOCX | Draft evidence links checked; template not overwritten; only verified metadata used for citations | Validator/exporter committed; synthetic test and actual visual formatting check pending |
| QG-11 Offline/resource | Deterministic operations need no external APIs; page-level records streamed/queried locally | Code uses standard library and local files; no network-disabled local run claimed |

## Runtime review policy

- A structural audit failure is not silently downgraded to a heuristic warning.
- A review_required document is excluded from the default FTS index.
- A failed document is never returned from search, even when review-required inclusion is enabled.
- An evidence item never becomes verified because it was imported or exported.
- A matrix row cannot be marked verified without supporting researcher_verified evidence.
- A citation is not formatted from candidate metadata.
- DOCX export writes a new file and refuses to overwrite the official template.
- Synthetic unit tests and actual local corpus/visual checks are separate acceptance evidence.