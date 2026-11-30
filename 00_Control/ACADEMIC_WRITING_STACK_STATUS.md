# Academic Writing Stack — Local Installation and Integration Status

**Updated:** 2026-11-30  
**Status:** Local installation reported by the user; not independently inspected in this remote documentation task  
**Project:** Thesis Copilot

## 1. Purpose

Record the current academic-writing skill stack, the scope of each component, and the boundaries between institutional writing conventions, the researcher's own voice, analytical governance, and final prose editing.

This document is a handoff and status record. It is not proof that every skill is discoverable in a newly opened Codex session or that all workflows have passed runtime tests.

## 2. Installed components reported by the user

| Component | Scope / path | Responsibility | Status |
|---|---|---|---|
| `academic-thesis-coach` | User-level: `C:/Users/Kadal/.agents/skills/academic-thesis-coach/SKILL.md` | Thesis planning, academic objectives, research-question/method alignment, academic coaching | Installed; local presence and frontmatter checks reported passed |
| `c4-academic-writing` | Project-level: `.agents/skills/c4-academic-writing/SKILL.md` | Revised Bloom alignment, C4 analysis checks, objective–method–evidence alignment | Installed; local checks reported passed |
| `THESIS_STYLE_PROFILE.md` | Project control: `00_Control/THESIS_STYLE_PROFILE.md` | Limited Indonesian thesis-genre and template convention profile | Created; local presence reported |
| `unslop-academic-writing` | User-level skill folder | Final prose cleanup, used after substantive drafting | Existing skill; automatic roster discovery was not established in this receipt |
| `codex-research` | Existing research skill | Research discovery and evidence work | Existing; route research tasks here |
| `codex-token-discipline` | Existing development skill | Token-aware code/extraction implementation | Existing; route code and extraction tasks here |
| `citation-verification` | Existing citation skill | Bibliographic and citation checks | Existing; use for verification, not to invent missing metadata |

The paths and checks in this table are reported from the user's local work receipt. They were not re-read from the Windows filesystem during this GitHub documentation update.

## 3. Style profile: scope and evidence limits

The user reports that `THESIS_STYLE_PROFILE.md` was derived from:
- Two local Indonesian thesis/proposal examples.
- The official UI thesis template.

The profile:
- Records observed genre and template conventions, not universal rules for every Indonesian undergraduate thesis.
- Labels its evidential basis as limited.
- Avoids copying passages or retaining student names.
- Separates thesis-genre conventions from the researcher's personal writing voice.

It must remain advisory. The university/department guide, current official template, supervisor decisions, and explicit user decisions have higher authority.

### Personal voice calibration

The profile does **not** claim to model the researcher's personal voice. To calibrate that voice, the researcher must identify 1–3 pages of their own unassisted writing. Do not infer personal voice from anonymized third-party examples, the template, or fiction writing without explicit approval.

The style profile's content is not copied into this repository status record. The user should review and commit the actual profile locally if they want its full content version-controlled.

## 4. Bloom taxonomy and C4 policy

The project skill covers Revised Bloom's C1–C6 so learning/research objectives can match the actual cognitive work. C4 corresponds to Analyze / menganalisis in the Revised Bloom taxonomy.

The skill must not classify an objective from an isolated verb alone. Analyze the complete action, object, operation, relationships, evidence/method, and inspectable output. The C4 sub-processes remain:
- Differentiating.
- Organizing.
- Attributing.

Do not force every objective, method statement, or sentence into C4. Do not replace ordinary Indonesian academic diction with unnatural taxonomy terminology merely to make C4 visible.

The user reports consulting Cornell's teaching guide and UPN Veteran Jakarta's assessment guidance for the C4 mapping:
- https://teaching.cornell.edu/resource/blooms-taxonomy
- https://hukum.upnvj.ac.id/wp-content/uploads/2025/07/Pedoman-Penyelenggaraan-UTS-UAS-dan-Penyusunan-Soal-di-Lingkungan-Fakultas-Hukum-Universitas-Pembangunan-Nasional-Veteran-Jakarta.pdf

The vocabulary reference also corrects the Newton et al. source breakdown: 47 verb lists from 35 sources, comprising 31 universities, three textbooks, and the UK Higher Education Academy. The user reports that both installed guide copies were corrected and compared locally.

## 5. Humanizer decision

The user reports reviewing:
- https://github.com/junbolian/academic-humanizer
- https://github.com/Oskarhn/humanizer

The reported assessment was that the repositories' stated language coverage did not establish suitability for Indonesian academic prose. No additional generic humanizer package was added. Instead, the new thesis-coach skill routes final prose cleanup to the existing `unslop-academic-writing` skill.

This is a project decision based on the reported review, not a claim that either repository has been exhaustively benchmarked for Indonesian.

## 6. Intended skill routing

Use a staged handoff rather than loading the whole skill collection for every prompt:

1. Research discovery and evidence retrieval: `codex-research`.
2. Thesis planning and academic reasoning: `academic-thesis-coach`.
3. Bloom/C4 and objective–method–evidence review: `c4-academic-writing`.
4. Source/citation verification: `citation-verification`.
5. Code, local extraction, and tooling: `codex-token-discipline`.
6. Final prose cleanup after content is stable: `unslop-academic-writing`.

Use only the relevant skill for the current phase. A prose cleanup skill must not silently change research claims, methods, citations, uncertainty, or the researcher's approved meaning.

## 7. Reported verification and limits

The user's local work receipt reports:
- User-level thesis-coach skill exists and its frontmatter is valid.
- C4 skill exists at the project scope and its frontmatter is valid.
- C4 references, policy, templates, and guide files exist at their expected local paths.
- C4 package manifest hashes were checked before installation; 11 copied package files still match the manifest.
- Both local vocabulary guide copies match each other.
- Newton et al. description corrected in both guide copies.
- Project style profile exists and is labeled as limited evidence.
- No MCP server, runtime package, API, database, or Codex configuration was changed as part of those skill installations.
- No executable/runtime tests were run; automatic discovery in a fresh Codex session was not tested.

These results are user-reported. The GitHub documentation task did not repeat local filesystem tests.

## 8. Synchronization policy

The local style profile and installed skills should be reviewed and committed from the Windows worktree by the user:
1. Inspect `git status` and diffs.
2. Back up local uncommitted changes.
3. Compare project-scoped C4 files against the v1.0.0 package manifest.
4. Stage only intended, non-sensitive source and documentation.
5. Keep the user-level `academic-thesis-coach` skill out of the project repository unless there is a deliberate reason to vendor a copy.
6. Do not upload private drafts, source PDFs, extracted corpus text, or generated research data.

No local file was edited, staged, or committed by this remote documentation update.
