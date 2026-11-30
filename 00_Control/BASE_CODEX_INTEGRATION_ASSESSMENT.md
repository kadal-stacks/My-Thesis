# BASE and Codex Integration Assessment

**Status:** Candidate for isolated proof of concept; not installed or integrated  
**Checked:** 2026-11-30  
**Repository:** https://github.com/ChristopherKahler/base  
**Related:** `PROJECT_GOVERNANCE.md`, `TOKEN_EFFICIENCY_POLICY.md`, `ARCHITECTURE.md`

## 1. Summary

BASE means **Builder's Automated State Engine**, created by Christopher Kahler. Its stated purpose is to maintain project memory and a knowledge graph that can brief an agent with relevant project context during a work session.

The public README describes:
- Code structure extracted with Tree-sitter.
- Project entities such as projects, milestones, tasks, decisions, and rules.
- Markdown document structure, links, tags, and headings.
- A graph/query layer using Oxigraph and SPARQL.
- N-Quads text persistence.
- Automatic context injection through Claude Code hooks.

The README currently says it works with Claude Code and lists Codex and Antigravity as "coming soon." Therefore, do **not** describe BASE's Codex integration as officially supported or available through its installer as of this assessment.

Primary source: https://github.com/ChristopherKahler/base

## 2. Fit for Thesis Copilot

BASE may help reduce repeated manual briefing by connecting:
- Project decisions and their rationale.
- Current tasks and milestones.
- Architecture and data-contract documents.
- The C4-AWG governance documents.
- Relationships among chapters, objectives, evidence records, and methods, if those relationships are deliberately modeled.

This is complementary to—not a replacement for—the current Thesis Copilot components.

| Component | Authoritative responsibility |
|---|---|
| Literature Pipeline / SQLite evidence store | Source identity, extracted pages, evidence, verification status, bibliographic records |
| University guide and approved DOCX template | Required formatting and institutional constraints |
| Project governance / architecture / data contracts | Product and implementation decisions |
| C4-AWG | Cognitive-level and analytical-writing governance |
| BASE (optional) | Project memory and relationship-oriented context retrieval |
| Codex | Selective reasoning, code changes, and bounded drafting/edit plans |

Do not let an inferred graph edge override a verified evidence record or a user-approved research decision.

## 3. Codex bridge possibility

Codex documentation now describes lifecycle hooks that can run local scripts or MCP tools during agent events. Relevant events include prompt submission and tool-use lifecycle hooks. This creates a possible integration point for a local adapter.

Documentation: https://developers.openai.com/codex/hooks

A possible future bridge:

```text
Codex prompt / file operation
    -> local Codex hook
    -> small adapter script
    -> BASE CLI query (or local project-context query)
    -> bounded, relevant context
    -> Codex reasoning
```

This is an integration proposal, not a working implementation. It must be validated against the installed Codex version and BASE's actual CLI contracts.

Hooks do not inherently consume model usage. A local hook can run without an LLM, but any context it injects becomes part of the model's input and can increase token usage. Keep output short, relevant, and capped.

## 4. Risks and constraints

1. **Integration maturity:** BASE's README does not yet list Codex as a supported integration. A custom adapter may be needed; avoid relying on undocumented Claude-specific hook behavior.
2. **Windows setup:** Verify the release binary, CLI, paths, and process startup on the actual Windows machine. Do not assume a macOS/Linux command works unchanged.
3. **Context bloat:** A graph query that returns too much context recreates the same token problem. Context must be query-driven and bounded.
4. **Conflicting authority:** Graph memory is a retrieval aid, not the source of truth for evidence or institutional requirements.
5. **Data exposure:** Graph records may contain research decisions or excerpts. Keep private project memory local and do not commit it automatically.
6. **Graph extraction:** The README describes an LLM-assisted document graph extraction command. Do not run it over the entire literature corpus by default; this can introduce additional model usage and unverified claims.
7. **Maintenance:** Pin the tested version and define a rebuild/recovery procedure before making BASE a critical dependency.

## 5. Safe proof-of-concept gate

Use a disposable test workspace, not the active project folder.

The proof of concept should pass all of these:
- BASE installs and runs on the actual Windows setup.
- A project can be scoped without scanning unrelated folders.
- Markdown decisions and project docs can be queried locally.
- A Codex hook or explicit adapter can retrieve context without depending on Claude Code settings.
- Output is capped and deterministic enough to keep context small.
- Missing BASE or adapter failure does not block normal Codex work (fail-open).
- No PDFs, full extracted text, database files, or drafts are uploaded.
- Local graph data is excluded from source commits unless the user explicitly chooses otherwise.
- The adapter adds useful context compared with reading the project checkpoint alone.

If these conditions fail, retain simple Markdown checkpoints and explicit local retrieval. Do not force a knowledge graph into the MVP.

## 6. Decision

**Decision: evaluate, do not install into the active Thesis Copilot workspace yet.**

BASE is a promising optional project-memory layer. It is not required for literature processing, evidence traceability, DOCX production, or token-efficient drafting. First make the deterministic local workflows reliable; add BASE only if the proof of concept measurably reduces repeated briefing without increasing noise or maintenance cost.

## 7. Sources

- BASE repository and README: https://github.com/ChristopherKahler/base
- Codex hooks documentation: https://developers.openai.com/codex/hooks
