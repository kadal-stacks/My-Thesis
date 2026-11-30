# C4 Academic Writing Governance — Integration Status

**Package:** C4 Academic Writing Governance (C4-AWG)  
**Package version:** 1.0.0  
**Status:** Installed project-scoped locally (user-reported); remote source publication pending  
**Updated:** 2026-11-30

## 1. Purpose

C4-AWG governs the use of Revised Bloom's Taxonomy in academic articles, research proposals, thesis sections, objectives, methods, and discussion. It classifies the complete research action rather than treating a verb as proof of cognitive level.

Core rules:
- Use Revised Bloom C1–C6.
- C4 corresponds to Analyze / menganalisis.
- C4 Analyze is examined through Differentiating, Organizing, and Attributing.
- A C4 claim should identify an object, analytical operation, relationship/structure, evidence or method, and inspectable output.
- Do not force every objective or sentence to C4.
- Distinguish C3 application, C5 evaluation, and C6 creation where appropriate.
- Preserve evidence integrity, uncertainty, discipline-appropriate wording, and the author's intent.
- The internal 0–10 editorial rubric is not a validated psychometric scale or official Bloom instrument.

## 2. Package components

The v1.0.0 package produced for this project contains:
- PRD for C4 Academic Writing Governance.
- Codex skill `c4-academic-writing`.
- Canonical C4 analysis vocabulary/reference.
- Machine-readable policy and dependency YAML.
- Sentence review and objective-alignment templates.
- ChatGPT project instructions and AGENTS snippet.
- Worked examples and sample audit output.
- Installation and dependency documentation.

The base skill has no required Python package, Node package, API, database, MCP server, or external service.

## 3. Local installation reported by the user

The user reports that the project-scoped skill is installed at:

```text
.agents/skills/c4-academic-writing/SKILL.md
```

The standalone reference is reported at:

```text
00_Control/C4_Academic_Analysis_Vocabulary_AI_Context.md
```

The PRD, policies, templates, examples, dependency description, and integration notes are reported under:

```text
00_Control/C4_Academic_Writing_Governance/
```

The skill's template paths were adjusted for this project. It routes thesis planning, research, token discipline, and prose cleanup to the relevant existing skills. Project `AGENTS.md`, the approved template, supervisor decisions, and verified evidence remain higher priority.

The user reports that the original ZIP's 14 manifest entries matched their declared hashes before installation, 11 copied package files still match the manifest, the referenced files exist, and both local guide copies match. These checks were not independently repeated in this remote task.

## 4. Vocabulary reference correction

The user reports correcting the Newton et al. breakdown in both installed guide copies. The cited study analyzed 47 verb lists from 35 sources: 31 universities, three textbooks, and the UK Higher Education Academy.

The analytical warning remains important: a verb by itself is not a reliable classifier of Bloom level.

Source:
https://www.frontiersin.org/journals/education/articles/10.3389/feduc.2020.00107/full

## 5. Remote repository status

At the prior remote inspection, the baseline branch did not contain the project skill and governance source files. The local installation is now reported complete, but this documentation branch still does not vendor the complete C4 package. The user should review and commit the intended project-scoped files from the local Windows worktree after checking local Git state.

Do not overwrite the local installation or copy the user-level thesis-coach skill into the project automatically.

See `ACADEMIC_WRITING_STACK_STATUS.md` for the broader skill-routing and style-profile decisions.
