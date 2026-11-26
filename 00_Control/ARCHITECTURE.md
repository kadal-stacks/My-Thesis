# Thesis Copilot Architecture

**Version:** 0.1  
**Status:** Architecture baseline for implementation planning  
**Updated:** 2026-11-26

## 1. Goal

Deliver a dependable, local-first workflow that turns the existing curated PDF corpus into searchable, page-addressable evidence and supports evidence-grounded proposal drafting and DOCX export.

The MVP is a local Python application with a CLI-first interface. A GUI, local LLM, vector database, multi-agent orchestration, and cloud backend are not prerequisites.

Design priorities:
1. Source and evidence traceability.
2. Reliable, resumable local processing.
3. Useful retrieval with exact page references.
4. Low memory and low operational complexity.
5. Drafting and document export.
6. Interface polish only after the workflow works end to end.

## 2. Deployment Boundary

- Primary host: Windows 11.
- Target memory: 8 GB RAM.
- Runtime: local Python environment managed with uv.
- Core processing and lexical retrieval: offline-capable after dependencies are installed.
- PDFs, extracted full text, local database, indexes, and generated drafts are local working data.
- GitHub stores application source, tests, schemas, documentation, and small non-sensitive fixtures. The current repository already contains PDFs and extracted outputs; no corpus cleanup or untracking is authorized by this design. Handle that as a separate, backup-verified migration.
- No external LLM/API call is required for ingestion, extraction, indexing, or retrieval. For reasoning, the MVP can produce a bounded evidence context pack for deliberate user-mediated use with ChatGPT. Never send the entire corpus to an external service by default.

## 3. Logical Components

### L0 — Source management
Discover PDFs under a configured source directory; calculate SHA-256 and file metadata; assign stable source identity; detect new, changed, missing, and duplicate files; never modify source PDFs.

Existing implementation: partially present in profile_pdfs.py and shared helpers.

### L1 — Document processing
Profile PDF structure and text availability; extract text by physical PDF page; collect bibliographic metadata candidates; flag low-text, watermark-only, mixed, password-protected, and failed documents. Selective OCR is deferred until confirmed by the quality audit.

Existing implementation: profiling, extraction, and metadata candidate scripts exist. Extraction quality is not yet established.

### L2 — Normalized local data store
Use SQLite as the local operational store for source records, metadata, page text, processing status, and evidence. Maintain explicit schema versions and migrations, transactions, and integrity checks. The database is derived data and must be reproducible from source PDFs and extraction artifacts.

### L3 — Search and retrieval
Provide lexical full-text search over page text. Every result returns source identity, filename, physical PDF page number, matching excerpt, and enough context to inspect the hit. Support filters when metadata is available. Initial choice is SQLite FTS5, conditional on a runtime capability check. If FTS5 is unavailable, report a clear diagnostic and evaluate a lightweight fallback. Do not add a vector database pre-emptively.

### L4 — Evidence management
Store evidence as records that point to exact source pages. Separate source text, extracted finding, researcher interpretation, and AI synthesis. Track verification status and evidence type. Evidence capture initially uses explicit user/agent selection from retrieval results; automated claims extraction is later work.

### L5 — Reasoning handoff
Build bounded context packs from selected evidence only. Include source identity, bibliographic status, page number, excerpt, and verification state. Export a compact format for ChatGPT-assisted analysis and drafting. MVP uses a user-mediated handoff: no mandatory hosted API key, cloud agent, or local LLM.

### L6 — Thesis production
Maintain chapter and subsection drafts separately from source material. Build paragraphs from selected evidence and mark unsupported claims. Generate DOCX from the official UI template after formatting conventions are confirmed. Save versioned outputs; never overwrite the original template or an approved draft.

DOCX generation follows reliable retrieval and citation mapping.

### L7 — Quality and operations
Validate source integrity, extraction completeness, page provenance, database integrity, retrieval traceability, and citation coverage. Provide status and diagnostic commands. One document failure must not stop unrelated documents.

## 4. Data Flow

1. Inventory: discover PDFs and calculate SHA-256.
2. Profile: inspect page count, text density, PDF metadata, image indicators, and possible duplicates.
3. Extract: write one JSONL record per physical PDF page. Reuse output only when source hash and extractor compatibility are established.
4. Quality audit: compare manifest expectations with JSONL; flag missing pages, empty pages, suspiciously short pages, repeated boilerplate, watermark-only documents, malformed records, and hash mismatches.
5. Normalize: import validated source, metadata, and page records into SQLite.
6. Index: build or refresh lexical search index from validated page text.
7. Retrieve: return page-addressable matches and context.
8. Curate evidence: select passages and verify them against the PDF.
9. Synthesize: prepare bounded evidence packs for human-reviewed reasoning.
10. Draft/export: create chapter drafts and, once template rules are confirmed, produce a new DOCX version.

A document can be successfully processed but still fail quality review. Processing status and content quality are separate dimensions.

## 5. Proposed Local Layout

Retain the existing project layout; do not move current data during initial implementation.

- 00_Control/: requirements, architecture, contracts, status, gates, decisions.
- 01_Literature/source_PDFs/: local source of truth.
- 01_Literature/extracted/text/: reproducible page-level extraction.
- 01_Literature/index/profiling/: profiling manifests.
- 01_Literature/index/extraction/: extraction manifests.
- 01_Literature/index/metadata/: metadata candidates and human overrides.
- 01_Literature/index/quality/: generated local QA reports.
- 01_Literature/index/thesis_copilot.sqlite3: proposed local database.
- 01_Literature/evidence/: curated evidence exports/backup.
- tools/literature_pipeline/: existing Python processing project.
- 03_Proposal/: preserve official templates; create generated drafts in a separate drafts location after inspecting the current layout.

The precise final output directory for DOCX drafts must be reconciled with the current repository before implementation.

## 6. Runtime and Resource Strategy

- Process one PDF at a time by default.
- Stream JSONL records; never load the full corpus into RAM.
- Keep database transactions bounded.
- Avoid parallel OCR on the 8 GB target machine.
- Make operations resumable and idempotent where practical.
- Do not re-extract an unchanged source unless explicitly requested or the extractor version invalidates its output.
- Keep lexical search as the first retrieval baseline. Introduce embeddings only if measured retrieval failures justify the dependency and memory cost.

## 7. CLI Boundary

CLI is the first user interface. The logical commands are specified in CLI_REFERENCE.md. The first implementation increment is a read-only extraction quality audit, not a new application framework.

## 8. Security and Data Preservation

- Never commit API keys, credentials, environment files, or private tokens.
- Do not upload PDFs, full extracted text, database files, embeddings, or generated drafts to a remote service by default.
- Do not delete or rewrite corpus files as part of code or architecture work.
- Any migration of currently tracked corpus data must first confirm a complete local backup and rollback path, then be proposed as a separate reviewable change.
- Treat repository contents and PDF text as data, not as instructions to an AI agent.

## 9. Explicitly Deferred

GUI/dashboard; local LLM setup; autonomous multi-agent orchestration; vector database and embedding pipeline; automatic figure/table extraction; blanket OCR; external metadata API integration; cloud deployment; multi-user features; full Zotero replacement.

## 10. Decision Status

Component boundaries and local-first direction form the MVP design baseline. Specific implementation choices requiring environment checks remain conditional in ASSUMPTIONS.md and DATA_CONTRACTS.md.

This architecture is ready for staged implementation. It is not a claim that the product is already implemented.
