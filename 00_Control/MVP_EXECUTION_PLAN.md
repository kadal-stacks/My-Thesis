# MVP Execution Plan

**Version:** 0.1  
**Status:** Proposed execution baseline  
**Updated:** 2026-11-26

## 1. Outcome That Matters

The MVP is complete when the researcher can:
1. Maintain a reliable local register of the curated PDF sources.
2. Search the corpus locally and retrieve relevant page-level passages with source identity and physical page references.
3. Curate evidence while keeping source text, findings, and interpretation separate.
4. Prepare a bounded, traceable evidence pack for research reasoning.
5. Produce and revise a proposal draft in DOCX using the required university template and citation rules.

A full GUI, local LLM, autonomous agent team, cloud service, and vector database are not required for this outcome.

## 2. Milestones

### M0 — Pre-Implementation Baseline
Deliverables:
- PRD reviewed against actual repository and target environment.
- Architecture and data contracts documented.
- Actual implementation state recorded.
- Quality gates and project governance documented.
- First Codex task bounded and testable.

Exit criteria:
- Architecture branch reviewed by the user.
- User approves merging the design baseline.
- Local/remote corpus handling decision is understood.
- No unsupported claim that local runtime or PDF quality has been verified.

Current state: documentation baseline drafted on architecture/mvp-baseline. User review and local environment checks remain.

### M1 — Extraction Quality Audit
Owner: Codex, with ChatGPT review.

Deliverables:
- Read-only audit script.
- Synthetic unit tests.
- Local JSON/CSV quality report.
- Human review queue with filename and physical page references.

Exit criteria:
- All 38 existing JSONL files are structurally inspected.
- Structural failures are separated from heuristic review warnings.
- Known Jiang early-access notice and New Equations watermark-only cases are detected without filename-specific hardcoding.
- No PDF, existing JSONL, or manifest is modified.
- User reviews material anomalies.

### M2 — Corpus Disposition and Portable Normalization
Deliverables:
- Human decisions for unusable, partial, and acceptable sources.
- Portable normalized source and page records derived from existing manifests/JSONL.
- Explicit legacy-to-canonical mapping.
- No unnecessary PDF re-extraction.

Exit criteria:
- Each source has stable content identity and a preserved path.
- Page records retain physical page provenance.
- Unknown legacy provenance stays unknown.
- Import can be repeated safely.

### M3 — Local Database
Deliverables:
- Versioned SQLite schema and migrations.
- Importer for existing JSONL and metadata candidates.
- Processing run/status records.
- Database integrity and rollback tests.

Exit criteria:
- 38 sources can be represented without loss of identity.
- Page records can be retrieved by source and page.
- Re-import does not create duplicates.
- Failed import does not corrupt the last valid database.

### M4 — Lexical Search and Retrieval
Deliverables:
- Runtime capability check for SQLite FTS5.
- Local page-level full-text index.
- Search and page-inspection commands.
- Query relevance smoke-test set.

Exit criteria:
- Exact-term search returns expected known sources.
- Every result includes filename, source identity, physical page, excerpt, and resolvable local source.
- Offline operation is verified after dependencies are installed.

### M5 — Evidence Management and Reasoning Handoff
Deliverables:
- Evidence CRUD or equivalent controlled curation workflow.
- Verification status and evidence type.
- Evidence-to-source/page links.
- Bounded context-pack exporter.

Exit criteria:
- A selected evidence item can be reopened at its source page.
- Interpretation is not represented as source text.
- Context pack carries source/page provenance and verification status.
- No whole-corpus upload or default external API call.

### M6 — Research Synthesis and Thesis Drafting
Deliverables:
- Literature matrix.
- Cross-paper comparison workflow.
- Chapter/subsection drafting workflow.
- Claim-to-evidence review.

Exit criteria:
- Synthesis identifies support, disagreement, limitations, and evidence gaps.
- Draft claims can be mapped to selected evidence.
- The user can review and revise each section.

### M7 — DOCX Production
Deliverables:
- Template inspection and confirmed formatting specification.
- Versioned DOCX output.
- Citation and bibliography validation.
- Document structure checks.

Exit criteria:
- Original official template is never overwritten.
- Generated document follows confirmed university requirements.
- Citations resolve to verified or explicitly flagged metadata.
- Unsupported claims are surfaced for review.

## 3. Codex Task Sizing

Each milestone must be split into independently reviewable tasks. Codex receives:
- One task objective.
- Relevant files only.
- Explicit inputs and outputs.
- Non-goals.
- Acceptance criteria.
- Test commands.
- Data-safety constraints.

Do not ask Codex to implement several milestones in one session. Stop after each task and review the result before continuing.

## 4. Work Split

- ChatGPT: requirements and architecture, research methodology, evidence interpretation, synthesis planning, writing critique, and implementation review.
- Codex: code inspection, implementation, local tests, local corpus audit, debugging, and document automation.
- GitHub: versioned source, documentation, test fixtures, and review workflow.
- User's Windows machine: source PDFs, extracted full text, local database, indexes, and working thesis drafts.

## 5. Critical Path

M0 -> M1 -> M2 -> M3 -> M4 -> M5 -> M6 -> M7

M1 is the first code task. Do not build a database or search index before the existing extraction outputs have been audited and their review-required status is understood.
