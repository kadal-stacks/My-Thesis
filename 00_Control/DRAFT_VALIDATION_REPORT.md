# Draft Validation Report — Proposal v0.2

**Date:** 27 November 2026  
**State:** Complete first draft for review; not an approved research protocol.

## Inputs and instruction handling

The expected folder `00_Control/Deployment_Input_2026-11-27/` was absent. The three named input documents were located in the user-provided deployment ZIP and read: the Naila thesis, the AWS soft-sensor research handoff, and Farhan's edited proposal/template. The deployment prompt was treated as the task specification; the ZIP documents were treated according to their stated roles. Naila's thesis was used only for structure and presentation. The handoff supplied research decisions and uncertainty labels. Farhan's document supplied the working title, cover, and style base. No source PDF was opened and no extraction was run.

## Database and evidence

The current SQLite database was queried read-only. It contains **39 sources, 660 page records, 137 bibliographic-metadata rows, and 43 evidence records**. Evidence status is **21 `researcher_verified` and 22 `source_checked`**. Source quality is **36 `pass` and 3 `review_required`**. The selected evidence pack contains **17 existing records: 9 `researcher_verified` and 8 `source_checked`**; none was promoted, edited, or rejected.

The selected records are mapped in [DRAFT_EVIDENCE_MAP.md](DRAFT_EVIDENCE_MAP.md), with IDs, source IDs, page numbers, excerpts, findings, interpretations, and status retained. Selection by source was Wicaksana et al. (2022), 3 records; Nie et al. (2023), 6; Mattera et al. (2018), 4; and Zanetta et al. (2023), 4. The Wicaksana evidence is direct AWS temperature-estimation evidence, but the described estimators use target-temperature history and therefore do not establish independent target-channel estimation. Nie and Mattera are HVAC/ventilation analogies; Zanetta is meteorological forecast postprocessing. Those sources support design concepts and limitations, not AWS fault-detection performance.

The evidence supports the research motivation and methodological safeguards. It does **not** establish that the proposed estimator will be accurate, that meteorological inputs available to Farhan are sufficient, or that a residual identifies a faulty physical sensor. A residual is treated as a discrepancy signal. Fault-detection claims remain conditional on independent status labels or verification.

## Citations and research positioning

The draft contains 10 bibliography entries. In-text citations and bibliography entries were cross-checked, and metadata was checked against the current verified database records and authoritative publisher or official pages where applicable. External AWS studies by Firdaus et al. (2026), Llugsi et al. (2022), and Santoso et al. (2023) are included as direct prior research, with claims limited to publisher metadata/abstracts. Their input independence and label provenance remain unresolved without full-text comparison. No external source PDF was opened.

The draft explicitly avoids an absolute novelty claim. Firdaus et al. (2026) already report AWS soft-sensor residual monitoring, so the proposed contribution must be distinguished by target-channel independence, data provenance, and evaluation design if the available dataset supports those elements. A 2025 AWS paper lead reported as Lukito et al. remains unverified and is not treated as established evidence. The WMO page checked was last updated 16 November 2026 and described the provisional 2026 WMO-No. 8 edition as submitted for INFCOM-4 approval; its outcome after the 23–27 November meeting remains unconfirmed.

## Draft coverage and scientific checks

- Bab I includes background, research questions, objectives, conditional hypotheses, benefits, scope, qualified novelty, and organization.
- Bab II develops AWS measurement quality, sensor deviations and uncertainty, meteorological identifiability, soft/virtual sensors, physics-guided terminology, residual interpretation, prior studies, and synthesis.
- Bab III specifies an auditable data workflow, target-leakage checks, conditional baselines and physical constraints, time-based validation, separate estimation and fault metrics, uncertainty analysis, and fallback plans.
- Unknown station, instrument, dataset, channel, sampling, label, equation, model, loss weight, and threshold details are left for audit or supervisor decision. No station count, sensor model, data period, label set, hyperparameter, result, or fault performance was invented.
- The target channel and derived signals that depend on it are excluded from an independent estimator. Physics-informed terminology is conditional on a valid constraint that depends on trainable outputs. Fault detection is not equated with anomaly screening, isolation, or accommodation.

The Markdown and DOCX were checked for matching corrected equations and terminology. The DOCX passes ZIP/XML structural checks and contains 203 paragraphs, 0 tables, and 2 section properties. It retains the Universitas Indonesia/Sarjana Fisika cover and contains Bab I–III without the duplicate Magister cover, dummy abstract text, or Bab IV–V material. Bab I page numbering restarts at 1 in the section properties. The displayed equations are readable text, not native Word equation objects.

**Visual validation was not completed.** LibreOffice/soffice was unavailable and the earlier Word COM page-image export failed with `0x80070005`. Page breaks, headers/footers, typography, and equation wrapping therefore still need inspection in Word or another renderer. The DOCX is structurally checked, not visually validated.

## Unresolved decisions

The critical unresolved items are dataset access and provenance; station and instrument identity; period, cadence, units, missingness, and channel lineage; truly independent predictors; calibration/maintenance records and fault labels; valid physical equations; healthy training periods; temporal/station split design; thresholds and event metrics; and supervisor approval of title, terminology, and scope. These are recorded in [OPEN_RESEARCH_DECISIONS.md](OPEN_RESEARCH_DECISIONS.md).

## Existing documentation drift

The database is the operational source of truth. Several project notes still describe an earlier state and were left untouched: `00_Control/ASSUMPTIONS.md` says 38 PDFs; `00_Control/CODEX_HANDOFF.md` describes 38 sources and 3 evidence records; `00_Control/IMPLEMENTATION_STATUS.md` says there are 3 evidence records; `00_Control/LOCAL_VALIDATION_RUNBOOK.md` also describes 3 records; and `00_Control/CLI_REFERENCE.md` still labels the initial 38-document validation as current. These statements conflict with the current database counts above and should be reconciled in a separate documentation task.

## Protection and Git state

The evidence database, source PDFs, extraction outputs, extraction code, official UI template, original edited source documents, and pre-existing v0.1 Markdown draft were not modified by this drafting task. The database hash matched the initial read-only check; final SHA-256: `6C9BAC241F0FB40CF4E1471F15CE9CAB6230F664D578AFD026CCC45551F6149E`. Existing user changes visible in Git status were preserved; no reset, cleanup, commit, or history operation was run. Only the requested new deliverables were added, and the task's temporary QA directory was removed after inspection.
