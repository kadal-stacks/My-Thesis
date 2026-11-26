# ADR-002: SQLite and Lexical Retrieval First

**Status:** Proposed, conditional on runtime validation  
**Date:** 2026-11-26

## Context

The corpus initially contains 38 PDFs. The target laptop has 8 GB RAM. A separate database service or vector database is not justified before a traceable baseline search system exists.

## Decision

Use SQLite as the local operational store. Evaluate SQLite FTS5 as the initial full-text retrieval engine. Check FTS5 availability at runtime on the actual Windows environment before relying on it.

Do not introduce embeddings, vector storage, or a local reranker until a hand-checked query set demonstrates material weaknesses in lexical retrieval.

## Consequences

Positive:
- Single local database file.
- Low operational overhead.
- Transactions and referential constraints.
- Page-level lexical retrieval can preserve exact source provenance.

Risks:
- FTS5 availability depends on the SQLite build.
- Lexical retrieval may miss semantic matches and synonyms.

## Revisit When

- FTS5 is unavailable or inadequate after evaluation.
- Query tests show consistent semantic retrieval failures that affect the thesis workflow.
