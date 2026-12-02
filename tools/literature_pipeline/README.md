# Literature Pipeline Starter

This bundle is designed for the existing Windows project layout:

```text
Skripsi/
├── 01_Literature/
│   ├── evidence/
│   ├── extracted/
│   ├── figures/
│   ├── index/
│   └── source_PDFs/
└── tools/
    └── literature_pipeline/
        ├── .venv/
        ├── pyproject.toml
        └── scripts/
```

## Install location

Copy the three Python files from `scripts/` into:

`Skripsi/tools/literature_pipeline/scripts/`

No additional Python package is required beyond `pymupdf` already added to the project environment.

## Run from `tools/literature_pipeline`

```powershell
uv run python scripts/profile_pdfs.py
uv run python scripts/extract_text.py
uv run python scripts/enrich_metadata.py
```

Default input is `Skripsi/01_Literature/source_PDFs`.

Outputs:

- `01_Literature/index/profiling/manifest.csv`
- `01_Literature/index/profiling/manifest.json`
- `01_Literature/extracted/text/*.jsonl` (one JSON object per page, with the original PDF filename and 1-based page number)
- `01_Literature/index/extraction/extraction_manifest.csv`
- `01_Literature/index/extraction/extraction_manifest.json`
- `01_Literature/index/metadata/metadata_candidates.csv`
- `01_Literature/index/metadata/metadata_candidates.json`
- `01_Literature/index/metadata/metadata_overrides_template.csv`

## Safety and evidence rules

- Source PDFs are opened read-only and are never modified.
- Existing JSONL text output is skipped by default. Use `--overwrite` only when you intentionally want to regenerate it.
- DOI and year values are candidates, not confirmed bibliographic facts.
- PDF creation dates are not treated as publication years.
- Empty PDF metadata is not silently filled with guesses. Use the manual override sheet after checking the article or a trusted bibliographic record.
- OCR is not included. Scanned or image-only PDFs are flagged for a later selective OCR stage.

## Optional arguments

```powershell
uv run python scripts/profile_pdfs.py --sample-pages 8
uv run python scripts/extract_text.py --overwrite
uv run python scripts/enrich_metadata.py --preview-pages 5
```


## Thesis Copilot local workflow

The integrated local CLI is implemented in scripts/thesis_copilot.py. It uses Python standard library modules and does not require an LLM, external API, embeddings or vector database.

Run from this directory:

    python scripts/thesis_copilot.py --help
    python scripts/thesis_copilot.py doctor
    python scripts/thesis_copilot.py audit-extraction
    python scripts/thesis_copilot.py db-init
    python scripts/thesis_copilot.py db-import
    python scripts/thesis_copilot.py db-check
    python scripts/thesis_copilot.py search "soft sensor"

Prefer the existing uv environment without syncing packages:

    uv run --no-sync python -m unittest discover -s tests -p "test_*.py" -v
    uv run --no-sync python scripts/thesis_copilot.py doctor

Read 00_Control/CLI_REFERENCE.md and 00_Control/LOCAL_VALIDATION_RUNBOOK.md before importing the real corpus. The audit is read-only and must run before DB import. DB import indexes quality-pass pages by default and skips review-required content. Do not rerun extraction.

Source PDFs, extracted JSONL, SQLite, reports, evidence, drafts and generated DOCX files are local working data. Do not commit them.
