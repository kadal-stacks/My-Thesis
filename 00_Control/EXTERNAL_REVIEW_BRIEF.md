# External Architecture Review Brief

**Review type:** Independent design critique  
**Status:** Prepared for optional review; not a blocker for the first Codex task  
**Updated:** 2026-11-26

## Context

Thesis Copilot is a local-first, single-user research assistant for a curated academic PDF corpus and undergraduate thesis proposal. The target machine is Windows 11 with 8 GB RAM. Existing scripts perform PDF profiling, page-level text extraction, and bibliographic metadata candidate collection. Existing extraction outputs have not yet passed a dedicated quality audit.

## Review Scope

Review the following documents together:
- PRD.md
- ARCHITECTURE.md
- DATA_CONTRACTS.md
- IMPLEMENTATION_STATUS.md
- QUALITY_GATES.md
- MVP_EXECUTION_PLAN.md
- CODEX_HANDOFF.md
- ASSUMPTIONS.md
- DECISIONS/ADR-*.md

## Questions for the Reviewer

1. Does the architecture satisfy the primary outcome without unnecessary components?
2. Are component boundaries and data flow coherent and implementable for one developer?
3. Are source identity, page provenance, metadata status, evidence verification, and schema migration adequately defined?
4. Are SQLite and FTS5 reasonable first choices for a 38-PDF corpus on an 8 GB Windows machine? What specific evidence would justify changing them?
5. Are the proposed quality gates measurable and resistant to false confidence from successful process exit codes?
6. Does the first extraction-audit task have a narrow enough scope and sufficient acceptance criteria?
7. What are the highest-impact failure modes or hidden dependencies?
8. Which decisions genuinely block the first coding task, and which can safely remain open?

## Required Review Format

For each finding, provide:
- Severity: critical / high / medium / low.
- Affected document and section.
- Concrete issue and why it matters.
- Specific proposed correction.
- Whether it blocks the first Codex task.

Separate confirmed defects from preferences and speculative concerns. Do not propose adding a framework, database, model, agent, or service without a concrete requirement.

## Non-Goals

Do not rewrite the PRD wholesale, invent research requirements, assume local environment facts, or treat planned features as implemented. Do not request or upload the user's PDF corpus. This review is optional and does not replace local execution tests.
