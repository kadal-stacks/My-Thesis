# Evidence Curation Workflow

**Project:** Thesis Copilot — AWS air-temperature soft-sensor research  
**Current phase:** M5 evidence curation, after local M1–M7 validation  
**Authoritative progress receipt:** `IMPLEMENTATION_STATUS.md`

## 1. Purpose

Build a traceable, source-grounded evidence base before writing the literature review, fixing the model architecture, or claiming a research gap. The purpose is not to fill the database with many records. It is to curate enough reliable evidence to explain what prior work actually did, what it found, where it is limited, and how directly it applies to AWS air-temperature estimation and sensor monitoring.

The 38-source relevance map is a prioritization aid. Its P1/P2/P3 labels and A/B/C/D/E groupings are preliminary analyst assessments, not facts stated by the papers. Relevance must be revisited after full-paper review.

## 2. Non-negotiable evidence rules

1. **Source finding and analyst interpretation are different things.**
   - Finding: what the paper explicitly defines, measures, proposes, derives, or reports.
   - Interpretation: why that content may matter to this AWS study, including transferability and caveats.
2. Every evidence item must retain exact source identity and physical PDF page.
3. Check quoted or transcribed text against the original PDF page. Extracted text is a retrieval aid, not final proof.
4. Keep equations, symbols, units, assumptions, validity range, and variable definitions intact. Do not rewrite an equation from memory.
5. Never invent sample sizes, performance numbers, dataset characteristics, model details, or limitations that are not reported.
6. If a paper does not report a field, leave it unknown/blank. Do not fill gaps with assumptions.
7. Relevance to AWS can be provisional or analogical. A building/HVAC/industrial paper may inform soft-sensor or SFDIA concepts without directly validating an AWS method.
8. Preserve contradictory findings and limitations across papers. Do not cherry-pick only supporting claims.
9. Verification states are human-controlled. Do not automatically promote evidence to source_checked or researcher_verified.
10. Keep the SQLite DB, extracted page text, evidence exports, matrix, drafts, and generated documents local; never commit them to Git.

## 3. Per-paper review protocol

For each paper, proceed in this order:

### A. Identify and qualify the source
- Confirm the correct full paper, version, title, authors, year, venue, and DOI from the paper or a trusted publisher/bibliographic record.
- Record whether metadata is verified or still a candidate.
- Inspect the extraction-quality state and known page anomalies.
- Note whether the article is peer reviewed, a preprint, thesis, early-access notice, or another document type when the source establishes this.

### B. Read for substance
- State the research problem and application domain.
- Identify target/output, physical sensors and input variables, sampling/time context, and data source where reported.
- Record the model family and method, including physical equations/constraints only when explicitly described.
- Capture evaluation setup, baselines, metrics, and quantitative results exactly as reported.
- Capture assumptions, limitations, and failure cases.
- Do not infer real-time deployment, generalization, or fault-diagnosis capability from a prediction result alone.

### C. Curate atomic evidence
Create evidence around one defensible claim at a time. For each item:
- use the exact source ID and physical PDF page;
- preserve an excerpt that can be located in the page text;
- select an evidence type supported by the CLI;
- write a concise source-derived finding;
- write a separate interpretation for the current study;
- state the transferability/limitation explicitly where relevant;
- leave the record unverified until the human check has occurred.

Prefer several atomic evidence records over one large paragraph that mixes definitions, methods, results, and conclusions.

### D. Update the literature matrix only after review
A matrix row should summarize the paper, not replace its evidence records. Populate only what the paper reports: problem, domain, target, inputs, method, physical basis, dataset, validation, findings, limitations, and relevance. Link substantive fields to evidence UUIDs. Leave unknown cells blank.

### E. Cross-paper synthesis
After multiple papers in a batch have been reviewed, compare:
- common definitions and modeling approaches;
- differences in target variables and input independence;
- where physical equations are used as model inputs, constraints, baselines, or post-processing;
- whether the task is missing-data reconstruction, virtual sensing, sensor validation, fault detection, isolation, or accommodation;
- differences in datasets, sensor types, timescales, climate/domain, and validation;
- unresolved limitations and unsupported assumptions.

Only then propose a literature gap. A gap is not established merely because no paper in the current folder has an exact matching title.

## 4. AWS research-specific guardrails

The working question is whether independently available meteorological measurements can estimate AWS air temperature without using the temperature channel currently under test. The available channels, sites, period, sensor specifications, calibration records, and fault ground truth remain unconfirmed.

- Do not assume dew point is independent. If it was calculated from the same air-temperature and RH readings being tested, it creates circularity/leakage.
- RH and pressure alone do not uniquely identify air temperature without additional independent state information and assumptions.
- Distinguish ambient air temperature from land-surface temperature, soil temperature, component temperature, and building-zone temperature.
- Distinguish reconstruction of missing temperature data from detection of a physically faulty sensor.
- A residual (r_t = T_{sensor,t} - \hat T_t) is a possible suspect indicator, not proof of fault. Account for estimator uncertainty, weather extremes, spatial mismatch, sensor response time, and local microclimate.
- Keep soft sensing, sensor validation, fault detection, fault classification, isolation, and accommodation as separate functions.
- Do not decide on a PINN, graph model, autoencoder, online update, classifier, threshold, or loss formula until the dataset and physical constraints have been reviewed.
- Do not claim RUL prediction or broad predictive maintenance.

