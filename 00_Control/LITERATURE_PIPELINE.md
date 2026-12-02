# Literature Pipeline

**Status:** Existing scripts documented; quality and retrieval stages pending  
**Updated:** 2026-11-26

## 1. Current Operational Entry Points

Run from tools/literature_pipeline/ in PowerShell:

    uv run python scripts/profile_pdfs.py
    uv run python scripts/extract_text.py
    uv run python scripts/enrich_metadata.py

Default input is 01_Literature/source_PDFs. Do not run these commands merely to inspect the current corpus: outputs already exist. Re-run only when source hashes change, required output is missing, or deliberate versioned reprocessing is approved.

## 2. Current Outputs

- Profiling: 01_Literature/index/profiling/manifest.csv and manifest.json.
- Extraction: 01_Literature/extracted/text/*.jsonl, one record per physical PDF page.
- Extraction manifest: 01_Literature/index/extraction/extraction_manifest.csv and .json.
- Metadata candidates: 01_Literature/index/metadata/metadata_candidates.csv and .json.
- Manual metadata overrides: metadata_overrides_template.csv.

Existing page JSONL fields: source_file, source_relative_path, sha256, page_number, text.

Legacy manifests include machine-specific absolute paths. Future canonical outputs must use portable project-relative paths.

## 3. Safe Processing Rules

- Source PDFs are read-only.
- Extraction skips an existing output by default when the destination derived from the source hash exists.
- --overwrite replaces an existing derived output and must not be used without explicit approval and backup.
- A changed source hash should create a new derived output identity; stale outputs must be reported, not silently deleted.
- One document failure must not stop unrelated documents.
- Candidate metadata must never be presented as verified metadata.
- Profiling classification such as text_based is a heuristic, not proof of useful article extraction.

## 4. Required Next Stage: Read-Only Quality Audit

The first Codex task is a report-only auditor. It consumes existing profiling/extraction manifests and JSONL files without rerunning extraction or changing existing artifacts.

Minimum checks:
1. Manifest consistency and duplicate source identity.
2. Expected versus observed page count.
3. Missing, duplicate, out-of-range, or malformed page records.
4. Empty or suspiciously short page text.
5. Repeated boilerplate or watermark-dominated pages.
6. Documents with very little substantive text despite successful extraction.
7. Output existence, JSONL parseability, and source hash consistency.
8. Portable path resolution from configured project root and extraction directory, not stale absolute paths.

Severity:
- pass: no anomaly detected by configured deterministic checks.
- review_required: heuristic/content anomaly requires human inspection.
- fail: structural issue such as missing output, malformed JSONL, source hash mismatch, or page coverage mismatch.

A heuristic flag is not proof that a PDF is defective. Report the reason and evidence for each flag.

Reports should be written only under 01_Literature/index/quality/ (local generated data). Do not commit corpus-derived QA reports unless explicitly requested.

## 5. Target Pipeline

Source PDFs -> inventory and SHA-256 -> profile -> extract page text -> extraction quality audit -> metadata verification/manual review -> normalize into SQLite -> FTS5 indexing -> page-addressable retrieval -> evidence curation -> bounded research context pack.

The audit precedes import/indexing. Failed or review-required sources remain visible in inventory; do not silently drop them.

## 6. Resume and Reprocessing

Record source SHA-256, operation name, pipeline/tool version, timestamps, status, concise error details, and output identity/schema version where available.

A changed source hash invalidates only derived outputs tied to the old source version. It must not delete or overwrite those outputs automatically.

## 7. OCR Policy

OCR is selective and deferred. Candidate pages are identified from text availability and audit evidence, then inspected before OCR. OCR output must carry extraction_method=ocr and remain distinguishable from native PDF text. Low text alone is not sufficient reason for OCR: figures, equations, references, title pages, or notices may legitimately have little extractable text.

## 8. Resource Policy

- Default to one PDF at a time.
- Stream records rather than loading a full corpus into memory.
- Do not render every page to images during normal extraction.
- Do not perform OCR unless explicitly selected.
- Emit concise progress and structured reports.
