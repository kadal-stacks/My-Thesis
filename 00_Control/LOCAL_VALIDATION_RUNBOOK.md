# Local Validation Runbook — Thesis Copilot M1–M7

This runbook is for Codex on the user's Windows 11 machine. The Python implementation is committed on branch architecture/mvp-baseline. GitHub cannot execute scripts against the user's local corpus; Codex must run the commands below in the existing Skripsi folder.

## 0. Preserve the workspace

1. Inspect the current branch and run git status --short.
2. Confirm the existing pre-Git backup remains available.
3. Fetch origin and inspect whether origin/architecture/mvp-baseline is ahead.
4. If the working tree is clean, switch to or create a tracking branch for architecture/mvp-baseline and pull with --ff-only.
5. If any local changes exist, stop and report them. Do not reset, clean, stash, overwrite, clone over the folder, or discard changes.
6. Do not delete, move, untrack, re-extract, or OCR any source PDF or legacy JSONL.

## 1. M1 — Extraction audit

From tools/literature_pipeline:

    uv run --no-sync python -m unittest discover -s tests -p "test_*.py" -v
    uv run --no-sync python scripts/thesis_copilot.py doctor
    uv run --no-sync python scripts/thesis_copilot.py audit-extraction

Inspect:
- 38 expected source/extraction records.
- pass, review_required and fail counts.
- exact filename and physical page for every structural/content issue.
- empty and low-text pages; these now trigger human review rather than silently passing.
- the two known candidates: Jiang et al. early-access/front-matter anomaly (confirm its extent page by page) and New Equations watermark-only pages.
- any false positive/false negative caused by the heuristic thresholds.

The audit command exits with code 1 when one or more individual documents have structural failures. This is not automatically a corpus-wide stop. Confirm that the manifest/report is readable and that failures are isolated to named documents. The importer keeps those source records in the inventory and excludes their page text from search. Continue with the other quality-pass documents when the corpus-level manifests are coherent.

## 2. M2–M4 — Normalize, store and index

Only proceed after the audit finishes and its output is inspected:

    uv run --no-sync python scripts/thesis_copilot.py db-init
    uv run --no-sync python scripts/thesis_copilot.py db-import
    uv run --no-sync python scripts/thesis_copilot.py db-check

Default import indexes only documents marked pass. Review-required documents remain represented in the source inventory but their pages are excluded from the default index. Failed documents must not be indexed. Do not pass --include-review-required during the initial run.

Check:
- source and page counts in normalization_report.json.
- no hash/page coverage errors.
- SQLite integrity_check is ok and foreign_key_violations is empty.
- FTS5 is available.
- repeated db-import with unchanged source pages is safe and preserves existing evidence.
- if extracted page content or source quality changes after evidence is curated, import must abort rather than replace or orphan the cited page; preserve the database and investigate the changed source before proceeding.

Run exact-term smoke queries based on the current corpus:

    uv run --no-sync python scripts/thesis_copilot.py search "soft sensor" --limit 10
    uv run --no-sync python scripts/thesis_copilot.py search "humidity" --limit 10
    uv run --no-sync python scripts/thesis_copilot.py search "anomaly detection" --limit 10

For one returned hit, call page with its exact source_id and physical page number. Record the command, exit code and a compact result summary. Do not claim semantic recall from exact-term smoke tests.

## 3. M5 — Evidence workflow

The commands and schema are implemented. Do not manufacture real evidence records to make the database look populated. Use only researcher-selected excerpts checked against the PDF. Evidence starts unverified; source_checked and researcher_verified require human action. A non-literal transcription correction requires a --locator-note explaining what was checked against the PDF.

Validate CRUD and context-pack behavior using synthetic unit tests. If a real evidence item is manually created, preserve source_id, filename and physical page. Never label extracted text as researcher-verified automatically.

## 4. M6 — Literature matrix and drafting

The matrix/draft workflow is available but should remain empty until its contents are curated from the papers:
- add matrix facts only when supported by the paper;
- leave fields blank when not reported;
- connect substantive fields to evidence UUIDs;
- preserve contradiction and limitations;
- do not create synthetic research gaps or write thesis claims merely to populate the database.

Create a small temporary smoke draft only if needed to test Markdown export and validation. Clearly label it as a test and do not place it in the real thesis folder.

## 5. M7 — DOCX export

The generator appends a draft to a new copy of the provided UI template. It does not overwrite the original. Unit tests verify DOCX package-level behavior only.

Before using an actual thesis draft:
- create a clearly labelled temporary smoke draft;
- export it to a new path under 03_Proposal/drafts;
- open the result in Microsoft Word or LibreOffice;
- inspect page breaks, headers/footers, margins, fonts, heading styles, numbering and table of contents;
- compare against the current university template and official writing guide;
- report visual differences. Do not silently change the official template.

Citation style is not assumed. Section-level evidence links are emitted as visible [CITATION TO FORMAT] or [VERIFY CITATION] placeholders after section text; this does not establish sentence-level citation placement. Unknown or rejected evidence links block export, and non-pass source quality is flagged. Researchers must place citations at the correct claim locations and confirm the UI's required citation style before using exported references as final.

## 6. Required work receipt

Return:
- current branch and clean/dirty status before and after;
- Python and uv versions;
- exact commands and exit codes;
- unit-test count and failures;
- M1 audit summary and filenames/pages needing review;
- normalization source/page counts and skipped/error counts;
- SQLite integrity and foreign-key results;
- FTS5 availability and search smoke-test hits;
- DOCX smoke-test path and visual inspection result, or explicit reason not run;
- exact files created/modified/deleted;
- any blocker or false positive/negative.

## Stop conditions

Stop and report rather than improvise when:
- local changes are present before sync;
- branch synchronization risks overwriting work;
- profiling and extraction manifests are unreadable or inventory counts are materially inconsistent;
- hash/page-coverage failures affect many sources or cannot be isolated to specific documents;
- a quality-pass document fails validation during import (import errors must be resolved before search is trusted);
- FTS5 is unavailable;
- SQLite integrity or foreign-key checks fail;
- DOCX template cannot be parsed or rendering differs materially.

An isolated document-level audit failure (including the known Jiang page-coverage problem) is quarantined by the importer and must not prevent indexing unrelated pass-quality papers. A review_required source (including the known watermark-only paper) stays out of default search. Keep both visible in the quality report for later human disposition.

Do not start OCR, vector embeddings, local LLM setup, a GUI, cloud APIs, or new infrastructure in this pass.
