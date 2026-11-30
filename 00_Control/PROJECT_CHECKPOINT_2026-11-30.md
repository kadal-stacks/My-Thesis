# Project Checkpoint — 2026-11-30

**Project:** Thesis Copilot  
**Repository:** https://github.com/kadal-stacks/My-Thesis  
**Base branch:** `architecture/mvp-baseline`  
**This documentation branch:** `docs/production-pipeline-and-project-memory`  
**Product direction:** Local-first, human-led, AI-assisted thesis workflow

## 1. Project objective

Thesis Copilot turns a curated scientific PDF corpus into searchable, page-addressable evidence and supports staged proposal drafting. Deterministic local processing handles routine data and document operations; AI is reserved for reasoning, synthesis, drafting, and review.

Core principles:
1. Evidence before interpretation.
2. Traceability before automation.
3. Deterministic processing before LLM reasoning.
4. Human verification for academic decisions.
5. Context efficiency without discarding necessary evidence.
6. Local research data stays local unless the user explicitly authorizes transfer.

## 2. Verified repository baseline

The remote branch `architecture/mvp-baseline` contains the M1–M7 implementation and documentation as of its 2026-11-26 baseline.

The repository's implementation status records user-reported local validation:
- Python 3.13.18, uv 0.13.10, SQLite 3.54.1.
- 34 unit tests passed.
- 38 source documents and 652 imported pages.
- Extraction audit: 35 pass, 3 review_required, 0 fail.
- 109 bibliographic metadata candidate rows; one metadata record verified at the recorded checkpoint.
- Three evidence records, all from one source, with one still unverified.
- FTS5 lexical retrieval and page provenance checks completed.
- Semantic retrieval is not implemented.
- DOCX visual validation against the real template remains pending.

These are recorded project results, not a fresh validation run performed for this documentation update. Consult `IMPLEMENTATION_STATUS.md` for source-level details and caveats.

## 3. Current code reality

The CLI in `tools/literature_pipeline/scripts/thesis_copilot.py` includes source audit, SQLite, retrieval, evidence, matrix, draft, validation, and `docx-export` commands.

Current `docx-export` is a conservative prototype: it injects basic paragraph XML into a copy of the UI template. It preserves the source template and writes a new output, but it is not yet a complete authoring system for dynamic figures, tables, equations, captions, cross-references, TOC/TOF, and Word field updates.

The current `pyproject.toml` does not include `python-docx`, `lxml`, `pywin32`, or `psutil`. These remain candidates, not installed project dependencies verified by this repository snapshot.

## 4. Newly recorded requirements and decisions

### Document production

- Use the real UI DOCX template as the formatting source of truth.
- Generate and edit a structured document through a deterministic local engine; avoid routine GUI search/replace and keyboard-driven formatting.
- Support figures, tables, editable equations, captions, automatic numbering, stable bookmarks, and native cross-references.
- Update fields, TOC, and lists after structural edits. `Ctrl+A` + `F9` remains a manual fallback, not the complete automation contract.
- Use `Ctrl+Shift+Alt+S` to inspect Word styles when useful; programmatic formatting should apply actual template styles.
- Recalibrate drafts through issue-led, targeted patches and repeated quality gates. Do not rewrite accepted sections on every pass.
- Preserve original template and every approved draft version.

See `DOCUMENT_PRODUCTION_WORKFLOW.md`.

### Evidence pipeline performance

- User intends to improve bulk processing and use multicore CPU efficiently.
- PyMuPDF does not support multithreaded use; use isolated processes where parallel PDF parsing is warranted.
- Use bounded concurrency based on measured memory per worker, available RAM, CPU, and interactive headroom.
- Workers write per-document temporary outputs; a coordinator validates/promotes files and owns SQLite writes.
- Benchmark sequential versus 2/3 workers before increasing concurrency. Keep sequential fallback and resumability.

See `EVIDENCE_PIPELINE_SCALING_PLAN.md`.

