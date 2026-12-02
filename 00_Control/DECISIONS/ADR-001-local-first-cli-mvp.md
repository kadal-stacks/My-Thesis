# ADR-001: Local-First, CLI-First MVP

**Status:** Proposed baseline  
**Date:** 2026-11-26

## Context

The system targets an individual researcher on Windows 11 with 8 GB RAM. The primary outcome is a traceable proposal workflow, not a general multi-user research platform. A GUI, local LLM, and multi-agent environment add development and operational cost before the evidence pipeline is proven.

## Decision

Build a local Python application with a CLI-first interface. Keep PDF processing, normalization, indexing, and lexical retrieval local and offline-capable after installation. Defer GUI/dashboard and local LLM.

## Consequences

Positive:
- Smaller implementation surface.
- Easier automation and testing.
- Lower memory and service requirements.
- Core research data can remain on the user's machine.

Trade-offs:
- Initial interface is command-line oriented.
- Reasoning uses user-mediated, bounded evidence handoff until a later integration is justified.

## Revisit When

The CLI workflow is stable and there is a concrete usability need that cannot be met efficiently through the CLI.
