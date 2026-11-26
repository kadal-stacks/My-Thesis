# Project Governance

**Status:** Initial working agreement  
**Updated:** 2026-11-26

## 1. Decision Authority

The user is product owner and final authority for research direction, academic interpretation, MVP scope, destructive data operations, major architecture changes, external transfer of research data, final proposal content, and document acceptance.

AI assistants may recommend and implement bounded tasks but must not silently make those decisions.

## 2. Source of Truth

When sources conflict, apply this order:
1. Official university/department guidelines and template.
2. Explicit supervisor instructions and user decisions.
3. Current approved research outline and notes.
4. Verified literature evidence.
5. Project requirements and architecture documents.
6. AI-generated proposals or assumptions.

Record conflicts. Do not silently reconcile them.

## 3. Repository Workflow

- main is the stable integration branch.
- Architecture, experiments, and implementation use named topic branches.
- Review changes before merging into main.
- Do not merge a pull request without explicit user approval.
- Do not force-push, reset, rebase, or rewrite shared history without explicit approval.
- Keep commits scoped and descriptive.
- Keep local research data separate from source code where practical. Migration of already tracked data requires verified local backup and separate approval.

## 4. Change Classification

| Class | Example | Approval |
|---|---|---|
| Read-only | Inspect files, run audit, summarize findings | No additional approval |
| Bounded reversible | Add tests, add report script, documentation on topic branch | Covered by requested task |
| Data mutation | Rewrite extraction outputs, migrate SQLite, bulk metadata edits | Explicit approval |
| Destructive | Delete PDFs, overwrite sole source/draft, remove tracked corpus | Explicit approval and backup verification |
| External transfer | Upload corpus or extracted text to cloud/API | Explicit approval |
| Architectural | Add database, runtime, major package restructuring | Agree design before implementation |

## 5. Development Gate

Implementation begins only when the task has a clear objective and scope, identified inputs/outputs, data contracts or explicit compatibility rules, acceptance criteria, tests/verification procedure, and a rollback plan where data is affected.

The first implementation task after architecture review is the read-only extraction quality audit.

## 6. Work Transparency

For substantial tasks, report planned objective and scope, files expected to change, read-only versus mutating actions, meaningful milestones, and unexpected findings.

Final work receipt must list files read/created/modified/deleted, commands, tests and actual results, blockers, and next step.

Do not provide progress spam for trivial operations. Never claim a test or change that was not observed.

## 7. Completion Definition

A task is complete only when acceptance criteria are checked, actual results are reported, limitations and unverified areas are disclosed, required documentation is updated, and the user can decide whether to merge or continue.
