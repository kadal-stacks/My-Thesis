# Experimental Evidence Profile v1.2

## Status

This is an **experimental retrieval profile**, not a replacement for v1.1. The v1.1 profile remains the baseline. The v1.2 profile was prepared from a first-pass review of 30 excerpt samples; those labels were model-assisted screening, not independent human ground truth or PDF-page verification.

## Changes

- **Soft-sensor architecture:** removes broad proxies such as generic `sensor fusion`, `latent variable model`, and `input variable selection`. Requires a direct soft-sensor, virtual-sensor, or inferential-sensor anchor.
- **Limitations and uncertainty:** removes broad single-word triggers such as `uncertainty`, `outlier`, and `sensor failure`. Requires a more specific limitation, uncertainty, data-quality, generalization, or distribution-shift phrase.
- **Physics-informed ML:** removes standalone `PINN` as a trigger and requires a more explicit physics-informed / physics-constrained / governing-equation anchor.
- **Numerical results:** retains result-oriented language and makes result-specific wording an explicit anchor. Metric definitions alone should not qualify.

## Important limitation

The extractor currently searches lexical phrases inside page passages. This profile does **not** implement reliable reference-section detection, reviewer-comment detection, or semantic classification. A phrase inside a bibliography can still match if it contains an anchored phrase. Those need a separate page/section-aware stage and tests before claiming they are solved.

## Recorded local experiment (2026-12-02)

The user ran the isolated v1.2 extraction against the same 13 eligible sources and existing SQLite page-text corpus used for v1.1.

| Measure | v1.1 baseline | v1.2 experimental |
|---|---:|---:|
| Eligible sources processed | 13 | 13 |
| Candidate passages | 166 | 155 |
| Extraction errors | 0 | 0 |
| Output | staging-only | staging-only |
| SQLite modified | No | No |
| PDF re-extraction | No | No |
| Verification status | unverified | unverified |

The v1.2 candidate count is 11 lower (6.6%). This is a retrieval-volume change, not evidence of improved precision.

A deterministic v1.2 review sample contained 29 records (the total is below 40 because some categories are sparse and the sampler enforces source diversity). An assistant first-pass screen labelled 18 relevant, 4 partial, and 7 irrelevant:
- strict precision: 18/29 = 62.1%;
- usable precision (relevant + partial): 22/29 = 75.9%.

These are **model-assisted diagnostic labels**, not human ground truth. The sample was not checked systematically against the original PDF pages. The v1.1 sample had a different seed and composition, so this is not a controlled A/B comparison. No candidates have been promoted into the evidence table.

### Failure pattern and next retrieval stage

The remaining false positives are predominantly structural:
1. relevant phrases matched inside reference/bibliography sections;
2. nomenclature, glossary, and keyword-only passages;
3. reviewer comments/editorial feedback;
4. metric definitions matched as numerical results.

The next profile iteration should add passage-level structure filters and regression tests for these cases. Do not remove whole pages solely because references appear on the page: body text and references may coexist. Do not use page position alone to remove conclusions or limitations near the end of a paper.

## Run an isolated comparison

From `tools/literature_pipeline`, use a fresh prefix and the same curator report/database/parameters used for v1.1:

```powershell
uv run --no-sync python .\scripts\evidence_candidate_extractor.py `
  --curator-report "..\..\01_Literature\index\journal_curation_report_20261130_030349.xml" `
  --profile .\config\evidence_profile_aws_soft_sensor_v1_2_experimental.json `
  --prefix evidence_v12_experimental_20261202 `
  --workers 2
```

Then generate a separate review sample from the v1.2 JSONL using a **different seed** and compare:
- total candidates and candidates per category;
- overlap and removed/new candidate IDs against v1.1;
- false positives and missed relevant passages after PDF-page verification.

Do not compare raw candidate counts as a quality metric. Do not promote candidates into the evidence store while `verification_status=unverified`.
