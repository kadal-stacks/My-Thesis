# Local Validation Runbook — Thesis Copilot M1–M7

This runbook records how the local MVP validation was performed and how to repeat individual checks safely. It is no longer an instruction to initialize the database from scratch: the user's existing local database has already been populated and validated.

## Current validation receipt

**Reported by user on 2026-11-26.** See `IMPLEMENTATION_STATUS.md` for the complete receipt.

- Windows 11; Python 3.13.18; uv 0.13.10; SQLite 3.54.1.
- 34 unit tests passed.
- M1 audit: 38 source documents; 35 pass, 3 review_required, 0 fail.
- Import: 38 source records, 652 pages, 3 sources skipped from default page indexing.
- SQLite integrity_check: ok; foreign_key_violations: empty.
- FTS5: available; 652 FTS rows match 652 imported pages.
- Search smoke terms: `soft sensor`, `humidity`, `anomaly detection`.
- Page provenance was spot-checked for selected search results.

**Do not run `db-init` or repeat the initial `db-import` as the next step.** Preserve the existing local database and evidence records.

## 0. Preserve the workspace before any future sync or maintenance

1. Inspect `git branch --show-current` and `git status --short`.
2. Confirm the pre-Git backup remains available.
3. Fetch origin and inspect whether the remote branch is ahead.
4. If the working tree is clean, fast-forward only. If local changes exist, stop and inspect them before any sync.
5. Never reset, clean, stash, overwrite, clone over the folder, or discard changes as a shortcut.
6. Do not delete, move, re-extract, or OCR source PDFs or legacy JSONL.

## 1. Repeat unit tests only when code changes

From `tools/literature_pipeline`:

    uv run --no-sync python -m unittest discover -s tests -p "test_*.py" -v
    uv run --no-sync python scripts/thesis_copilot.py doctor

The user previously reported 34 tests passing. Repeat these after implementation changes, not merely because evidence is being curated.

## 2. Read-only checks on the existing database

When a database health check is needed:

    uv run --no-sync python scripts/thesis_copilot.py db-check
    uv run --no-sync python scripts/thesis_copilot.py search "soft sensor" --limit 10
    uv run --no-sync python scripts/thesis_copilot.py search "humidity" --limit 10
    uv run --no-sync python scripts/thesis_copilot.py search "anomaly detection" --limit 10

Use `page <source_id> <physical_pdf_page>` to inspect exact source text and provenance. Do not treat FTS5 lexical search as semantic retrieval or claim complete recall from smoke tests.

## 3. Existing corpus quality caveats

- The full Jiang et al. (2021) review is item #1 (14 pages). Item #16 is a one-page early-access notice/duplicate with the same DOI.
- Buck (1981), item #20, contains repeated watermark/download-notice text across its six pages. Inspect original PDF equations before citing.
- Khalisha thesis, item #35, has one empty physical page (PDF p. 2); this is an isolated page-level issue.
- Several metadata candidates have parser errors. Only item #33 (Nie et al., 2023) is currently verified; see `IMPLEMENTATION_STATUS.md`.

The importer excludes review_required page text from default search. Do not force those sources into the default index merely to make counts larger.

## 4. M5 — Evidence curation is now the active work

The CLI capability is implemented and the local database contains three evidence records from Nie et al. (2023). Two are source_checked and one remains unverified.

Follow `EVIDENCE_CURATION_WORKFLOW.md` for:
- per-paper review sequence;
- source-derived finding versus analyst interpretation;
- page-level excerpt verification;
- limitations and transferability notes;
- verification-state rules;
- batch prioritization.

Do not manufacture evidence, mark records verified automatically, or use an extracted snippet without checking the corresponding page in the original PDF. Keep local records and exported evidence files out of Git.

## 5. M6 — Literature matrix and drafting

The matrix and draft commands are available, but the research matrix is not yet populated with a complete reviewed evidence base. Do not create rows or prose merely to fill tables.

- Add a matrix fact only when the paper supports it.
- Leave unreported fields blank.
- Link substantive statements to evidence UUIDs.
- Preserve conflicting results and limitations.
- Do not turn a provisional interpretation into a source finding.
- Defer thesis prose until the relevant sources have been reviewed and compared.

## 6. M7 — DOCX visual validation remains pending

The generator appends a draft to a new copy of the UI template. Unit tests verify package-level behavior only.

Before using a real thesis draft:
- create a clearly labelled temporary smoke draft;
- export to a new path under `03_Proposal/drafts`;
- open the output in Word or LibreOffice;
- inspect page breaks, headers/footers, margins, fonts, heading styles, numbering, and table of contents;
- compare against the current university template and official writing guide;
- confirm the required citation style.

The generator currently emits section-level evidence placeholders, not sentence-positioned citations. This is not final UI citation-style compliance. Never overwrite or commit the official template.

## 7. Data and Git boundaries

- SQLite DB, quality reports, evidence, matrix, drafts, context packs, and generated DOCX files stay local and ignored by Git.
- Never commit source PDFs, extracted text JSONL, manifests, local database files, or thesis drafts.
- Keep metadata candidates unverified until a trusted source is recorded.
- Do not rerun profiling/extraction scripts as part of normal evidence curation.
- Do not add OCR, embeddings, vector DB, local LLM, GUI, cloud API, or new infrastructure in this phase.

## Stop conditions

Stop and report rather than improvise if local changes could be overwritten, source identity/page coverage changes, the DB integrity check fails, foreign-key violations appear, FTS5 is unavailable, or a source excerpt cannot be verified against the original PDF.
