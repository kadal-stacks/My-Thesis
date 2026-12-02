---
name: c4-academic-writing
description: Review, draft, or improve academic articles, research proposals, thesis sections, research questions, objectives, methods, and discussion using Revised Bloom's Taxonomy with a rigorous C4 Analyze check. Invoke when academic writing needs cognitive-level alignment, precise analytical verbs, objective-method-evidence alignment, or anti-slop review.
---

# C4 Academic Writing Skill

## Purpose

Apply Revised Bloom's Taxonomy to academic writing without classifying sentences by verb alone. The skill is designed for academic articles and research proposals across disciplines.

Use this skill when the user asks to draft, revise, or review:
- research questions and objectives;
- hypotheses and conceptual frameworks;
- methodology descriptions;
- data analysis and discussion;
- abstracts and article/proposal sections;
- claims that use analytical verbs such as *analyze, differentiate, compare, identify, relate, examine,* or *attribute*.

## Required references

Read these files selectively:
- `references/C4_Academic_Analysis_Vocabulary.md` — canonical conceptual and vocabulary reference supplied by the user.
- `../../../00_Control/C4_Academic_Writing_Governance/02_POLICY/c4_academic_writing_policy.yaml` is the expected project-install location when the included PowerShell installer is used. If absent, use the rules in this `SKILL.md` and do not assume the file exists.
- `../../../00_Control/C4_Academic_Writing_Governance/03_TEMPLATES/C4_SENTENCE_REVIEW_TEMPLATE.md` is the project template location. If absent, use the output format below.
- `../../../00_Control/C4_Academic_Analysis_Vocabulary_AI_Context.md` is the project-specific companion guide. It is useful when the task concerns the current thesis topic; otherwise prefer the bundled general vocabulary reference and read only the relevant section.

In this project-scoped installation, use the project-local paths listed above. When using an untouched source package elsewhere, resolve files from that package's actual root. Never assume a resource exists without checking its path.

## Integration with this thesis project

- The controlling instructions remain the project's `AGENTS.md`, approved university template, supervisor decisions, confirmed research direction, and verified evidence. C4-AWG is an analytical aid and cannot override them.
- Use this skill for Bloom-level classification and objective–method–evidence alignment. Use the existing `academic-thesis-coach` for student coaching, chapter planning, or genre/voice guidance; do not invoke both as a default bundle.
- When the task requires literature discovery or source-backed scientific claims, complete that evidence work with `codex-research`, then carry forward a compact verified evidence record for the writing/review stage.
- Use `codex-token-discipline` for code, extraction, and validation implementation. For a language-only slop-removal pass, use the existing `unslop-academic-writing` when relevant.
- Select one skill for each phase. If the task crosses phases, work sequentially and preserve only the decisions and evidence needed by the next phase.
- This installation has no runtime package, external API, database, plugin, or MCP-server dependency.

## Foundational rule

**Do not infer Bloom level from one verb.** Classify the complete research action using:
1. main verb/action;
2. object;
3. cognitive operation;
4. knowledge dimension;
5. relation, structure, or pattern;
6. evidence/method;
7. inspectable output.

A verb can occur at different Bloom levels depending on the task and context.

## Revised Bloom levels

| Level | Process | Typical action |
|---|---|---|
| C1 | Remember | Recall, name, list |
| C2 | Understand | Explain, summarize, interpret meaning |
| C3 | Apply | Execute/apply an established method or procedure |
| C4 | Analyze | Decompose, differentiate, organize, attribute patterns/assumptions |
| C5 | Evaluate | Judge, validate, justify against explicit criteria |
| C6 | Create | Design, formulate, construct a new coherent model/method/product |

Do not promote an action to a higher level to make it sound more sophisticated. If the actual work applies a known method, C3 may be correct. If it judges against criteria, C5 may be correct. If it creates a new coherent design, C6 may be correct.

## C4 sub-processes

Use the Revised Bloom sub-processes:

### C4.1 Differentiating
Separate relevant from irrelevant, or distinguish components/conditions using explicit characteristics.
- Ask: what is separated or distinguished, and by what evidence?
- Inspectable outputs: criteria, categories, segments, distinguishing features, or separated components.

### C4.2 Organizing
Determine how elements form a coherent structure or relationship.
- Ask: what elements are related, and what structure is revealed?
- Inspectable outputs: relationship map, matrix, diagram, hierarchy, system structure, or organized comparison.

### C4.3 Attributing
Identify underlying assumptions, purposes, perspectives, or plausible sources/mechanisms supported by evidence.
- Ask: what basis or plausible mechanism is inferred, and how strong is the evidence?
- Inspectable outputs: assumption analysis, evidence-based attribution, or a qualified mechanism explanation.
- Do not infer causality from correlation alone. Use qualified wording such as *indicates*, *is consistent with*, *may be associated with*, or *suggests a possible contribution* when causal evidence is absent.

Do not equate these revised sub-processes mechanically with the original Bloom subcategories.

## C4 acceptance test

For a sentence to be accepted as C4, identify all five:
1. **Object:** the thing being analyzed.
2. **Operation:** how it is decomposed, differentiated, organized, or attributed.
3. **Relation/structure:** the pattern or connection being examined.
4. **Evidence/method:** the data, theory, procedure, or source that supports the analysis.
5. **Output:** an inspectable analytical result.

