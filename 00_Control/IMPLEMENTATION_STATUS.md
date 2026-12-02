# Implementation and Research Work Status

**Updated:** 2026-11-26  
**Repository ref:** `architecture/mvp-baseline`  
**PR:** [#1 — Thesis Copilot integrated local MVP (M1–M7)](https://github.com/kadal-stacks/My-Thesis/pull/1)  
**Status rule:** Implementation present, local validation, and academic evidence curation are separate states.

## 1. Executive status

- **M1–M7 implementation:** present on the branch.
- **Local software and corpus validation:** completed by the user on Windows, with the results recorded below.
- **Academic evidence curation:** in progress and intentionally incomplete.
- **Literature matrix and thesis drafting:** not yet populated as substantive research content.
- **DOCX visual/citation-style validation:** still pending.
- **PR #1:** remains draft; do not merge without explicit user approval.

## 2. Implementation and local validation receipt

The following local results were reported by the user after running the workflow on the existing Windows corpus. These are user-machine results, distinct from GitHub Actions CI.

| Check | Reported result | Status |
|---|---|---|
| Runtime | Python 3.13.18; uv 0.13.10; SQLite 3.54.1 | Completed |
| SQLite capability | FTS5 available | Completed |
| Unit tests | 34 passed | Completed |
| M1 extraction audit | 38 documents: 35 pass, 3 review_required, 0 fail | Completed |
| M2 import | 38 source records; 652 pages imported; 3 sources excluded from default page indexing | Completed |
| Bibliographic candidates | 109 candidate rows | Imported; not equivalent to verified metadata |
| Database integrity | `integrity_check = ok`; no foreign-key violations | Completed |
| FTS consistency | 652 FTS rows for 652 imported pages; counts match | Completed |
| Search smoke tests | `humidity`, `anomaly detection`, and `soft sensor` | Completed |
| Page provenance spot checks | Four retrieved source/page excerpts checked against the expected PDF content | Completed |

Search is lexical FTS5 retrieval, not semantic retrieval. The smoke tests do not establish complete recall or ranking quality.

### Source-quality items requiring human disposition

1. **Jiang et al. (2021):** the 14-page full paper is source inventory item #1. Item #16 is a one-page early-access/front-matter notice with the same DOI and is a duplicate/incomplete copy. Preserve both source records; use the full paper for substantive review.
2. **Buck (1981), item #20:** six-page extraction has repeated watermark/download-notice contamination. Inspect the PDF itself before relying on extracted equations or excerpts.
3. **Khalisha thesis, item #35:** 99 pages; the audit flagged one empty physical page (PDF p. 2). This does not imply the entire thesis is unusable.

### Metadata limitations

There are 38 source records: 1 metadata record is verified and 37 remain candidates. Only Nie et al. (2023), item #33, has been verified against a trusted bibliographic source so far.

The first-page inventory exposed metadata extraction problems that need manual confirmation, including:
- item #3: extracted title is a PII value rather than the article title;
- item #9: extracted title resembles a DOI rather than the article title;
- item #12: extracted author is a computer/device label rather than the listed authors;
- item #21: extracted title is a PII value;
- item #22: extracted title is a proof filename;
- item #28: title/author fields are missing from PDF metadata despite bibliographic information being visible in the first-page preview.

Do not promote any candidate metadata to verified without checking the paper or a trusted publisher/bibliographic record.

## 3. Evidence curation status

The database currently contains **three evidence records**, all attached to Nie et al. (2023), item #33:

| Evidence UUID | Evidence type | PDF page | Current state |
|---|---|---:|---|
| `2cc3c4ee-d125-4e85-8582-dddb06082b43` | direct_quote | 2 | source_checked |
| `149f9be2-e43a-4f7d-865d-28332728df60` | methodology | 2 | source_checked |
| `b1174272-ed1e-41c1-a884-700b0bd27310` | direct_quote | 2 | unverified |

The third record still needs its finding and interpretation reviewed and its verification state updated only after checking the excerpt against the original PDF. Its proposed finding/interpretation is documented in the current conversation handoff, not automatically approved as final research evidence.

**Three records from one paper are a pilot, not a completed evidence base.** No broad claim about the AWS research gap should be written from this pilot alone.

Follow [EVIDENCE_CURATION_WORKFLOW.md](EVIDENCE_CURATION_WORKFLOW.md) for the controlled paper-review sequence and evidence criteria.

## 4. Preliminary literature prioritization

The 38-source map is a triage aid, not a final literature review and not a judgment that every P1 paper is directly applicable.

- **Batch I — soft sensors and sensor diagnosis:** Mattera et al. (2018), Darvishi et al. (2023), Jiang et al. (2021), Kadlec et al. (2009), and Nie et al. (2023).
- **Batch II — moisture thermodynamics/psychrometrics:** Koutsoyiannis (2012), Buck (1981), Singh et al. (2002), and Simões-Moreira (1999).
- **Batch III — meteorological temperature reconstruction and constraints:** Zanetta et al. (2023), Peng et al. (2026), Moreno Soto et al. (2024), and Shtiliyanova et al. (2017).
- **Batch IV — physics-informed learning foundations:** Karniadakis et al. (2021), Raissi et al. (2019), Bischof and Kraus (2025), Wang et al. (2020), and Waqas and Kim (2026).
- **Batch V — local AWS prior work:** Khalisha Haura Zahra thesis (2026).

P2/P3 sources remain available as supporting or contrast material where justified. Do not force every source into the core argument.

## 5. Research framing guardrails

The working direction is a meteorology-informed / physics-informed soft sensor to estimate AWS air temperature independently of the temperature channel under test, with residual analysis as a possible sensor-monitoring signal. It remains a working direction, not a finalized title, model, or validated method.

- Independent input availability has not yet been confirmed. Do not assume dew point, radiation, wind, neighboring stations, or NWP data are available.
- A dew point derived from the temperature/RH channel under test is not an independent input; using it would create leakage/circularity.
- RH and pressure alone do not uniquely determine air temperature without additional independent state information and assumptions.
- A large residual is a suspect signal, not proof of sensor fault. Estimator uncertainty, weather extremes, spatial mismatch, and sensor dynamics must be considered.
- Keep estimation, sensor validation, fault detection, isolation, classification, and accommodation as distinct functions.
- Do not commit to PINN, graph models, online learning, a classifier, thresholds, or a specific loss function before the data and physical constraints are inspected.
- No RUL or broad predictive-maintenance claim is in scope.

## 6. Remaining non-evidence validation

M7 implementation tests do not replace visual inspection of an exported DOCX made from the actual UI template. The actual Word/LibreOffice rendering, page layout, and university citation style still require confirmation before academic use.

Generated SQLite, reports, evidence, matrices, drafts, and DOCX outputs remain local and must not be committed to GitHub.


## 7. Current proposal fast-track update — 2026-12-02

This section supersedes earlier evidence-count and immediate-next-action statements where they conflict with the latest user-reported progress. The November 26 software validation results above remain a historical local validation receipt; they were not rerun for this update.

### Literature and extraction
- 20/20 sources passed the user's curation process (13 previous + 7 additional).
- Candidate extraction v1.3: 229 candidates from 20 unique sources; 0 reported processing errors.
- All 229 remain unverified. Curator PASS and source-quality PASS are pipeline statuses, not human verification.
- Candidate category counts: evaluation methodology 63; limitations/uncertainty 60; physics-informed ML 34; numerical results 22; psychrometric/thermodynamic constraints 21; meteorological temperature estimation 14; sensor fault diagnosis 8; soft-sensor architecture 7.
- Batch summary reports staging_only=true, sqlite_modified=false, and pdfs_reextracted=false.
- Visual extraction checkpoint reported by the user: 635 visuals (422 previous + 213 from seven additional sources). Relevance curation remains pending.

### Zotero and Word
- User reports Zotero is integrated with Microsoft Word and 20 journal references have been bibliographed in Word.
- This is a user-reported workstation state, not independently verified by GitHub CI or this documentation update.
- Remaining check: confirm in-text citations are live Zotero fields and bibliography is refreshable through Zotero, not merely static text.

### Research and writing direction
- Proposal revision is now the primary deliverable; full Thesis Copilot roadmap completion is not a prerequisite.
- The user's intended central method emphasis is a **classification model with physics-based rules integrated into the loss function**.
- Exact classes, physical rules, loss formula/weighting, independent inputs, assumptions, and evaluation criteria remain to be checked against the latest proposal and confirmed by the researcher. Do not invent these details or silently substitute a PINN/regression/anomaly-detection framing.
- Apply PROPOSAL_REVISION_GUARDRAILS.md for diction, revised Bloom taxonomy, evidence discipline, and minimal-change editing.

### Citation automation
- Recommended automation: scripts for citation inventory, DOI/metadata reconciliation, citation/reference consistency checks, and QA, while retaining Zotero Word Plugin for live citation-field insertion and bibliography refresh.
- Direct generation of Zotero Word field codes is technically possible but fragile; it must be tested on a copy and is not the default.
- Pandoc/CSL is an alternative for generated documents but may not preserve live Zotero fields or the official UI template.

### Current next steps
1. Confirm Zotero live-field behavior in Word.
2. Reconcile the proposal's in-text citations with the 20 Zotero items.
3. Verify relevant evidence candidates against source PDFs, starting with evidence for the physics-based loss/classification method.
4. Revise the latest proposal incrementally.
5. Curate the 635 visuals and run figure insertion on a copy.
6. Final citation, bibliography, figure, and DOCX QA.
