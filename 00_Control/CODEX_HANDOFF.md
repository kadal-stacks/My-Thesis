# Codex Implementation Handoff

**Purpose:** Prepare the first bounded Codex implementation task after architecture review.  
**Current design branch:** architecture/mvp-baseline.  
**First implementation branch:** create a fresh branch from the user's updated main after this architecture baseline is reviewed and merged.

## 1. First Task: Read-Only Extraction Quality Auditor

### Objective

Implement a deterministic, read-only auditor that evaluates existing page-level JSONL extraction outputs against profiling and extraction manifests. Identify structural integrity problems and content-quality review candidates without rerunning extraction or changing existing artifacts.

### Preflight

Before editing files:
- Follow root AGENTS.md and explicitly read RTK.md plus this handoff.
- Inspect Git branch, working-tree status, remote, Python version, uv version, dependency availability, and project root.
- Follow LOCAL_SYNC_GUIDE.md. The user confirms that the current GitHub-tracked files were committed from the Skripsi folder and that a pre-Git backup exists; nevertheless, inspect local status and do not assume the working tree is clean.
- Never initialize Git, clone over the populated data folder, reset, clean, or discard local changes.
- Do not pull or change branches automatically. Report the current state and the exact safe next command if synchronization is needed.
- Confirm local PDF and JSONL relative-path inventory. Compare hashes with repository manifests where feasible. Report mismatches without modifying data.
- Check whether the existing uv environment can import the current project dependencies. Do not install or upgrade packages.

### In Scope

- Inspect existing scripts, manifests, and project instructions.
- Resolve JSONL outputs portably from the configured extraction directory.
- Validate JSONL parseability, expected page count, and source hash consistency where available.
- Detect missing, duplicated, non-integer, and out-of-range page numbers.
- Count empty and low-text pages, with page numbers.
- Identify repeated boilerplate/watermark-dominated content using explainable deterministic signals.
- Flag documents with little substantive text despite successful extraction.
- Produce concise terminal summary and machine-readable JSON and CSV reports.
- Include small synthetic fixtures; do not use the 38-paper corpus as the only test data.

### Content-Heuristic Rules

- Report deterministic structural defects separately from heuristic content warnings.
- A short page alone is not a document failure; title pages, figures, equations, references, and section dividers can be short.
- Detect repeated normalized lines across pages and report occurrence count/page numbers. Avoid treating ordinary repeated headers/footers as proof of unusable content.
- Detect watermark/access-notice dominance from generic text patterns and low substantive-text volume. Do not hardcode known filenames or expected corpus results.
- For the one-page notice-style PDF, use transparent generic signals such as unusually small total text plus early-access/availability notice patterns.
- Heuristic thresholds must be documented in the report and should be configurable or centralized in code.
- A review_required warning must state the specific signal that triggered it.

### Path-Safety Rules

- Resolve manifest output filenames beneath the configured extraction directory.
- If a manifest contains an absolute Windows output_file path, use its basename only and resolve it beneath the configured extraction directory.
- Reject paths that escape the extraction directory.
- Never open an arbitrary absolute path copied from a manifest.
- Do not use machine-specific absolute paths as canonical identities.
- Do not search the entire disk to recover a missing output.

### Out of Scope

- Re-running profiling or extraction.
- Opening or modifying source PDFs during this audit.
- OCR or PDF rewriting.
- Metadata correction.
- SQLite database creation.
- FTS5 indexing/search.
- Semantic embeddings or LLM calls.
- Moving, deleting, or overwriting existing artifacts.
- Changing source PDFs, JSONL, manifests, or metadata candidate files.
- Installing or upgrading dependencies.

### Target Paths

Script: tools/literature_pipeline/scripts/audit_extraction.py

Local-only reports:
- 01_Literature/index/quality/extraction_quality.json
- 01_Literature/index/quality/extraction_quality.csv

Generated corpus-derived reports must remain local and should be ignored by Git.

### Severity Model

- pass: no deterministic anomaly or content heuristic warning detected.
- review_required: heuristic/content anomaly requires human inspection.
- fail: structural failure such as missing output, malformed JSONL, hash mismatch between manifest and JSONL, or page coverage mismatch.

Document status is fail if a structural check fails; otherwise review_required if any content heuristic triggers; otherwise pass.

### Tests

Use Python standard-library unittest and temporary directories. Do not add test dependencies.

Required fixtures:
- valid multi-page extraction.
- empty page.
- malformed JSONL line.
- duplicated page number.
- missing page number.
- out-of-range/non-integer page number.
- manifest-to-record hash mismatch.
- repeated watermark-only pages.
- short notice-style single-page document.
- manifest with absolute Windows output path that resolves safely beneath a custom extraction directory.
- path traversal or output path escaping the configured extraction directory.

### Acceptance Criteria

- Runs under the existing uv environment on Windows 11 / Python 3.13+.
- Supports explicit project root, manifest paths, and extraction directory.
- Does not modify or delete any input file.
- Does not invoke network access, external APIs, OCR, or an LLM.
- Handles one malformed document without crashing the full corpus audit.
- Reports filename and physical page number for page-level findings.
- JSON and CSV contain the same document-level outcome and enough detail to inspect every warning.
- Deterministic output for identical input, apart from an explicit generation timestamp.
- Synthetic tests pass.
- Real-corpus audit writes only under 01_Literature/index/quality/.
- Test run and real-corpus report are recorded separately.
- Work receipt lists exact files read/created/modified/deleted and actual command/test results.

### Required Work Protocol

1. Before implementation, inspect current scripts, manifests, and relevant project instructions.
2. Present a brief plan and expected file changes.
3. Implement the smallest coherent solution.
4. Run focused standard-library tests.
5. Run the auditor against existing corpus without rerunning extraction or opening PDFs.
6. Inspect the report for false positives and explain findings for the two known candidates.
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
