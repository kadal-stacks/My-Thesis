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
