# ADR-003: Research Data Boundary Between GitHub and Local Machine

**Status:** Proposed target; migration not authorized  
**Date:** 2026-11-26

## Context

The current private GitHub repository contains 38 source PDFs, extracted full text, and manifests. The product direction is local-first. A private repository is still remote storage and must not be described as local-only.

## Decision

Target state:
- GitHub: code, tests, schemas, documentation, and small non-sensitive synthetic fixtures.
- Local machine: source PDFs, extracted full text, quality reports, database/indexes, embeddings if ever added, and working drafts.

Current state:
- Corpus files are already tracked in the repository.
- .gitignore does not untrack existing files.
- No deletion, untracking, history rewrite, or migration is authorized by this ADR.

## Required Migration Procedure

Before moving existing tracked corpus data out of GitHub:
1. Verify complete local copies of all source PDFs and derived files.
2. Compare relative file lists and SHA-256 hashes.
3. Create a backup and verify it independently.
4. Propose the exact paths to untrack.
5. Explain that ordinary deletion in a new commit does not erase previous Git history.
6. Discuss history rewriting only if the user explicitly requires removal from repository history.
7. Obtain explicit approval before executing the migration.

## Consequences

The current repository may continue to contain corpus data temporarily. New local-generated data paths should be ignored, but tracked files remain tracked until a separately approved migration.