### BASE and Codex

- BASE by Christopher Kahler is a candidate local project-memory/knowledge-graph layer.
- Its current public README says Claude Code is supported and Codex is coming soon.
- Codex lifecycle hooks provide a possible local adapter point, but no BASE-Codex adapter is implemented or verified here.
- Evaluate in a disposable workspace; do not install or make it a critical dependency yet.
- Literature Pipeline remains authoritative for evidence and source provenance.

See `BASE_CODEX_INTEGRATION_ASSESSMENT.md`.

### C4-AWG

C4-AWG v1.0.0 was generated as a separate package and the user's inventory reports it is installed locally. The remote baseline inspected for this branch did not contain its skill and governance source files. `C4_AWG_INTEGRATION_STATUS.md` records this gap; publish the exact package source through local Git after the user's local-state check.

## 5. Authority and boundaries

The user remains the final authority for:
- Research direction, methodology, interpretation, and academic claims.
- Official university/supervisor requirements.
- Changes to the official DOCX template and approved drafts.
- Destructive operations, dependency additions, and architecture changes.
- Uploading any corpus, full-text extraction, database, or draft to remote services.

GitHub should store source code, tests, schemas, non-sensitive documentation, and small fixtures. Do not commit PDFs, extracted full text, SQLite databases, generated evidence, or thesis drafts by default.

## 6. Immediate implementation order

1. **Local-state checkpoint (user-owned):** inspect `git status --short --branch`, current branch, remote, and diffs. Back up local changes before any pull/merge/cherry-pick. Do not overwrite local work.
2. **Documentation sync:** review this branch and reconcile it with the local worktree. Compare C4-AWG local files with package v1.0.0 before staging.
3. **Template audit:** inspect the actual UI DOCX styles, numbering, sections, captions, fields, header/footer, and equations.
4. **DOCX proof of concept:** on a copy, generate one heading, paragraph, figure, table, equation, caption, bookmark, and cross-reference; refresh fields in Word and verify visually.
5. **Evidence benchmark:** capture the sequential baseline, then test a bounded multiprocessing prototype on a representative subset.
6. **BASE proof of concept:** only after local deterministic workflows are stable.

## 7. Latest local academic-writing installation report (2026-11-30)\n\nThe user reports these additional local changes:\n- Installed user-level `academic-thesis-coach` at `C:/Users/Kadal/.agents/skills/academic-thesis-coach/SKILL.md`.\n- Installed project-level `c4-academic-writing` at `.agents/skills/c4-academic-writing/SKILL.md`.\n- Created `00_Control/THESIS_STYLE_PROFILE.md` from two local Indonesian thesis/proposal examples and the official UI template, explicitly labeling the sample as limited and separating genre conventions from personal voice.\n- Personal voice calibration still requires 1–3 pages the user identifies as unassisted writing.\n- Corrected the Newton et al. breakdown to 47 verb lists from 35 sources (31 universities, three textbooks, UK Higher Education Academy).\n- Reviewed two generic humanizer repositories but did not add another package because Indonesian suitability was not established; retain `unslop-academic-writing` for final prose cleanup.\n- Reported skill frontmatter, file presence, and selected package hash checks passed. Automatic skill discovery in a fresh Codex session and executable runtime tests remain unverified.\n\nThese are user-reported local results, not a fresh Windows filesystem verification. The actual style profile content was not copied into GitHub. See `ACADEMIC_WRITING_STACK_STATUS.md`.\n\n## 8. Local ownership and synchronization warning

This documentation update was made through the GitHub repository API on a separate branch. No file in the user's Windows workspace was read, edited, deleted, staged, or committed. No local Git command was run.

The user's worktree may contain newer or uncommitted changes, including modified templates and installed local skills. Do not run `git pull`, merge, reset, clean, or overwrite operations until the local branch/status/diff and backup are reviewed. This branch is a remote documentation checkpoint, not proof that the local workspace is synchronized.
