# Token Efficiency Policy

**Status:** MVP operating policy  
**Updated:** 2026-11-26

## 1. Principle

Reduce repeated and irrelevant context, not the evidence needed for a correct academic or engineering decision. Token reduction is not success if traceability, technical accuracy, or research quality declines.

## 2. Local Deterministic Work First

Use local scripts for PDF inventory, hashing, profiling, extraction, metadata candidate collection, normalization, page selection, lexical search, filtering, deduplication, and schema validation. Do not use an LLM for deterministic parsing or bulk file operations when a local script is more reliable.

## 3. Selective Reasoning Context

- Start from the current research question or subsection.
- Search metadata and abstracts first.
- Retrieve only relevant pages and nearby context.
- Include exact source identity and page numbers.
- Keep source text distinct from interpretation.
- Expand context when evidence is insufficient; do not suppress material caveats to save tokens.
- Never load all 38 PDFs into one prompt.

## 4. ChatGPT / Codex Division

- ChatGPT: architecture, research methodology, evidence interpretation, synthesis planning, writing critique, and review of bounded source excerpts.
- Codex: codebase inspection, implementation, refactoring, tests, local execution, debugging, and document-generation automation.
- GitHub: shared versioned source code and documentation.
- Local machine: PDFs, full extracted text, database, indexes, and drafts.

Codex should not be used for open-ended architecture exploration that can be resolved before implementation.

## 5. Tool Discipline

- Follow root AGENTS.md and relevant skill instructions.
- Use one relevant skill at a time.
- Use RTK for noisy terminal output; bypass it when complete logs or exact diffs are required.
- Use Serena only after runtime and project connection are confirmed.
- Use Caveman for compression/recovery when helpful without dropping identifiers or evidence.
- Run Token Report only on explicit request or when diagnosing usage.
- Do not claim token savings without comparable measurements.

## 6. Context Handoff

For long tasks, record only current objective, relevant files/versions, accepted decisions, evidence reviewed and page references, unresolved questions, and next action. Do not duplicate the full conversation or entire corpus.

## 7. Academic Integrity

Never remove citations, page references, uncertainty, contradictory findings, or methodology details merely to shorten context. If a compact summary is insufficient, retrieve the source page.
