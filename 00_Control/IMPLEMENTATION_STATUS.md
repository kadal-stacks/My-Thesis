# Implementation Status

**Updated:** 2026-11-26  
**Repository ref:** architecture/mvp-baseline  
**Status rule:** Code present is not the same as locally validated.

**Latest CI:** Windows / CPython 3.13 — 34 standard-library tests passed; CLI `--help` passed. Run: [45747295666](https://github.com/kadal-stacks/My-Thesis/actions/runs/45747295666). This is synthetic-fixture validation, not the 38-document local corpus run.

## Implemented in the current branch

| Milestone | Implementation present | Runtime / real-data status |
|---|---|---|
| M0 — Architecture and contracts | Architecture, ADRs, contracts, governance and plans | Awaiting consolidated review |
| M1 — Extraction audit | Read-only JSONL/manifest auditor, JSON/CSV report; extraction/profile page-count and hash consistency; empty and low-text pages explicitly require human review | Latest CI result and 38-document local audit tracked separately |
| M2 — Normalization | Legacy source/page normalization during SQLite import; portable SHA-based IDs; legacy provenance remains unknown; unchanged re-import preserves curated evidence and changed cited pages fail closed | Local import not yet run |
| M3 — SQLite store | Version 1 schema for sources, pages, metadata candidates/verification, evidence, matrix, drafts and processing records | Local integrity/foreign-key checks pending |
| M4 — Retrieval | FTS5 page-level lexical index, exact-term search, source/page/excerpt result contract | FTS5 runtime check and corpus smoke tests pending |
| M5 — Evidence | Add/update/list/delete; page/excerpt validation; non-literal corrections require a locator note; bounded selected-evidence context pack | CI and local workflow validation pending; no real evidence curated |
| M6 — Research synthesis and drafting | Literature matrix CRUD/export; chapter draft/section workflow; evidence-link validation | No matrix or real chapter draft has been populated; requires researcher review |
| M7 — DOCX production | New DOCX export to a fresh template copy; section-level citation placeholders from linked evidence; unknown/rejected evidence blocks export; non-pass source quality is flagged | Synthetic package tests and actual template visual check/citation-style confirmation pending |

## Existing source pipeline

The earlier PDF scripts remain the only source of raw profiling/extraction:
- profile_pdfs.py
- extract_text.py
- enrich_metadata.py

They are unchanged. Do not rerun them during the MVP validation pass.

## Known source-quality candidates

Earlier GitHub inspection confirmed:
- Jiang et al. (2021) has an earlier-reported early-access/front-matter extraction anomaly; confirm the affected page range and overall extent in the new local audit rather than treating the whole document as unusable.
- New Equations for Computing Vapor Pressure and Enhancement Factor contains repeated download-watermark text across its six extracted pages.

The new real-corpus audit may find additional issues. Its results are not yet available.

## Operational design

- Source PDFs and legacy extracted JSONL remain immutable.
- SQLite and quality reports are local derived artifacts.
- Initial import excludes review_required pages by default; failed sources remain in inventory without pages indexed. Unchanged re-import preserves curated evidence; changed cited page content or quality status causes a fail-closed error rather than destructive replacement.
- Metadata candidates remain unverified until a researcher uses metadata-verify with a verification source.
- Exact lexical retrieval is the baseline. No embeddings, vector DB, local LLM, external API or GUI.
- Evidence and draft workflows are software capabilities; the system must not create academic content to populate empty tables.
- DOCX export does not overwrite the official template and does not claim final formatting compliance. Linked evidence is represented by section-level placeholders, not claim-positioned citations; manual citation placement and visual review remain mandatory.

## Verification boundary

The implementation is committed on the architecture branch. No claim is made that the script has run on the user's Windows laptop, the existing 38 JSONL files have been audited, FTS5 works in the user's Python/SQLite build, the database has been imported, or the actual UI template has been visually validated. The local receipt is required before these items can be marked complete.