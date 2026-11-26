# Codex Implementation Handoff — Thesis Copilot M1–M7

**Implementation branch:** architecture/mvp-baseline  
**Repository:** kadal-stacks/My-Thesis  
**Primary local root:** user's existing Skripsi folder  
**Current goal:** run and validate the integrated MVP implementation on the original Windows corpus.

## Scope already added to this branch

- M1: read-only extraction quality audit.
- M2: legacy manifest/JSONL normalization during idempotent SQLite import.
- M3: versioned SQLite schema, foreign keys and integrity check.
- M4: SQLite FTS5 page-level lexical search with source/page provenance.
- M5: evidence CRUD and bounded selected-evidence context export.
- M6: literature matrix, evidence-linked drafts and verification-state checks.
- M7: conservative DOCX export that appends a draft to a new copy of the UI template.

Implementation entry point: tools/literature_pipeline/scripts/thesis_copilot.py  
Tests: tools/literature_pipeline/tests/test_thesis_copilot.py  
CLI reference: 00_Control/CLI_REFERENCE.md  
Local validation sequence: 00_Control/LOCAL_VALIDATION_RUNBOOK.md

The new CLI uses Python standard library only. Existing PDF profiling/extraction scripts remain unchanged and must not be rerun during this validation.

## Required execution

Follow LOCAL_VALIDATION_RUNBOOK.md exactly. Start with a read-only local Git preflight. Do not pull over dirty changes, reset, clean, or discard data.

Run unit tests, doctor and the real-corpus audit. Inspect the report before importing. Then run db-init, db-import (without --include-review-required), db-check and exact-term search smoke tests. Use the official template only for a temporary smoke export and inspect the result visually before treating DOCX output as usable.

Do not populate the matrix or thesis draft with invented facts. Software capability is implemented; real research content remains dependent on paper review and researcher curation.

## Safety constraints

- Never modify, delete, relocate or re-extract source PDFs or legacy JSONL.
- Do not open source PDFs during the read-only extraction audit.
- Do not use OCR, external APIs, embeddings, vector DB, local LLM or GUI in this pass.
- Do not upload local database, extracted text, evidence, drafts or DOCX outputs to GitHub.
- Review-required and failed source text is excluded from the default FTS index.
- Candidate metadata remains candidate until a researcher records its trusted verification source.
- Never overwrite the official DOCX template.
- Do not merge PR #1. User review and merge approval remain separate.

## Acceptance and reporting

Use the exact tests and acceptance criteria in LOCAL_VALIDATION_RUNBOOK.md. Report all commands, exit codes, counts and real-corpus anomalies. Tests against synthetic fixtures do not replace the actual 38-document audit. Package-level DOCX tests do not replace visual template inspection.

Stop on any structural hash/page coverage mismatch, dirty workspace, unsafe sync, FTS5 failure, failed database integrity check or serious DOCX template issue.