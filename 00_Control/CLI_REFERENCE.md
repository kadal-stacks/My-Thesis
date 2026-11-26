# CLI Reference

**Status:** M1–M7 local implementation and initial 38-document corpus validation completed. Evidence curation is in progress; DOCX visual validation remains pending.

Run from the project root or pass --root. From the existing project, the default root resolves to the Skripsi directory because the script lives in tools/literature_pipeline/scripts.

    cd tools/literature_pipeline
    python scripts/thesis_copilot.py --help

Use the existing uv environment when available:

    uv run --no-sync python scripts/thesis_copilot.py --help

## Operational sequence

1. `doctor` — read-only runtime/path diagnostics.
2. `audit-extraction` — read-only audit of existing extraction JSONL/manifests. Already completed for the current 38-document corpus.
3. `db-init` and `db-import` — initial setup/import only. Already completed; do not rerun routinely on the populated local database.
4. `db-check` — read-only SQLite integrity and foreign-key checks.
5. `search` and `page` — lexical retrieval with exact source/page provenance.
6. `metadata-verify` and evidence commands — researcher-led metadata verification and evidence curation; this is the current work phase.
7. `matrix` and `draft` commands — use only after evidence has been curated and compared.
8. `docx-export` — append a draft to a fresh copy of the official DOCX template; visual validation is still required.

## Commands

| Command | Purpose | Writes |
|---|---|---|
| doctor | Runtime and path diagnostics; does not create the DB | Nothing |
| audit-extraction | Validate JSONL, page coverage, hashes, and content warnings | index/quality/extraction_quality.json and .csv |
| db-init | Create schema and check FTS5; initial setup only | SQLite database |
| db-import | Normalize/import existing manifests/JSONL; no PDF re-extraction | SQLite database and normalization_report.json |
| db-check | Database integrity and foreign-key checks | Nothing |
| metadata-verify | Store researcher-confirmed title, authors, year and optional venue/DOI with verification source | SQLite database |
| search | FTS5 query with source/page/excerpt provenance | Nothing |
| page | Show one source page | Nothing |
| evidence-add/update/list/delete | Curate evidence and track verification | SQLite database |
| context-pack | Export only selected evidence with provenance and verification status | Evidence Markdown file |
| matrix-add/export | Curate and export source-linked literature matrix | SQLite database / CSV |
| draft-create/add-section/export | Maintain chapter and section drafts linked to evidence | SQLite database / Markdown |
| draft-validate | Check evidence references and verification states | JSON report |
| docx-export | Append draft content to a new copy of the UI template | New DOCX file |

## Search and page provenance

Search defaults to sources whose quality status is pass. Review-required sources are excluded unless explicitly requested. Structurally failed sources are never returned by search.

    python scripts/thesis_copilot.py search "soft sensor" --limit 10
    python scripts/thesis_copilot.py search "humidity" --include-review-required

Every result includes source_id, filename, physical PDF page and excerpt. Use the returned source_id to retrieve a full page:

    python scripts/thesis_copilot.py page sha256:<full-digest> 4

FTS5 is lexical retrieval. Exact-term smoke tests do not establish semantic recall or completeness.

## Metadata verification

Metadata candidates remain candidates until the researcher checks the article or a trusted bibliographic source. Verification requires title, authors, year and a verification source:

    python scripts/thesis_copilot.py metadata-verify sha256:<full-digest> --title "Article title" --authors "Author A; Author B" --year 2024 --verification-source "Publisher article page" --venue "Journal name" --doi "10.xxxx/example"

## Evidence curation

Evidence excerpts must be found in the extracted page text by default. Use `--allow-nonliteral` only for a transcription correction checked against the PDF, and supply `--locator-note` to record what was checked. Evidence starts unverified; source_checked and researcher_verified require human action.

Use the `evidence-add`, `evidence-update`, and `evidence-list` command help for the exact arguments supported by the installed CLI. Do not infer arguments from an old example or change verification state without checking the source.

The current paper-review sequence and evidence standards are documented in `00_Control/EVIDENCE_CURATION_WORKFLOW.md`.

## Context packs, matrix, and drafts

Context packs accept comma-separated evidence UUIDs and have a default 24,000-character cap:

    python scripts/thesis_copilot.py context-pack --evidence-ids <uuid1>,<uuid2> --output 01_Literature/evidence/context_pack.md

The literature matrix supports one curated row per source. Fields not reported by the paper should remain blank; do not infer them.

    python scripts/thesis_copilot.py matrix-add sha256:<full-digest> --methodology "..." --main-findings "..." --evidence-ids <uuid>
    python scripts/thesis_copilot.py matrix-export

Draft workflow:

    python scripts/thesis_copilot.py draft-create --title "Bab II — Tinjauan Pustaka" --chapter "Bab II"
    python scripts/thesis_copilot.py draft-add-section <draft-uuid> --heading "Soft Sensor" --body-file section.md --evidence-ids <uuid1>,<uuid2>
    python scripts/thesis_copilot.py draft-validate <draft-uuid>
    python scripts/thesis_copilot.py draft-export <draft-uuid>

DOCX export requires a draft and a template path. The generator never overwrites the original template:

    python scripts/thesis_copilot.py docx-export <draft-uuid> --output 03_Proposal/drafts/thesis_draft.docx

## Data and safety boundaries

- No source PDF is opened by audit, import, search, evidence, matrix, or draft commands; original-PDF inspection is a separate human review step.
- Existing profiling, extraction, and metadata scripts are not re-run during routine evidence curation.
- Import uses existing JSONL/manifests. Historical extractor version and extraction timestamp remain unknown.
- By default, only quality-pass page text is indexed. Review-required text can be imported explicitly; failed documents remain inventory records but not searchable content.
- The tool makes no LLM/API calls, creates no embeddings, and needs no vector database.
- Local database, evidence, draft, quality and generated DOCX outputs must remain local and ignored by Git.
- Metadata candidates are not upgraded to verified automatically.
- DOCX citation formatting is deliberately conservative. Section-level evidence links are placeholders, not sentence-level citations; researchers must place citations at the correct claim locations and confirm UI citation style.
