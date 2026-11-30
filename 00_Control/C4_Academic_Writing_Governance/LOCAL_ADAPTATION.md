# Local Installation and Integration Notes

**Package:** C4 Academic Writing Governance v1.0.0  
**Scope:** This thesis project only  
**Installed:** 2026-11-30

## Source and integrity

The supplied ZIP's 14 manifest-listed entries were checked against their declared sizes and SHA-256 hashes before installation; all matched. Initially, the standalone `C4_Academic_Analysis_Vocabulary_AI_Context.md` matched the ZIP's bundled canonical C4 reference byte-for-byte (SHA-256 `55c764edacfed3ec9b7428b39348ee1c6cc382cf20eb4f7bee40771cbb8776af`). The manifest is an internal consistency check, not a publisher signature.

The bundled `INSTALL_TO_CODEX_PROJECT.ps1` was inspected but not run. The installation was performed manually after checking that both destination folders and the control-folder guide path were absent. The installer script and `README_INSTALL.md` were not copied. The supplied ChatGPT instructions were retained as reference material only; no ChatGPT project instructions or Codex configuration were changed.

## Local adjustments

- Installed the skill at project scope: `.agents/skills/c4-academic-writing/`.
- Kept the C4 policy, templates, examples, PRD, dependency description, manifest, and optional ChatGPT reference files under this control folder.
- Corrected the sentence-template path in the skill to point to `00_Control/C4_Academic_Writing_Governance/03_TEMPLATES/`.
- Added project-specific context at `00_Control/C4_Academic_Analysis_Vocabulary_AI_Context.md`; it is the same content as the bundled reference. The bundled copy remains beside `SKILL.md` so that the skill is self-contained.
- Corrected one source description in both installed guide copies: Newton et al. (2020) analyzed 47 lists from 35 sources (31 universities, three textbooks, and the UK Higher Education Academy), not 35 universities and textbooks. The original Downloads files and source ZIP remain unchanged; this installed-copy correction means the original manifest hash no longer describes the two corrected guide files.
- Added routing notes for `academic-thesis-coach`, `codex-research`, `codex-token-discipline`, and `unslop-academic-writing`. Use the single skill best suited to each phase; carry compact verified evidence between research and drafting phases.
- Project `AGENTS.md`, the approved UI template, supervisor decisions, confirmed research direction, and verified literature remain higher priority than this package's PRD or YAML policy.

## Dependencies and omissions

The package declares no runtime package, API, database, external service, or MCP-server dependency. The skill uses its bundled Markdown reference and can consult the project-local YAML policy and templates. No plugin was added. The package's internal C4 rubric is an editorial aid, not a validated measurement instrument.

The package describes a skill and governance documents; it does not automatically update objectives, research methods, thesis prose, or the main project PRD. Make those changes only as part of a separately requested thesis task.
