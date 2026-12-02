# MVP Execution Plan

**Version:** 0.2  
**Updated:** 2026-11-26  
**Status:** Integrated implementation committed; local validation pending.

## Outcome

A local-first Python CLI that turns the existing 38-paper corpus into searchable page-level evidence, supports curated literature comparison and evidence-linked drafting, and exports a new DOCX copy based on the university template.

## Integrated milestone implementation

| Milestone | Capability in branch | Required local/user validation |
|---|---|---|
| M0 | Architecture, ADRs, contracts, governance | Consolidated review and merge approval |
| M1 | Read-only extraction audit and synthetic fixtures | Run tests and audit all existing JSONL; review anomalies |
| M2 | Portable normalization during SQLite import | Compare counts, hashes, physical page coverage |
| M3 | SQLite schema/import and integrity check | Initialize and verify on Windows |
| M4 | FTS5 lexical search and page retrieval | Confirm runtime FTS5 and hand-check exact-term hits |
| M5 | Evidence CRUD and bounded context export | Curate real excerpts and verify against PDFs |
| M6 | Literature matrix, synthesis context and draft workflow | Researcher populates facts and evidence; no generated facts |
| M7 | Template-preserving DOCX exporter | Confirm citation style and inspect actual rendering |

## Dependency order

The code is present for all milestones, but operational execution follows:
1. Local workspace preflight and branch synchronization.
2. Unit tests and M1 extraction audit.
3. Inspect structural failures; do not index failed documents.
4. M2 normalization and M3 database initialization/import.
5. M4 FTS5 smoke tests and page traceability.
6. M5 evidence curation and context pack.
7. M6 literature matrix and chapter drafting.
8. M7 DOCX smoke export and visual template validation.

The default import includes only quality-pass pages. Review-required documents remain in inventory and are opt-in for retrieval only after review. Failed documents are never indexed.

## Human work that cannot be automated safely

- Confirm bibliographic metadata against the paper or trusted publisher record.
- Check quotations and selected passages against the original PDF.
- Decide whether a review-required document is usable, needs corrected extraction, or should be excluded.
- Curate literature matrix fields and distinguish reported findings from interpretation.
- Approve the argumentation and claims in each thesis section.
- Confirm the university citation style and DOCX rendering.

## Non-goals in this delivery

No local LLM, hosted model API, embedding pipeline, vector database, autonomous agents, OCR sweep, GUI or multi-user service. Semantic retrieval may be evaluated later only if measured lexical search failures justify it.

## Exit criteria for consolidated review

- Synthetic tests pass.
- Real 38-document extraction audit is reviewed.
- SQLite import has no unresolved structural/hash errors.
- Database integrity and foreign-key checks pass.
- FTS5 exact-term smoke queries return traceable source/page results.
- Evidence, matrix and draft workflows pass synthetic round-trip tests.
- DOCX package export passes tests and actual template rendering has been inspected.
- All unverified or unpopulated research content is clearly labelled rather than guessed.