## 5. Current evidence inventory

Only Nie et al. (2023), source item #33, has been used for the pilot. Three records exist; two are source_checked and one is unverified. The metadata for this paper is verified. See `IMPLEMENTATION_STATUS.md` for IDs and exact states.

The third evidence item is a classification of soft-sensor model families (mechanism-based, knowledge-based, and data-driven). Its current record must be checked against PDF p. 2, completed with a finding and a separate interpretation, then updated via the local CLI only after review.

## 6. Review order

### First: close the pilot record
Complete the unverified third evidence item in Nie et al. (2023). Do not create more records from that paper until this record is resolved.

### Batch I — soft sensors and sensor diagnosis
1. **Mattera et al. (2018)** — virtual sensors for ventilation units. Review the physical/virtual quantities, available inputs, and validation design. Treat HVAC transfer to AWS as analogical unless the paper establishes otherwise.
2. **Darvishi et al. (2023)** — sensor fault detection, isolation, and accommodation in digital twins. Separate the framework's stated SFDIA functions and inputs from claims that could transfer to a meteorological station.
3. **Jiang et al. (2021)** — use the full 14-page paper (source item #1), not the one-page early-access duplicate (item #16). Extract taxonomy, soft-sensor workflow, and stated limitations.
4. **Kadlec et al. (2009)** — data-driven soft sensors in process industry. Focus on model development, input selection, validation, and industrial-domain limitations.
5. **Nie et al. (2023)** — revisit the HVAC SFDIA paper after the other four to compare terminology and conceptual overlaps. Do not treat HVAC results as direct AWS validation.

### Batch II — moisture thermodynamics and psychrometrics
Koutsoyiannis (2012), Buck (1981), Singh et al. (2002), and Simões-Moreira (1999). Inspect original equations and conditions; Buck (1981) has a known extraction contamination issue. Only retain wet-bulb/psychrometer details if corresponding independent measurements are available or relevant to the design.

### Batch III — meteorological temperature reconstruction and constraints
Zanetta et al. (2023), Peng et al. (2026), Moreno Soto et al. (2024), and Shtiliyanova et al. (2017). Distinguish air-temperature reconstruction from other temperature targets, sparse-station weather reconstruction, and missing-data interpolation. Check publication/review status where relevant.

### Batch IV — physics-informed learning foundations
Karniadakis et al. (2021), Raissi et al. (2019), Bischof and Kraus (2025), Wang et al. (2020), and Waqas and Kim (2026). Use these to understand PINN formulation, loss balancing, and optimization pathologies, not as proof that a PINN is required for this problem.

### Batch V — local AWS prior work
Khalisha Haura Zahra thesis (2026). Inspect the original thesis carefully, especially the flagged empty page. Compare its data, sensors, rules, labels, and evaluation with the actual proposed study; do not assume the same dataset or methodology.

P2/P3 papers can be revisited when a specific synthesis question requires them. Do not deep-review all 38 equally.

## 7. Definition of done for a paper

A paper is ready to enter cross-paper synthesis when:
- bibliographic identity and document type are confirmed or the uncertainty is explicitly recorded;
- relevant pages have been inspected in the original PDF;
- its objective, target, inputs, methods, validation, main findings, and limitations are summarized without invented details;
- atomic evidence records link to exact physical PDF pages;
- source-derived findings are separated from analyst interpretations;
- verification states accurately reflect the human check;
- the literature matrix row is complete only to the extent that the paper reports information.

A paper is not “done” merely because it has search hits, a first-page preview, or one quote in the database.

## 8. Automated candidate discovery is a retrieval stage, not curation

The threaded `evidence_candidate_extractor.py` can pre-select candidate passages from the existing SQLite page text after the matching Journal Curator report is ready. It uses the AWS soft-sensor evidence profile to find potentially relevant passages across the current themes: soft-sensor architecture, sensor fault diagnosis, meteorological temperature estimation, psychrometrics, physics-informed ML, evaluation methodology, numerical findings, and limitations/uncertainty.

The tool's boundaries are deliberate:

- Input eligibility is based on Curator `PASS` and `YearPass=true`; journal sources are included by default. Non-journal sources require an explicit option.
- The XML report's full source SHA-256 is used to resolve the corresponding SQLite source. Legacy reports without a hash may use a unique filename/path match; ambiguous matches are rejected.
- Source quality `pass` is required by default. `review_required` sources require explicit opt-in, and failed sources remain excluded.
- Each worker uses its own read-only SQLite connection. SQLite writes are not performed by worker threads; the main thread writes staging files and checkpoints.
- The default worker count is two. Increase it only after measuring runtime and memory on the target laptop.
- The output is candidate JSONL/CSV only. It does not write to the evidence table, generate a finding or interpretation, or alter verification status.
- Every candidate stays `unverified`. Lexical matches are retrieval hints and can include false positives or miss relevant paraphrases.

Review candidates against the original PDF before using `evidence-add`. The exact excerpt must remain linked to source ID and physical page. Automated candidate volume is not a measure of evidence quality.

The resolver and extractor must use the same Curator XML run and SQLite corpus snapshot. Do not mix a report generated from changed PDFs with a database imported from a previous source hash.

