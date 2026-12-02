# Deployment Skill and Tool Receipt — Proposal v0.2

**Objective:** Produce a first, evidence-grounded Indonesian draft of Bab I–III and its review artifacts without changing the existing database, source PDFs, project code, user-edited template, or Git history.

## Skills

The following requested skill instructions were read and applied: `codex-token-discipline`, `codex-token-report`, `codex-research`, `citation-verification`, `unslop-academic-writing`, `experimental-design`, and `statistical-analysis`. `unslop-academic-writing` was available as a local skill file but was not listed in the native skill catalog. The token-report instructions were reviewed, but no model-token meter was exposed.

## Project tooling inspected and used

- `tools/literature_pipeline/scripts/thesis_copilot.py` and the CLI reference were inspected. Existing `doctor`, `db-check`, `evidence-list`, lexical `search`, and `context-pack` commands were reused; `page` was inspected as an available retrieval command but was not needed for this selected-record export. Read-only checks passed in the earlier execution: `doctor` and `db-check`. Searches used `soft sensor`, `virtual sensor`, `air temperature AWS`, and `residual anomaly`. Seventeen existing evidence IDs were selected programmatically and exported to `00_Control/.codex_deployment_qa_20261127/context_pack_selected_17.md`; the temporary pack was removed after its selected evidence was carried into the evidence map.
- `profile_pdfs.py`, `extract_text.py`, the literature-pipeline tests, project configuration, database schema, and relevant governance/CLI documentation were inspected. Profiling, extraction, and the literature pipeline tests were not run. No source PDF was opened.
- The database was queried in SQLite read-only mode for counts and status distributions. The final query returned 39 sources, 660 pages, 137 metadata rows, 43 evidence rows (21 `researcher_verified`; 22 `source_checked`), and source quality 36 `pass` / 3 `review_required`.
- Existing `docx-export` was inspected but not used: it exports a draft already stored in the database into the default UI template and emits citation placeholders. Creating that draft would write to the database, which this task prohibited. The edited source DOCX was used as the style base for the new, versioned output.
- No document-rendering utility was available. LibreOffice/soffice was absent; the earlier Word COM render attempt failed with `0x80070005`. A standard-library ZIP/XML check verified document structure and corrected text, but did not verify page appearance. A one-off standard-library script updated text in the task-created DOCX; no project code was added. The global Python environment did not contain `python-docx`. A project `rtk uv run` probe did not return a usable result, so no DOCX package was used or intentionally installed.

## Connectors and token reporting

- SciSpace and the web search service were available; SciSpace and publisher/official pages were used for bibliographic and abstract-level checks. No source PDF was opened through these tools.
- No ChatGPT Token Counter connector was exposed in this Codex session.
- RTK was available and used for bounded terminal output. `rtk gain --project --text` returned `No tracking data yet.` RTK savings concern command-output compression and cannot be reported as model-token usage. No numerical model-token total is available.

## Validation performed

- Existing CLI `doctor` and `db-check`: passed in the earlier execution.
- Database read-only count/status query: passed; returned the counts and status distribution above.
- Context pack: 17 existing records; 9 `researcher_verified` and 8 `source_checked`; no statuses changed.
- Bibliography and in-text citation reconciliation: 10 references checked; unresolved abstract-only and WMO status limits are documented in the evidence map and validation report.
- DOCX ZIP integrity and XML parsing: passed. Structure check: 203 paragraphs, no tables, 2 section properties; Bab I–III and corrected loss equations present; specified placeholders and Bab IV–V content absent.
- Visual rendering: not completed. Unit tests: not run because no project code changed.

## Files and state

New deliverables:

- `03_Proposal/Draft_Proposal_Bab_1-3_v0.2.md`
- `03_Proposal/Draft_Proposal_Bab_1-3_v0.2.docx`
- `00_Control/DRAFT_EVIDENCE_MAP.md`
- `00_Control/OPEN_RESEARCH_DECISIONS.md`
- `00_Control/DRAFT_VALIDATION_REPORT.md`
- `00_Control/DEPLOYMENT_SKILL_TOOL_RECEIPT.md`

No pre-existing project file was modified or deleted. No database row, source PDF, extraction output, official template, or Git state was changed. The temporary QA directory created for this task was inspected and removed. Pre-existing user changes remain in the working tree.

**Recommended next step:** confirm dataset access, channel lineage, and independent sensor-condition labels with the supervisor before selecting a model or freezing the proposal method.
