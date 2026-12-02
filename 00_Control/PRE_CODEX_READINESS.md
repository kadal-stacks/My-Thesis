# Pre-Codex Readiness

**Status:** Design baseline drafted; pending user review and local checks  
**Updated:** 2026-11-26

This checklist defines what must be ready before the first Codex implementation session. It does not claim the local computer has been inspected.

## A. Design and Repository Readiness

| Check | Status | Evidence |
|---|---|---|
| Product scope and priorities | Drafted | PRD v1.1 |
| Actual implementation inventory | Complete for GitHub tree | IMPLEMENTATION_STATUS.md |
| Component boundaries and data flow | Drafted | ARCHITECTURE.md |
| Canonical data contracts | Drafted | DATA_CONTRACTS.md |
| Quality gates | Drafted | QUALITY_GATES.md |
| Local pipeline operations | Documented | LITERATURE_PIPELINE.md |
| Assumptions and open decisions | Documented | ASSUMPTIONS.md |
| Proposed CLI contract | Documented | CLI_REFERENCE.md |
| Project change governance | Documented | PROJECT_GOVERNANCE.md |
| MVP milestone sequence | Drafted | MVP_EXECUTION_PLAN.md |
| First Codex task | Prepared | CODEX_HANDOFF.md |
| Safe synchronization path | Documented | LOCAL_SYNC_GUIDE.md |
| MVP milestone and exit sequence | Documented | MVP_EXECUTION_PLAN.md |
| Architecture decision records | Drafted | DECISIONS/ADR-*.md |
| Repository overview | Present | README.md |

## B. Local Checks That Require Codex or User's Windows Machine

| Check | Status | Required evidence |
|---|---|---|
| Local branch and working tree state | Not verified | LOCAL_SYNC_GUIDE.md; read-only git status and remote checks |
| Python version | Not verified | python --version |
| uv version and environment | Not verified | uv --version, uv run python --version |
| Dependency import health | Not verified | Import smoke test in existing project venv |
| Source PDF local count and hashes | Not verified | Read-only local inventory |
| Local JSONL count and hashes | Not verified | Read-only inventory |
| Local vs GitHub corpus equivalence | Not verified | Compare file lists and SHA-256 |
| Pre-Git backup | User-confirmed | User reports that the pre-Git version was backed up |
| SQLite FTS5 availability | Not verified | Runtime probe |
| Global Codex instructions loaded | Not verified | Small Codex instruction-compliance task |
| Serena availability | Not verified | Verify executable and MCP startup before relying on it |
| RTK hook activation | Not verified | Verify active hook and wrapper output |
| Offline dependency availability | Not verified | uv cache/environment inspection and network-disabled smoke test |

These checks must be observed, not assumed from repository configuration or a prior conversation.

## C. First Codex Session Must Not

- Re-run PDF profiling or extraction.
- Use --overwrite.
- Modify or delete source PDFs, JSONL, or manifests.
- Run OCR.
- Install packages.
- Create SQLite or FTS indexes.
- Upload corpus contents to an external API.
- Start a dashboard or GUI.
- Refactor existing scripts unrelated to the audit.

## D. First Codex Session May

- Read the project instructions and specified pipeline files.
- Inspect manifests and extracted page JSONL.
- Implement the read-only extraction quality auditor.
- Add synthetic test fixtures.
- Write local-only quality reports under 01_Literature/index/quality/.
- Report local environment and corpus mismatches.

## E. Ready-to-Start Definition

The project is ready to start Codex implementation when:
1. The user has reviewed and approved the architecture branch for integration.
2. The local working tree is confirmed safe and current.
3. Codex can read the project instructions and relevant documents.
4. The local Python/uv environment is confirmed usable.
5. The first task is executed exactly within CODEX_HANDOFF.md.

The user has confirmed that the current repository contents were committed from the Skripsi folder and that the pre-Git version was backed up. This is user-reported backup status, not an independent hash verification. The exact current local Git working-tree state and corpus hash equivalence remain to be checked.

The entire product is not expected to be ready at this gate. The gate only authorizes the first bounded implementation task.
