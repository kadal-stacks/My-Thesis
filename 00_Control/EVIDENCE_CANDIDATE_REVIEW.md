# Evidence Candidate Review

The candidate extractor performs deterministic lexical retrieval. It discovers passages for researcher review; it does not decide whether a passage is valid evidence. Every candidate remains `unverified`.

## Create a balanced review sample

Run from `tools/literature_pipeline` after a full candidate extraction:

```powershell
uv run --no-sync python .\scripts\evidence_candidate_review_sample.py `
    --input "..\..\01_Literature\evidence\candidates\evidence_v11_full_YYYYMMDD_HHMMSS.jsonl" `
    --per-category 5 `
    --seed 20261202
```

The default output is a CSV beside the input, named `<input-stem>_review_sample.csv`. The sample selects the highest-scoring candidate in each category, then adds up to four deterministic random candidates from different source papers. This gives a first-pass sample of up to 40 rows across the eight configured categories. If a category has fewer than five distinct sources, it will contain fewer than five rows rather than over-representing one paper.

The sample is not a statistically powered estimate of corpus-wide precision. It is a practical diagnostic for identifying obvious retrieval problems before tuning the profile.

## Fill in the review columns

Do not edit `source_excerpt`, identifiers, source/page metadata, or matched terms. Fill only:

- `relevance_label`: `relevant`, `partial`, or `irrelevant`.
- `issue_type`: optional short reason such as `wrong_topic`, `generic_mention`, `reference_or_metadata`, `boilerplate`, `no_substantive_claim`, or `duplicate`.
- `reviewer_note`: brief explanation where the label is not self-evident.

Use these definitions:

- **relevant** — the passage substantively matches the assigned evidence category.
- **partial** — the passage is related, but is too vague, incomplete, or ambiguous to support the category confidently.
- **irrelevant** — the match is a lexical coincidence, wrong subject, generic mention, reference/metadata text, or boilerplate.

A candidate labelled relevant is still not source-verified. Inspect the cited PDF page before promoting it into the evidence store. The CSV export prefixes spreadsheet-formula-leading text cells with an apostrophe for safety; the original JSONL retains the unmodified excerpt.

## Report the audit

For an initial per-category precision diagnostic, count `relevant` as relevant, report `partial` separately, and count `irrelevant` as retrieval noise. Do not combine partial and relevant without stating that decision. Keep the seed, sample size, category counts, and reviewed CSV with the audit notes so the review is reproducible.
