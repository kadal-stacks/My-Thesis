# Current Project Handoff — Thesis Copilot and Evidence Curation

**Repository:** kadal-stacks/My-Thesis  
**Working branch:** `architecture/mvp-baseline`  
**PR:** [#1 — Draft, not merged](https://github.com/kadal-stacks/My-Thesis/pull/1)  
**Local project root:** `C:\Users\Kadal\Documents\Skripsi`  
**Current phase:** academic evidence curation using the validated local Thesis Copilot database.

## 1. Do not restart completed work

M1–M7 implementation is present and has been exercised locally. The user's local validation receipt is summarized in `IMPLEMENTATION_STATUS.md`.

Reported local baseline:
- Python 3.13.18; uv 0.13.10; SQLite 3.54.1; FTS5 available.
- 34 unit tests passed.
- 38 documents audited: 35 pass, 3 review_required, 0 fail.
- Database imported 38 source records and 652 pages. Three review-required sources were excluded from default page indexing.
- SQLite integrity check passed; foreign-key violations empty.
- 652 FTS rows match 652 imported pages.
- Exact-term search/page smoke checks passed.

**Do not run `db-init` again. Do not re-import or rebuild the local database as a routine next step.** The database already contains the 38-source inventory, page index, and three evidence records. Continue from the current local state. Use read-only `db-check`, `search`, and `page` commands as needed. Re-import only if a specific, justified source-change scenario is identified and the fail-closed safeguards are understood.

## 2. Local project boundaries

- User runs local PowerShell commands; assistant cannot directly write to the user's local SQLite database.
- Use exact commands and concise copy-paste instructions.
- Keep the local database, extraction reports, evidence, matrix, draft, and DOCX outputs out of Git.
- Do not modify source PDFs, legacy JSONL, manifests, or the official UI DOCX template.
- The modified local file `03_Proposal/Template Tugas Akhir UI.docx` must not be restored, overwritten, or committed.
- Do not use destructive Git commands (`reset`, `restore`, `stash`, `clean`) without inspecting the state and obtaining explicit permission.
- PR #1 remains draft; never merge without explicit approval.

## 3. Current local evidence inventory

The only curated pilot source is Nie et al. (2023), item #33:
- Source SHA: `sha256:5fae66d504b2269e4e6197ca87d56a5ce992bbbee3cc345ed3266b566cc2eb80`
- Verified metadata: *Sensor Fault Diagnosis, Isolation, and Accommodation for Heating, Ventilating, and Air Conditioning Systems Based on Soft Sensor*, Actuators 12(10), 389, DOI 10.3390/act12100389.
- Evidence #1 `2cc3c4ee-d125-4e85-8582-dddb06082b43`: source_checked.
- Evidence #2 `149f9be2-e43a-4f7d-865d-28332728df60`: source_checked.
- Evidence #3 `b1174272-ed1e-41c1-a884-700b0bd27310`: unverified; finding and interpretation still need review/update.

This is a pilot only. It does not mean the literature base is complete.

## 4. Immediate next action

Complete the third Nie et al. evidence record only after checking its page-2 excerpt against the original PDF. The proposed finding and interpretation are:

- **Finding:** The paper identifies three primary categories of soft sensor models: mechanism-based, knowledge-based, and data-driven approaches.
- **Interpretation:** The classification provides a framework for organizing soft sensor approaches according to their underlying modeling principles. This distinction is useful for reviewing alternative modeling strategies and evaluating their suitability for a particular application. However, the classification alone does not establish the superiority of one approach over another.

Keep the finding source-derived and the interpretation clearly analytical. Then update the local record using the CLI's evidence-update command and set a verification state only after the source check. Do not silently mark it researcher_verified.

## 5. Paper-review sequence

Use `EVIDENCE_CURATION_WORKFLOW.md` as the authoritative procedure.

1. Close the incomplete Nie et al. evidence record.
2. Deep-review Batch I in this order:
   - Mattera et al. (2018), virtual sensors for ventilation units;
   - Darvishi et al. (2023), sensor fault detection/isolation/accommodation in digital twins;
   - Jiang et al. (2021), full 14-page soft-sensor review;
   - Kadlec et al. (2009), data-driven soft sensors;
   - revisit Nie et al. (2023) to connect its SFDIA framework to the other reviewed sources.
3. Do not jump to model design or Chapter II prose until evidence from multiple relevant sources has been compared.

The one-page Jiang item #16 is a duplicate/incomplete early-access notice. Use full paper item #1 for substantive review. Preserve the duplicate record.

## 6. Research assumptions still open

The intended research direction is a meteorology-informed/physics-informed soft sensor for AWS air temperature, potentially followed by residual-based sensor monitoring. The dataset, available independent meteorological inputs, sensor specifications, fault ground truth, target model, exact equations/loss, thresholds, and evaluation metrics remain unconfirmed.

In particular:
- Do not use dew point derived from the temperature/RH channel under test as an independent feature.
- Do not claim RH and pressure alone uniquely determine air temperature.
- A residual is a diagnostic indicator, not proof of sensor fault.
- Distinguish virtual sensing from fault detection, isolation, classification, and accommodation.
- Keep the baseline simple; add physics-informed learning only when the chosen independent variables and governing constraints justify it.

## 7. Relevant project files

- CLI: `tools/literature_pipeline/scripts/thesis_copilot.py`
- Tests: `tools/literature_pipeline/tests/test_thesis_copilot.py`
- CLI reference: `00_Control/CLI_REFERENCE.md`
- Local validation runbook: `00_Control/LOCAL_VALIDATION_RUNBOOK.md`
- Evidence curation workflow: `00_Control/EVIDENCE_CURATION_WORKFLOW.md`
- Implementation/status receipt: `00_Control/IMPLEMENTATION_STATUS.md`

Do not recreate the repo, reset the branch, or rerun completed setup steps. Preserve the user's existing local work.
