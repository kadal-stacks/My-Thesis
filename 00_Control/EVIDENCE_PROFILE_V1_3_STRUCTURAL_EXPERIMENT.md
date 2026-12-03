# Experimental Evidence Profile v1.3 — Structural Filters

## Status

This is an experimental follow-up to v1.2. It adds opt-in passage-level structural filtering. It is not a production profile and has not yet been run against the user's local SQLite corpus. v1.1 remains the baseline; v1.2 remains the lexical-only comparison profile.

## Changes from v1.2

The profile is defined in:

`tools/literature_pipeline/config/evidence_profile_aws_soft_sensor_v1_3_structural_experimental.json`

It enables:

1. **Reference-section filtering.** Standalone headings such as `References`, `Bibliography`, `Literature Cited`, and numbered variants start a reference-section state. The state continues across subsequent PDF pages. A standalone `Appendix`, `Appendices`, or supplementary-material heading can resume extraction when configured.
2. **Metadata-only filtering.** Explicit labels such as `Keywords`, `Index Terms`, `Nomenclature`, `Glossary`, and `Abbreviations` are excluded as non-substantive evidence passages.
3. **Reviewer/editor filtering.** Passages beginning with explicit labels such as `Reviewer 1:`, `Response to Reviewers`, or `Editor Comments` are excluded.
4. **Numerical-result gates.** The `numerical_results` category requires a numeric literal and excludes passages that define or derive a metric (for example, “RMSE is defined as…”).

The passage splitter preserves short structural headings and splits at standalone reference/appendix headings even when the PDF text layer supplies only single line breaks. This behavior is opt-in. Profiles without `structural_filters` retain the previous passage grouping behavior.

## Software validation

GitHub Actions run #108 completed successfully on 2026-12-02:
- 114 unit tests passed;
- CLI entry-point smoke checks passed;
- no local corpus extraction was performed by CI.

This validates the code paths covered by the test suite. It does not validate v1.3 precision/recall on the full AWS literature corpus, and it does not replace page-level review against the original PDFs.

## Important limitations

- The filters are conservative lexical/structural rules, not semantic classification.
- A bibliography heading that is not extracted as a standalone line may still be missed.
- Reviewer comments without an explicit reviewer/editor label may still pass.
- Metadata blocks not introduced by recognized labels may still pass.
- Requiring a numeric literal does not prove that the number is a result; inspect every numerical candidate.
- An appendix after references resumes extraction by design, but its content still requires relevance review.
- A page containing both main text and references is not discarded wholesale. The extractor works at passage/section boundaries; inspect original PDF pages before verification.
- No candidate is automatically marked `source_checked` or `researcher_verified`.

## Local run

From `tools/literature_pipeline`, use a new prefix. Do not reuse the v1.1 or v1.2 output/checkpoint prefix:

```powershell
uv run --no-sync python .\\scripts\\evidence_candidate_extractor.py `
  --curator-report "..\\..\\01_Literature\\index\\journal_curation_report_20261130_030349.xml" `
  --profile .\\config\\evidence_profile_aws_soft_sensor_v1_3_structural_experimental.json `
  --prefix evidence_v13_structural_experimental_20261202 `
  --workers 2
```

Then produce a separate review sample:

```powershell
uv run --no-sync python .\\scripts\\evidence_candidate_review_sample.py `
  --input "..\\..\\01_Literature\\evidence\\candidates\\evidence_v13_structural_experimental_20261202.jsonl" `
  --per-category 5 `
  --seed 20261204
```

The run must remain staging-only, leave SQLite unchanged, avoid PDF re-extraction, and keep every candidate `unverified`. Compare its candidate IDs and categories with v1.2, then inspect a sample against the original PDF pages. The local database is not stored in GitHub; run this on the Windows research machine.
