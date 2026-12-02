# Thesis Copilot

A local-first research assistant for turning a curated scientific PDF corpus into traceable evidence and a defensible undergraduate thesis proposal.

## Current Objective — Proposal Fast Track (2026-12-02)

The immediate deliverable is the revised thesis proposal, not completion of every planned Thesis Copilot feature.

User-reported current status:
- 20/20 sources passed curation (13 previous + 7 additional).
- Candidate extraction v1.3 produced 229 candidates across 20 unique sources, with no reported processing errors. All candidates remain unverified pending human checks against original PDFs.
- Visual extraction checkpoint: 635 visuals; relevance curation and selection remain pending.
- Zotero is integrated with Microsoft Word and 20 journal references have been bibliographed in Word (user-reported; confirm live Zotero fields and refresh behavior locally).

## Immediate Work

1. Confirm 20 references and in-text citations are live Zotero-managed Word fields.
2. Reconcile citations and bibliography against the latest proposal.
3. Verify relevant evidence candidates and attach exact source/page provenance.
4. Revise Bab I–III incrementally while preserving the latest proposal's argument and authorial voice.
5. Curate selected visuals and insert them into a versioned DOCX copy.
6. Refresh bibliography and complete final DOCX QA.

## Research Framing Guardrail

The user's intended central methodological emphasis is a **classification model integrating physics-based rules into the loss function**. Do not dilute this into a generic physics-informed model or silently reframe it as a PINN, regression/soft-sensing model, or anomaly detector. Exact class definitions, rules, equations, loss weighting, inputs, and evaluation metrics must be confirmed from the latest proposal; do not invent them.

Read 00_Control/PROPOSAL_REVISION_GUARDRAILS.md before revising proposal text. It defines diction preferences, revised Bloom taxonomy alignment, minimal-change editing, and evidence integrity.

## Repository Guide

- 00_Control/PRD.md: product requirements and scope.
- 00_Control/ARCHITECTURE.md: component boundaries and data flow.
- 00_Control/DATA_CONTRACTS.md: canonical record contracts.
- 00_Control/IMPLEMENTATION_STATUS.md: implementation and corpus status.
- 00_Control/QUALITY_GATES.md: testable quality requirements.
- 00_Control/CODEX_HANDOFF.md: current session handoff and next actions.
- 00_Control/EVIDENCE_CURATION_WORKFLOW.md: evidence verification procedure.
- 00_Control/PROPOSAL_REVISION_GUARDRAILS.md: proposal diction, taxonomy, and revision contract.
- AGENTS.md: repository-level AI development and academic integrity rules.

## Local-First Data

PDFs, extracted full text, local database/indexes, quality reports, Zotero database, evidence exports, figure assets, and generated thesis drafts are local research data. Do not commit them to Git unless explicitly approved. Do not overwrite the official UI DOCX template or latest approved proposal.

## Historical MVP Validation

See 00_Control/IMPLEMENTATION_STATUS.md for the November 26, 2026 user-reported M1–M7 local validation receipt. Those tests were not rerun by the December 2 documentation update.
