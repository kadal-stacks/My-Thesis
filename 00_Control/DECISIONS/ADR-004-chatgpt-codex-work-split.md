# ADR-004: ChatGPT and Codex Work Split

**Status:** Proposed workflow baseline  
**Date:** 2026-11-26

## Context

The user wants to reserve Codex usage for implementation, local execution, testing, and debugging. Architecture exploration and research reasoning can be conducted in ChatGPT against versioned repository documentation.

## Decision

- ChatGPT handles architecture, requirements reconciliation, data-contract design, research reasoning, synthesis planning, writing critique, and bounded implementation review.
- Codex handles repository-local code inspection, implementation, tests, local corpus processing, debugging, and DOCX automation.
- GitHub is the shared versioned handoff surface.
- User's computer remains the execution environment for local research data.
- No claim is made that ChatGPT can execute local tools, local plugins, or Codex skills installed on the user's machine.

## Consequences

- Codex tasks should be narrow and implementation-ready.
- Architecture and research decisions must be recorded in repository documents.
- Local execution results must be reported back to ChatGPT for review.
- External transfer of PDFs or extracted full text requires explicit user decision.