If one or more are missing:
- classify it as "C4 not demonstrated" or "C4 tentative";
- state what is missing;
- revise only if enough information exists;
- otherwise ask one focused question or mark an explicit placeholder.

## Academic integrity and anti-slop policy

- Never invent data, variables, laws, assumptions, citations, results, ground truth, experiments, or novelty.
- Separate source facts, author interpretation, AI inference, hypothesis, and unknowns.
- Do not claim causality from correlation, feature importance, or residual correlation alone.
- Do not call a method novel without a prior-art check.
- Do not use *menganalisis*, *mengembangkan*, *memvalidasi*, or *mengoptimalkan* as decorative verbs.
- Do not turn "apply/implement" into "develop" unless a new coherent method/model is actually designed.
- Do not turn metric computation into "analysis" unless the components, relationships, or patterns are interpreted.
- Do not call performance evaluation C4 when it is actually C5 judgment against criteria.
- Avoid generic academic openers, padded transitions, repetitive summaries, stacked verbs, unsupported intensifiers, and empty claims.
- Preserve the user's meaning and voice. Do not expand scope without permission.
- For a proposal, use prospective language and do not report expected results as completed results.
- For a completed article, distinguish measured results from interpretation and limitations.

## Objective-method-evidence alignment

For every research objective, build this chain:

`Objective/action -> Object -> Data/evidence -> Method/operation -> Analytical output -> Section where answered`

Flag:
- objective with no method;
- method with no linked objective;
- evidence unavailable for the claimed analysis;
- output not observable or reproducible;
- objective that claims C4 while method only performs C3;
- objective that claims causal attribution without a causal design;
- evaluation/validation (C5) mislabelled as C4;
- design/development (C6) mislabelled as C4.

## Workflow

1. **Determine document type:** article, proposal, thesis, report, or other.
2. **Determine task:** draft, revise, sentence review, objective alignment, or whole-section audit.
3. **Extract actual work:** identify the research action before selecting a verb.
4. **Identify knowledge dimension:** factual, conceptual, procedural, or metacognitive, where useful.
5. **Classify:** choose C1–C6 or mixed/uncertain based on the operation.
6. **Check C4:** select differentiating, organizing, attributing, or combination only if demonstrated.
7. **Check evidence and method:** ensure the work can actually support the sentence.
8. **Revise:** make the object and analytical operation specific; do not add unsupported claims.
9. **Report uncertainty:** list unknowns, assumptions, and missing evidence.
10. **Keep output proportional:** use a compact table for batch audits; do not reproduce the entire vocabulary reference in every response.

## Standard response format for sentence review

- **Kalimat asli:**
- **Fungsi kalimat:**
- **Verba utama dan objek:**
- **Level Bloom:** C1–C6 / campuran / belum dapat ditentukan
- **Subproses C4:** C4.1 / C4.2 / C4.3 / kombinasi / tidak berlaku
- **Confidence:** high / medium / low
- **Alasan klasifikasi:**
- **Relasi/struktur yang diperiksa:**
- **Evidence dan metode yang dibutuhkan:**
- **Keluaran yang dapat diperiksa:**
- **Risiko klaim/asumsi:**
- **Revisi yang disarankan:**
- **Informasi yang belum diketahui:**

For multiple sentences, use a table and expand only ambiguous or high-risk cases.

## Whole-document review priorities

For an academic article or proposal, prioritize:
1. problem statement and research questions;
2. research objectives and hypotheses;
3. literature synthesis and research gap;
4. methodology-to-objective alignment;
5. analysis plan and expected outputs;
6. claims in discussion/conclusion (for completed articles);
7. terminology consistency and citation traceability.

Do not label every paragraph with Bloom codes. Use Bloom analysis where it improves clarity, methodological alignment, or cognitive-level accuracy.

## Document-specific application

### Research proposal
- Use prospective language for planned activities.
- Ensure each objective maps to a planned procedure, data source, and expected inspectable output.
- Keep unconfirmed variables, datasets, models, equations, thresholds, and validation plans explicitly tentative.
- Do not write expected findings as if they have already occurred.
- Use C4 to state analytical work only when the proposed method can actually perform that analysis.

### Research article
- Describe only work actually performed and results actually observed.
- Check that an analytical claim in Results/Discussion is supported by the performed analysis, dataset, and cited evidence.
- Separate measured result, interpretation, comparison with literature, and limitation.
- Do not retrofit an objective or use a higher Bloom verb after the fact to exaggerate the work.

## Editorial C4 rubric

Score each item 0–2:
- object clarity;
- analytical operation;
- relation/structure;
- evidence/method;
- inspectable output.

Interpretation: 0–3 not clearly C4; 4–6 tentative/needs specificity; 7–8 sufficiently clear; 9–10 strong and traceable.

This is an internal editorial rubric, not a validated psychometric instrument or official Bloom assessment scale.

## Cross-platform behavior

- In Codex, use this as the `c4-academic-writing` skill and load the reference only when relevant.
- In ChatGPT, when the skill is not natively available, attach the reference/policy to a Project or include the short operating instruction from `04_CHATGPT/CHATGPT_PROJECT_INSTRUCTIONS.md`.
- Never claim that a skill or plugin was invoked if it is not actually available in the current environment.
