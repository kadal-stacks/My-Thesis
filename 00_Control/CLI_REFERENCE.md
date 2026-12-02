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

## Experimental AWS evidence profiles

The AWS evidence-candidate extractor has three tracked profiles:
- `evidence_profile_aws_soft_sensor_v1.json`: v1.1 lexical baseline.
- `evidence_profile_aws_soft_sensor_v1_2_experimental.json`: stricter lexical experiment.
- `evidence_profile_aws_soft_sensor_v1_3_structural_experimental.json`: v1.2 plus opt-in reference-section, metadata-only, reviewer-comment, and numerical-result filters.

Run v1.3 with a fresh prefix and inspect its separate review sample. Do not reuse v1.1/v1.2 checkpoints or treat candidate counts as a quality metric. See `EVIDENCE_PROFILE_V1_3_STRUCTURAL_EXPERIMENT.md` for exact commands, behavior, tests and limitations.

## Data and safety boundaries

- No source PDF is opened by audit, import, search, evidence, matrix, or draft commands; original-PDF inspection is a separate human review step.
- Existing profiling, extraction, and metadata scripts are not re-run during routine evidence curation.
- Import uses existing JSONL/manifests. Historical extractor version and extraction timestamp remain unknown.
- By default, only quality-pass page text is indexed. Review-required text can be imported explicitly; failed documents remain inventory records but not searchable content.
- The tool makes no LLM/API calls, creates no embeddings, and needs no vector database.
- Local database, evidence, draft, quality and generated DOCX outputs must remain local and ignored by Git.
- Metadata candidates are not upgraded to verified automatically.
- DOCX citation formatting is deliberately conservative. Section-level evidence links are placeholders, not sentence-level citations; researchers must place citations at the correct claim locations and confirm UI citation style.

## Curator Scopus diagnostics and report-only resolver

The updated Curator keeps CiteScore and Scimago/SJR as separate metrics. Scopus Serial Title API results are supplemental metadata; a CiteScore-derived quartile never populates `ScimagoQuartile` or satisfies the Scimago screening gate. Diagnostics are exported to the XML and Excel reports. The optional institution token is read from `SCOPUS_INST_TOKEN`; do not put API credentials directly into source files.

For the existing report, resolve only year-eligible journal rows still marked `UNRANKED`:

```powershell
$env:SCOPUS_API_KEY = "..."
# Set this only when Elsevier issued an institution token for the associated API key:
$env:SCOPUS_INST_TOKEN = "..."
python "..\..\02_Code\Journal Curator\resolve_unranked.py" --report "..\..\01_Literature\index\journal_curation_report_YYYYMMDD_HHMMSS.xml" --max-items 2
```

The resolver uses the report's title, publisher and ISSNs; it does not re-run Crossref/OpenAlex/Semantic Scholar or open PDFs. It writes a JSON/CSV diagnostic report and a separate manual-review suggestion CSV. A candidate found on Scimago is marked `candidate_found_review_required`; it is not automatically accepted and no manual override is applied. Inspect the journal profile before copying a quartile into the manual override sheet.

API status values distinguish missing credentials, invalid credentials, missing entitlement, throttling, quota exhaustion, malformed response, no matching serial, and successful match. Elsevier documents the Serial Title API's default throttle as 6 requests/second and its default weekly quota as 20,000 requests; actual access depends on the key's entitlement. See `02_Code/Journal Curator/README.md`.

## Threaded evidence candidate discovery

Run the evidence-candidate extractor only after the new Curator report and local SQLite database correspond to the same PDF corpus:

```powershell
uv run --no-sync python scripts/evidence_candidate_extractor.py --curator-report "..\..\01_Literature\index\journal_curation_report_YYYYMMDD_HHMMSS.xml" --workers 2 --max-sources 2
```

The default profile is `config/evidence_profile_aws_soft_sensor_v1.json`. It reads page text from SQLite using one read-only connection per worker and uses a `ThreadPoolExecutor`. A single main-thread writer creates candidate JSONL/CSV/checkpoint files. It does not insert rows into SQLite.

Resume with `--resume-from-checkpoint <checkpoint.jsonl>` only when the database snapshot, Curator source set, profile, and extraction parameters are unchanged. Checkpoints created before the fingerprinted format are rejected for resume; start a fresh run rather than mixing candidates from different retrieval profiles. Candidates are ranked by lexical phrase matches, not by a language model. Their excerpts, page numbers, source IDs, matching terms, and candidate categories are retained. Findings and researcher interpretations remain empty, and every status remains `unverified`. The original PDF still has to be inspected before calling a passage source-checked.

## Human review sample for evidence candidates

Create a balanced, reproducible review CSV from a full candidate JSONL before changing retrieval rules:

```powershell
uv run --no-sync python .\scripts\evidence_candidate_review_sample.py `
    --input "..\..\01_Literature\evidence\candidates\evidence_v11_full_YYYYMMDD_HHMMSS.jsonl" `
    --per-category 5 `
    --seed 20261202
```

This selects the highest-scoring candidate per category plus up to four deterministic samples from different source papers. Fill only the human-review columns in the CSV. See `00_Control/EVIDENCE_CANDIDATE_REVIEW.md` for label definitions and interpretation limits. The sample remains a diagnostic, not a statistical estimate of corpus-wide precision.

