# Codex Implementation Handoff

**Purpose:** Prepare the first bounded Codex implementation task after architecture review.  
**Current design branch:** architecture/mvp-baseline.  
**First implementation branch:** create a fresh branch from the user's updated main after this architecture baseline is reviewed and merged.

## 1. First Task: Read-Only Extraction Quality Auditor

### Objective

Implement a deterministic, read-only auditor that evaluates the existing page-level JSONL extraction outputs against profiling and extraction manifests. Identify structural integrity problems and content-quality review candidates without rerunning extraction or changing existing artifacts.

### In Scope

- Inspect existing scripts, manifests, and project instructions.
- Resolve JSONL files portably from project root and extraction directory.
- Validate JSONL parseability.
- Validate source identity/hash consistency where available.
- Compare expected page count with actual page records.
- Detect missing, duplicated, non-integer, or out-of-range page numbers.
- Count empty and low-text pages.
- Identify repeated boilerplate/watermark-dominated content using explainable deterministic signals.
- Flag documents with little substantive text despite successful extraction.
- Produce concise terminal summary and machine-readable JSON and CSV review reports.
- Include small synthetic fixtures; do not use the 38-paper corpus as the only test data.

### Out of Scope

- Re-running profiling or extraction.
- OCR or PDF rewriting.
- Metadata correction.
- SQLite database creation.
- FTS5 indexing/search.
- Semantic embeddings or LLM calls.
- Moving, deleting, or overwriting existing artifacts.
- Changing source PDFs, JSONL, manifests, or metadata candidate files.
- Installing a dependency unless a concrete blocker is demonstrated and approved.

### Target Paths

Proposed script: tools/literature_pipeline/scripts/audit_extraction.py

Proposed local-only reports:
- 01_Literature/index/quality/extraction_quality.json
- 01_Literature/index/quality/extraction_quality.csv

Generated corpus-derived reports should be ignored by Git unless the user explicitly asks to publish them.

### Severity Model

- pass: no deterministic anomaly detected by configured checks.
- review_required: heuristic/content anomaly requires human inspection.
- fail: structural failure such as missing output, malformed JSONL, source hash mismatch, or page coverage mismatch.

Do not label a PDF defective solely because a page is short. Figures, equations, references, title pages, or notices may legitimately have little extractable text.

### Known Baseline Review Candidates

1. Jiang et al. (2021), A Review on Soft Sensors for Monitoring, Control, and Optimization of Industrial Processes.pdf: one extracted page contains an early-access notice and bibliographic front matter, not the substantive review.
2. New Equations for Computing Vapor Pressure and Enhancement Factor.pdf: six extracted pages contain only the repeated unauthenticated-download watermark.

The auditor must detect and explain these conditions; do not hardcode filenames or expected outcomes.

### Acceptance Criteria

- Runs under existing uv project environment on Windows 11 / Python 3.13+.
- Works against custom project, manifest, and extraction paths.
- Does not modify or delete any input file.
- Does not invoke network access, external APIs, OCR, or an LLM.
- Handles one malformed document without crashing the full corpus audit.
- Reports filename and physical page number for page-level findings.
- Deterministic output for identical input, apart from an explicit generation timestamp.
- Tests cover valid, empty, malformed, duplicated-page, missing-page, watermark-only, and changed-hash fixtures.
- Test run and real-corpus report are recorded separately.
- Real-corpus run writes only under 01_Literature/index/quality/.
- Work receipt lists exact files read/created/modified/deleted and actual command/test results.

### Local Preflight Before Implementation

Before changing files, perform read-only checks of the current working directory, Git repository status, remotes, Python version, uv version, and existing environment. Follow LOCAL_SYNC_GUIDE.md. The earlier audit reported that the Skripsi folder was not a Git repository; verify current state rather than assuming git pull is available. Never initialize Git or clone over the populated data folder. Compare local PDF and JSONL relative paths and hashes with the repository inventory where feasible. Report mismatches before proceeding.

### Required Work Protocol

1. Before implementation, inspect current scripts, manifests, and relevant project instructions.
2. Present a brief plan and expected file changes.
3. Implement the smallest coherent solution.
4. Run focused tests.
5. Run the auditor against existing corpus without rerunning extraction.
6. Inspect report for false positives and confirm the two known candidates are flagged for defensible reasons.
7. Do not proceed to OCR, SQLite, indexing, or other tasks. Report and wait.

## 2. Subsequent Implementation Sequence

After audit review:
1. Resolve or document manual review decisions for problematic PDFs.
2. Normalize portable source and page records from existing JSONL/manifests without re-extracting PDFs.
3. Implement versioned SQLite schema and importer.
4. Verify FTS5 capability and implement lexical retrieval.
5. Add page/context retrieval and evidence records.
6. Add bounded evidence context export for ChatGPT-assisted research.
7. Add literature matrix and synthesis workflow.
8. Add citation validation and template-based DOCX generation.

Each stage receives its own bounded Codex task and acceptance criteria. Do not implement all stages in one Codex session.
