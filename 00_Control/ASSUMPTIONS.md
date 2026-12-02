# Assumptions and Open Decisions

**Updated:** 2026-11-26

This document separates confirmed constraints from proposals that still require validation. An assumption must not silently become an implementation fact.

## 1. Confirmed Direction

| ID | Statement | Status | Consequence |
|---|---|---|---|
| A-01 | Primary host is Windows 11 | Confirmed by project context | Test PowerShell workflows |
| A-02 | Target device has 8 GB RAM | Confirmed by project context | Low-memory sequential processing |
| A-03 | Core literature processing should be local-first | Confirmed product direction | No cloud dependency for processing |
| A-04 | Python and uv are current processing stack | Observed in repository | Reuse existing environment |
| A-05 | Curated corpus currently contains 38 PDFs | Verified in repository | Baseline corpus size |
| A-06 | Evidence must retain source and page references | PRD and AGENTS requirement | Enforce in data contracts |
| A-07 | Human verification is required for substantive academic claims | PRD and AGENTS requirement | Keep explicit verification states |

## 2. Proposed Technical Choices

| ID | Proposal | Status | Validation required |
|---|---|---|---|
| A-08 | SQLite as operational database | Proposed | Check schema and migration design |
| A-09 | SQLite FTS5 for lexical retrieval | Proposed, conditional | Verify FTS5 on actual Windows Python/SQLite runtime |
| A-10 | CLI-first user interface | Proposed | Validate command ergonomics |
| A-11 | Page-level JSONL remains import/interchange format | Proposed | Confirm legacy compatibility |
| A-12 | SHA-256 is content identity | Proposed | Handle duplicate paths and changed content |
| A-13 | ChatGPT reasoning uses manually selected context packs | Proposed MVP boundary | Confirm acceptable handoff format and privacy |
| A-14 | No local LLM in MVP | Proposed scope constraint | Revisit only for concrete need |
| A-15 | No vector database until lexical retrieval is evaluated | Proposed | Revisit only with measured retrieval failures |
| A-16 | Selective OCR only | PRD direction | Select OCR engine only after QA triage |

## 3. Open Product Decisions

| ID | Decision | Blocks |
|---|---|---|
| D-01 | Official thesis writing guide and template rules | Final DOCX formatting |
| D-02 | Required citation style | Citation formatter |
| D-03 | Zotero/BibTeX integration | External reference integration |
| D-04 | Which of the 38 papers are core/eligible literature | Literature curation and synthesis |
| D-05 | Whether PDFs and full-text outputs remain on private GitHub or migrate to local-only storage | Repository hygiene migration |
| D-06 | Whether a small GUI is needed after CLI MVP | UI work |
| D-07 | Exact proposal outline and supervisor-specific requirements | Final drafting workflow |

## 4. Known Risks

- The tracked repository contains PDFs and extracted full text. Private GitHub is not equivalent to local-only storage. Do not remove or migrate data until a complete local copy and rollback path are confirmed.
- Two extracted outputs are confirmed review candidates: Jiang et al. early-access notice and New Equations watermark-only PDF. Their disposition requires source-level verification.
- Existing manifests contain absolute Windows paths. Canonical future contracts must be portable.
- Current dependency range requires Python 3.13 or newer; local compatibility must be verified before changing dependencies.
- Repository contains a UI DOCX template and presentation templates. Inspect formatting rules only when document production is scheduled.

## 5. Decision Log

Record accepted decisions with date, rationale, alternatives, consequences, and affected contracts. Do not use this page to imply a proposed choice has been implemented.
