# CLI Reference

**Status:** Implemented local CLI baseline; local runtime and corpus validation pending.

Run from the project root or pass --root. From the existing project, the default root resolves to the Skripsi directory because the script lives in tools/literature_pipeline/scripts.

    cd tools/literature_pipeline
    python scripts/thesis_copilot.py --help

Use the existing uv environment when available:

    uv run --no-sync python scripts/thesis_copilot.py --help

## Operational sequence

1. doctor — read-only checks for manifests, paths, Python, SQLite and FTS5.
2. audit-extraction — read-only inspection of existing extraction JSONL and manifests. Writes local JSON/CSV quality reports only.
3. db-init — create the versioned SQLite schema and test FTS5 capability.
4. db-import — normalize legacy records into SQLite and build the lexical index. Requires a completed audit report.
5. db-check — SQLite integrity, foreign-key and table-count checks.
6. search and page — retrieve matching text with source identity and physical page number.
7. metadata-verify and evidence commands — researcher-led verification and curation.
8. matrix and draft commands — literature comparison and evidence-linked draft workflow.
9. docx-export — append a structured draft to a copy of the official DOCX template.

## Commands

| Command | Purpose | Writes |
|---|---|---|
| doctor | Runtime and path diagnostics; does not create the DB | Nothing |
| audit-extraction | Validate JSONL, page coverage, hashes, and content warnings | index/quality/extraction_quality.json and .csv |
| db-init | Create schema and check FTS5 | SQLite database |
| db-import | Normalize and import existing manifests/JSONL; no PDF re-extraction | SQLite database and normalization_report.json |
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

## Important arguments and examples

Read-only audit:

    python scripts/thesis_copilot.py doctor
    python scripts/thesis_copilot.py audit-extraction

Initialize/import only after inspecting the audit report:

    python scripts/thesis_copilot.py db-init
    python scripts/thesis_copilot.py db-import
    python scripts/thesis_copilot.py db-check

Search defaults to sources whose quality status is pass. Review-required sources are excluded unless explicitly requested. Structurally failed sources are never returned by search.

    python scripts/thesis_copilot.py search "soft sensor" --limit 10
    python scripts/thesis_copilot.py search "humidity" --include-review-required

Every result includes source_id, filename, physical PDF page and excerpt. Use the returned source_id to retrieve a full page:

    python scripts/thesis_copilot.py page sha256:<full-digest> 4

Metadata is a candidate until the researcher checks the article or a trusted bibliographic source. Verification requires title, authors, year and a verification source:

    python scripts/thesis_copilot.py metadata-verify sha256:<full-digest> --title "Article title" --authors "Author A; Author B" --year 2024 --verification-source "Publisher article page" --venue "Journal name" --doi "10.xxxx/example"

Evidence excerpts must be found in the extracted page text by default. Use --allow-nonliteral only for a transcription correction checked against the PDF, and supply --locator-note to record what was checked. Evidence starts as unverified. A researcher must explicitly update its status.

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

DOCX export requires a draft and a template path. The generator never overwrites the original template. It appends content to a new template copy and preserves existing package parts; verify the actual rendered output in Word/LibreOffice before academic use.

    python scripts/thesis_copilot.py docx-export <draft-uuid> --output 03_Proposal/drafts/thesis_draft.docx

## Data and safety boundaries

- No source PDF is opened by audit, import, search, evidence, matrix, or draft commands.
- Existing profiling, extraction, and metadata scripts are not re-run.
- Import uses the existing JSONL and manifests. Historical extractor version and extraction timestamp remain unknown.
- By default, only quality-pass page text is indexed for retrieval. Review-required text can be imported explicitly; failed documents remain inventory records but not searchable content.
- The tool makes no LLM/API calls, creates no embeddings, and needs no vector database.
- Local database, evidence, draft, quality and generated DOCX outputs must remain local and ignored by Git.
- Metadata candidate values are not upgraded to verified automatically.
- DOCX citation formatting is deliberately conservative until the university's required citation style and template rendering are confirmed. Section-level evidence links are emitted as visible [CITATION TO FORMAT] or [VERIFY CITATION] placeholders after section text, not as sentence-level citations; researchers must place citations at the correct claim locations.
