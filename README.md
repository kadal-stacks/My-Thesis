# Thesis Copilot

A local-first research assistant for turning a curated scientific PDF corpus into traceable evidence and a defensible undergraduate thesis proposal.

## Current MVP Goal

1. Validate existing PDF extraction outputs.
2. Normalize source, metadata, and page-level records.
3. Provide reliable local full-text search with source/page provenance.
4. Curate evidence and export bounded research context.
5. Support staged proposal drafting and DOCX production.

## Repository Guide

- 00_Control/PRD.md: product requirements and scope.
- 00_Control/ARCHITECTURE.md: component boundaries and data flow.
- 00_Control/DATA_CONTRACTS.md: canonical record contracts.
- 00_Control/IMPLEMENTATION_STATUS.md: verified implementation state.
- 00_Control/QUALITY_GATES.md: testable quality requirements.
- 00_Control/CODEX_HANDOFF.md: first bounded implementation task.
- 00_Control/MVP_EXECUTION_PLAN.md: end-to-end MVP milestones and exit criteria.
- 00_Control/PRE_CODEX_READINESS.md: pre-implementation gate and local checks.
- 00_Control/LOCAL_SYNC_GUIDE.md: safe Windows workspace/GitHub synchronization.
- 00_Control/DECISIONS/: architecture decision records.
- 00_Control/PROJECT_GOVERNANCE.md: authority, source-of-truth, change approval, and repo workflow.
- 00_Control/TOKEN_EFFICIENCY_POLICY.md: deterministic work first and context discipline.
- 00_Control/DOCUMENT_PRODUCTION_WORKFLOW.md: planned template-driven Word generation, fields, captions, cross-references, and iterative recalibration.
- 00_Control/EVIDENCE_PIPELINE_SCALING_PLAN.md: resource-aware bulk processing and multiprocessing benchmark plan.
- 00_Control/BASE_CODEX_INTEGRATION_ASSESSMENT.md: optional BASE evaluation and Codex bridge status.
- 00_Control/C4_AWG_INTEGRATION_STATUS.md: C4 Academic Writing Governance package/versioning status.
- 00_Control/ACADEMIC_WRITING_STACK_STATUS.md: local academic skills, limited genre profile, and routing decisions.
- 00_Control/PROJECT_CHECKPOINT_2026-11-30.md: current project handoff and next actions.
- 00_Control/PROPOSAL_DOCX_REVISION_AUDIT_2026-11-30.md: transcript-based audit of the 2026-11-30 proposal revision attempt and recovery plan.
- AGENTS.md: repository-level AI development and academic integrity rules, including academic skill routing.

## Existing Processing Scripts

Located in tools/literature_pipeline/scripts/:
- profile_pdfs.py
- extract_text.py
- enrich_metadata.py
- common.py
- thesis_copilot.py

See tools/literature_pipeline/README.md for current usage.

## Local-First Data

PDFs, extracted full text, local database/indexes, quality reports, and generated thesis drafts should be treated as local research data. Do not commit them by default. The current private repository contains corpus artifacts from initial setup; do not delete or untrack them until a complete local backup and deliberate migration plan are confirmed.

## Status

The repository is at architecture-baseline stage with the M1–M7 local MVP implementation recorded in IMPLEMENTATION_STATUS.md. The bulk evidence scaling plan, full DOCX authoring engine, and BASE-Codex adapter remain designs or experiments, not implemented features. Academic evidence curation remains incomplete.
