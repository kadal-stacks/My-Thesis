# Open Research Decisions — Proposal v0.2

This log preserves the source handoff's Confirmed / Tentative / Unknown labels. It records choices that remain open before an approved protocol or final novelty claim; it does not decide them for Farhan.

## Confirmed direction and guardrails

- The current focus is a soft sensor for AWS air-temperature measurement; the handoff says this supersedes the earlier rule-based-classifier focus.
- Exclude the channel under evaluation from estimator inputs, including lagged values and derived variables that depend on it.
- A residual or virtual-sensor discrepancy indicates inconsistency, not proof of a physical sensor fault.
- Distinguish estimation, sensor validation, anomaly/fault detection, isolation, classification, and accommodation.
- Do not claim predictive maintenance, full diagnosis, or accommodation unless the approved method and evidence support those functions.
- The working title is not supervisor-approved.

## Tentative design choices

| Item | Current tentative position | What must be resolved |
|---|---|---|
| Research question | Estimate AWS air temperature independently of the target channel using meteorological information and evaluate estimation/residual utility. | Obtain supervisor approval and align wording with data and feasible evaluation. |
| Modeling | Begin with interpretable physical/conventional and data-driven baselines; consider physics-informed or hybrid modeling only if a valid relationship depends on trainable model outputs. | Choose baselines and any constraint after input audit; do not preselect a neural architecture or call it a PINN by default. |
| Residual evaluation | Assess discrepancy separately from prediction accuracy; call it fault detection only with credible independent condition labels or verification. | Set reference labels, threshold-selection split, alarm persistence, and evaluation protocol. |
| Scope | Focus on estimation and sensor validation/fault detection. | Confirm whether classification, isolation, accommodation, or deployment are excluded in the approved proposal. |

## Unknowns requiring a decision or dataset audit

| Priority | Unknown | Why it matters / required evidence |
|---|---|---|
| Critical | Dataset source, access permission, owner, version. | Establish data rights and reproducibility; the project does not confirm access to any particular BMKG dataset. |
| Critical | Station count and identifiers; locations, coordinates, elevations, local exposure; period, time zone, interval, missingness. | Defines synchronization, representativeness, and feasible temporal/spatial validation. |
| Critical | Target instrument make/model, sensing element, installation, radiation shield/aspiration, response time, calibration and maintenance history. | Defines the measurement and candidate causes of discrepancies. |
| Critical | Channel inventory, units, resolution, probe/logger provenance, derived signals, and timestamp alignment. | Different variable names do not guarantee independent measurements; identify combined probes and derived variables. |
| Critical | Independent predictors: RH, pressure, radiation, wind, independent dew point, neighbor AWS, NWP/reanalysis, or reference thermometer. | Establishes whether temperature is identifiable without target leakage. RH and pressure alone do not generally determine air temperature uniquely. |
| Critical | Health/fault labels, calibration records, technician notes, logger/comms flags, and provenance. | Without independent labels, residual analysis supports inconsistency screening only, not validated fault detection. |
| High | Physical/metrological equations valid for the instruments, units, ranges, and local conditions. | Any training constraint needs stated assumptions, uncertainty, and validity domain. |
| High | Whether a candidate equation depends differentiably on model outputs/parameters. | A fixed rule of the inputs alone does not train the estimator. |
| High | Which periods are considered healthy and how health is established without circular QC. | Fault-contaminated training can teach the estimator the failures it should flag. |
| High | Temporal split dates, weather-regime balance, station holdout, and overlapping-window handling. | Prevents leakage and defines the generalization claim. |
| High | Primary estimation metrics, uncertainty method, false-alarm unit, event-level metrics, persistence, and threshold protocol. | Separates estimation accuracy from monitoring performance and avoids test-set tuning. |
| High | Final role: sensor consistency review, anomaly screening, or supervised fault detection. | Determines labels, metrics, claims, and validation evidence. |
| High | Final research title, terminology, and UI citation/format requirements. | The working title “Meteorologi Informed Soft Sensor untuk Deteksi Gangguan Sensor Temperatur AWS” is provisional. |
| High | Novelty comparison against current AWS methods. | Firdaus et al. (2026) is direct prior art for AWS soft-sensor residual monitoring; Llugsi et al. (2022) and Santoso et al. (2023) also concern AWS error detection. Full-text comparison is needed to settle target-input and label procedures. |
| Medium | The 2025 AWS-paper lead reported as Lukito et al. | Bibliographic identity and details are unverified; keep it out of established claims until confirmed. |
| Medium | WMO-No. 8 status after INFCOM-4 (23-27 November 2026). | The official page checked here was last updated 16 November and does not confirm the outcome on 27 November. Verify the currently approved edition. |

## Explicit fallback rules

1. If independent predictors are insufficient, do not call a model using the target's history independent; obtain an independent measurement or narrow the study.
2. If there are no independent fault labels, report residual patterns and candidate inconsistencies without claiming validated fault detection.
3. If no physical relationship is defensible over the data domain, use it only as a diagnostic or omit it from the loss.
4. If the 2025/2026 AWS prior-art comparison remains incomplete, keep novelty conditional and avoid “first”, “only”, or absolute-gap claims.
5. Do not make the six operational rules from the Khalisha thesis the central physics loss; consider them only as QC context where justified.