# Implementation Status

**Updated:** 2026-11-26  
**Repository ref:** architecture/mvp-baseline  
**Status rule:** Code present is not the same as locally validated.

## Implemented in the current branch

| Milestone | Implementation present | Runtime / real-data status |
|---|---|---|
| M0 — Architecture and contracts | Architecture, ADRs, contracts, governance and plans | Awaiting consolidated review |
| M1 — Extraction audit | Read-only JSONL/manifest auditor, JSON/CSV report, synthetic tests | Unit tests and 38-document local audit not yet run |
| M2 — Normalization | Legacy source/page normalization during SQLite import; portable SHA-based IDs; legacy provenance remains unknown | Local import not yet run |
| M3 — SQLite store | Version 1 schema for sources, pages, metadata candidates/verification, evidence, matrix, drafts and processing records | Local integrity/foreign-key checks pending |
| M4 — Retrieval | FTS5 page-level lexical index, exact-term search, source/page/excerpt result contract | FTS5 runtime check and corpus smoke tests pending |
| M5 — Evidence | Add/update/list/delete; page/excerpt validation; bounded selected-evidence context pack | Synthetic tests pending; no real evidence curated |
| M6 — Research synthesis and drafting | Literature matrix CRUD/export; chapter draft/section workflow; evidence-link validation | No matrix or real chapter draft has been populated; requires researcher review |
| M7 — DOCX production | New DOCX export by appending draft to a copy of the UI template; verified-metadata-only author/year citations; unverified markers | Synthetic package test pending; actual template visual check and citation-style confirmation required |

## Existing source pipeline

The earlier PDF scripts remain the only source of raw profiling/extraction:
- profile_pdfs.py
- extract_text.py
- enrich_metadata.py

They are unchanged. Do not rerun them during the MVP validation pass.

## Known source-quality candidates

Earlier GitHub inspection confirmed:
- Jiang et al. (2021) extracted output contains an early-access notice/front matter instead of the substantive review.
- New Equations for Computing Vapor Pressure and Enhancement Factor contains repeated download-watermark text across its six extracted pages.

The new real-corpus audit may find additional issues. Its results are not yet available.

## Operational design

- Source PDFs and legacy extracted JSONL remain immutable.
- SQLite and quality reports are local derived artifacts.
- Initial import excludes review_required pages by default; failed sources remain in inventory without pages indexed.
- Metadata candidates remain unverified until a researcher uses metadata-verify with a verification source.
- Exact lexical retrieval is the baseline. No embeddings, vector DB, local LLM, external API or GUI.
- Evidence and draft workflows are software capabilities; the system must not create academic content to populate empty tables.
- DOCX export does not overwrite the official template and does not claim final formatting compliance.

## Verification boundary

The implementation is committed on the architecture branch. No claim is made that the script has run on the user's Windows laptop, the existing 38 JSONL files have been audited, FTS5 works in the user's Python/SQLite build, the database has been imported, or the actual UI template has been visually validated. The local receipt is required before these items can be marked complete.