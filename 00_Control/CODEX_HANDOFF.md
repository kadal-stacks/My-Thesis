# Current Project Handoff — Thesis Proposal Fast Track

**Repository:** kadal-stacks/My-Thesis  
**Working branch:** architecture/mvp-baseline  
**PR:** #1 — Draft, not merged  
**Local project root:** C:\Users\Kadal\Documents\Skripsi  
**Updated:** 2026-12-02  
**Current objective:** finish proposal revision using Zotero-linked citations and source-traceable evidence; do not expand Thesis Copilot scope unless required.

## 1. Current user-reported progress

- 20/20 sources passed journal/source curation (13 previous + 7 additional).
- Candidate extraction v1.3 produced 229 candidates across 20 unique sources, with no reported processing errors.
- All 229 candidates remain **unverified**. Curator/source quality PASS is not equivalent to human evidence verification.
- Candidate categories: evaluation methodology 63; limitations/uncertainty 60; physics-informed ML 34; numerical results 22; psychrometric/thermodynamic constraints 21; meteorological temperature estimation 14; sensor fault diagnosis 8; soft-sensor architecture 7.
- Visual extraction checkpoint: 422 prior visuals + 213 from the 7 additional sources = 635 visuals. These require relevance/quality curation before proposal insertion.
- User reports Zotero is integrated with Microsoft Word and 20 journal references have been bibliographed in Word. This local state has not been independently inspected by this repository update.
- Next academic work: evidence extraction/verification and controlled revision of the latest proposal, followed by figure insertion and formatting.

## 2. Immediate priorities

1. Preserve the current Zotero library and Word integration. Do not recreate or bulk-import the same 20 references again.
2. Reconcile in-text citations against actual Zotero items and the current proposal bibliography.
3. Review the 229 evidence candidates in relevant batches; verify excerpts and page numbers against original PDFs before treating them as evidence.
4. Revise the latest proposal incrementally, not by replacing it wholesale.
5. Curate the 635 extracted visuals; insert only selected, source-attributed figures into a copy of the proposal.
6. Finalize formatting and perform citation/figure QA.

## 3. Proposal revision guardrails

Read PROPOSAL_REVISION_GUARDRAILS.md before any proposal-revision session.

Central method emphasis:
- The user's intended contribution is a **classification model that integrates physics-based rules into the loss function**.
- Do not dilute this into a generic "physics-informed model".
- Do not reframe it as a PINN, regression/soft-sensing model, anomaly detector, or residual-only monitoring system unless the latest proposal and user explicitly confirm the change.
- Exact classes, physical rules, equations, loss weighting, independent inputs, assumptions, and evaluation metrics must come from the latest proposal and confirmed decisions. Do not invent missing details.
- Distinguish classification/data loss from the physics-based penalty/constraint term.
- Keep source findings, researcher interpretation, proposed design, and hypotheses separate.

Writing constraints:
- Preserve the latest proposal's structure, argument, and authorial voice wherever defensible.
- Make the smallest effective edit and explain substantive changes.
- Use standard Indonesian academic diction; avoid inflated AI prose and unnecessary jargon.
- Apply revised Bloom taxonomy to calibrate objectives and claim strength (C1 identify, C2 explain/classify, C3 apply, C4 analyze, C5 evaluate, C6 design/develop).
- Avoid vague catch-all use of "kendala", "galat", or "audit". Prefer precise alternatives such as "hambatan/batasan", "kesalahan pengukuran/residu", and "pemeriksaan/penelaahan/verifikasi". Do not mechanically ban valid standard terms such as "keterbatasan".

## 4. Evidence and source integrity

- The 229 JSONL candidate records are staged local artifacts, not verified research evidence.
- Do not change status to source_checked/researcher_verified without checking the original PDF.
- Keep source ID, exact physical PDF page, excerpt, source finding, interpretation, and verification status linked.
- Preserve the El Hachimi publication-date discrepancy (PDF/filename 2023 vs metadata/Crossref 2022) until resolved from authoritative publication records.
- Do not re-extract PDFs or rebuild SQLite unless a specific justified need is established.
- Batch summary reports 20 sources, 229 unique candidate IDs, all curator PASS, all unverified, staging_only=true, sqlite_modified=false, and pdfs_reextracted=false.

## 5. Citation automation decision

Citation insertion can be scripted, but distinguish two goals:
- **Safe and recommended:** Zotero is the bibliographic source of truth; automate citation inventory, DOI/metadata checks, citation-to-reference reconciliation, and QA; use Zotero Word Plugin for live editable citation fields and bibliography refresh.
- **Possible but fragile:** write Zotero-compatible Word field codes directly into DOCX XML. This depends on Zotero's field-code format and embedded citation JSON, is sensitive to document internals, and must be tested on a copy. Do not use as the default.
- **Alternative pipeline:** Pandoc + CSL + BibTeX/RIS can generate formatted citations and bibliography, but may produce static/non-Zotero Word citations and can disturb the official UI DOCX template. Use only if a separate generated-document workflow is explicitly chosen.
- Never replace live Zotero fields with plain text during routine formatting.

## 6. Local project boundaries

- User operates the Windows workspace; remote GitHub updates do not modify local files automatically.
- Keep local database, candidate JSONL/CSV, evidence exports, PDFs, figure assets, Zotero database, and generated proposal DOCX out of Git unless explicitly approved.
- Do not overwrite the original proposal or official UI DOCX template. Work on versioned copies.
- Do not run destructive Git commands without inspecting the working tree and obtaining explicit permission.
- PR #1 remains draft; do not merge without explicit user approval.
- Codex usage is currently unavailable due to the user's usage limit; use manual/local Python workflows and this conversation until access returns.

## 7. Next working sequence

1. Confirm Word's 20 references are Zotero-managed items and citations are live Zotero fields.
2. Run citation inventory against the latest proposal and reconcile missing/unused references.
3. Review relevant evidence candidates, prioritizing support for the physics-based loss/classification method.
4. Revise Bab I–III subsection by subsection under the guardrails.
5. Curate 635 visuals and run figure insertion on a copy.
6. Refresh Zotero bibliography and perform final DOCX rendering/format checks.

## 8. Key project files

- AGENTS.md: repository-wide academic and development rules.
- IMPLEMENTATION_STATUS.md: software and corpus status, with historical validation baseline.
- EVIDENCE_CURATION_WORKFLOW.md: evidence verification protocol.
- PROPOSAL_REVISION_GUARDRAILS.md: diction, Bloom taxonomy, controlled revision, and method-framing rules.
- tools/literature_pipeline/scripts/thesis_copilot.py: local CLI.

This handoff supersedes the previous November 2026 immediate-next-action checkpoint where it conflicts with the current user-reported proposal fast-track status. Historical M1–M7 test results remain historical and were not rerun for this update.
