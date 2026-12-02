# Proposal Revision Guardrails

**Project:** AWS air-temperature research proposal  
**Created:** 2026-12-02  
**Status:** Working writing contract for the next proposal-revision sessions

## 1. Revision objective

Revise the latest proposal without replacing its identity, structure, argument, or authorial voice by default. The task is controlled refinement, not wholesale rewriting.

Priority:
1. Preserve the latest proposal's research direction, section structure, defensible claims, and established terminology.
2. Correct factual, methodological, logical, and citation problems.
3. Strengthen the central methodological contribution: **a classification model in which physics-based rules are integrated into the loss function**, rather than presented only as input features, preprocessing, post-processing, or background rationale.
4. Improve clarity and academic precision with the smallest effective edit.
5. Expand or restructure only when evidence or argument logic requires it, and explain why.

Never silently replace the latest proposal with a newly imagined framing. Before a substantial rewrite, identify what is preserved, changed, and why.

## 2. Research framing: preserve the intended contribution

The user's intended contribution is:
- The study involves a **classification model**.
- **Physics-based rules are integrated into the model's loss function** as part of the learning objective.
- The physical rules should influence model training through a defined loss component or penalty/constraint term; they are not merely descriptive context or extra input variables.
- This integration should be visible in the problem framing, research gap, objectives, conceptual framework, and methodology.

Do not dilute this into a generic "physics-informed model" claim. Do not silently reframe it as a PINN, regression/soft-sensing task, anomaly detector, or residual-only monitoring system. Exact class labels, target variable, physical rules, mathematical formulation, weighting strategy, and evaluation protocol must come from the latest proposal and user-confirmed decisions. If absent or inconsistent, flag them; do not invent them.

When discussing the loss:
- Distinguish ordinary classification/data loss from the physics-based penalty/constraint component.
- State the physical relationship or rule, variables, assumptions, valid range, and violation measure only when supported.
- Do not claim a rule guarantees physical validity or improves accuracy without a defined test.
- Do not introduce equations, thresholds, labels, or hyperparameters from general knowledge as if selected by the researcher.
- Treat the relative contribution/weight of the physics-based term as a methodological decision requiring justification and evaluation.

## 3. Controlled editing protocol

For each requested subsection:
1. Read the exact latest source text before editing.
2. Identify its argumentative function and what is already working.
3. Make a minimal-change revision first.
4. Preserve paragraph order and transitions unless they create a real logical problem.
5. Mark substantive additions, removals, and reframings in a short change note.
6. Keep unsupported or unresolved claims visible as questions/flags rather than filling them with plausible prose.
7. Never revise the whole proposal when only one section is requested.

Keep separate: source finding; researcher interpretation; proposed design; hypothesis/expectation.

## 4. Diction and terminology policy

Use formal, standard Indonesian academic language without ornate or bureaucratic phrasing. Prefer precise, familiar words and short-to-medium sentences.

| Intended meaning | Preferred wording | Usage note |
|---|---|---|
| Physics-based rules | aturan berbasis fisika (physics-based rules) | Define once, then use consistently. |
| Loss function | fungsi loss / fungsi kerugian (loss function) | Choose one main form after first definition. |
| Classification model | model klasifikasi | Do not drift into "model prediksi" if the task is classification. |
| Physical constraint | batasan fisik / kendala fisik | Use only when the meaning is precise. |
| Residual | residu | Define sign and calculation if used. Do not call every residual an error. |
| Measurement error | kesalahan pengukuran | Keep distinct from residual, anomaly, and sensor fault. |
| Uncertainty | ketidakpastian | Identify its source where possible. |
| Limitation | keterbatasan | Standard Indonesian; do not mechanically ban every word beginning with "keter-". |
| Review/check | pemeriksaan / penelaahan / verifikasi | Choose by action; avoid generic use of "audit". |
| Fault | gangguan / kerusakan sensor | Use only with a defensible fault definition or ground truth. |

Avoid:
- Repetitive or awkward prefix constructions, especially stacked forms beginning with "keter-", when a direct noun or verb is clearer. This is a style constraint, not a ban on standard words such as "keterbatasan".
- Using "kendala" as a vague catch-all for research gap, limitation, error, and methodological issue.
- Using "galat" as a decorative synonym for every discrepancy. Prefer "kesalahan pengukuran" for measurement error and "residu" for model-observation difference, according to the actual definition.
- Using "audit" where "pemeriksaan", "penelaahan", or "verifikasi" is more natural.
- Inflated verbs such as "mengoptimalkan", "membuktikan", "menjamin", or "mengatasi seluruh" unless the method and evidence support them.
- Generic AI phrases such as "di era perkembangan teknologi yang pesat", "menjadi sangat penting", or "memberikan kontribusi signifikan" without specific justification.
- Unnecessary English jargon where a standard Indonesian term is clear. Retain established technical terms where translation would reduce precision.

## 5. Revised Bloom taxonomy as a claim-strength control

Use revised Bloom taxonomy to align objectives, methods, and conclusions. It is a calibration tool, not a requirement to force every level into the proposal.

| Level | Cognitive action | Suitable verbs | Guardrail |
|---|---|---|---|
| C1 Remember | Recall/identify | mengidentifikasi, menyebutkan | Usually too low as the main contribution unless inventory is the task. |
| C2 Understand | Explain/classify | menjelaskan, menguraikan, mengklasifikasikan | Use for explanation or taxonomy, not a developed method. |
| C3 Apply | Implement/use | menerapkan, menggunakan, mengimplementasikan | State procedure and context. |
| C4 Analyze | Examine relationships | menganalisis, membandingkan | Specify what is analyzed and on what basis. |
| C5 Evaluate | Judge against criteria | mengevaluasi, menilai, menguji | Define criteria, metrics, baselines, and validation design. |
| C6 Create | Design/develop | merancang, mengembangkan, menyusun | Use when the research actually produces a model, method, framework, or system. |

Rules:
- Objectives must match work actually performed and evidence the method can produce.
- "Mengembangkan" or "merancang" may suit the model contribution; "mengevaluasi" must name the evaluation basis.
- Do not use "membuktikan" as a substitute for testing or evaluating.
- Do not claim C6 novelty merely because an existing algorithm is applied to a new dataset.
- Align each objective with at least one method step and measurable output.
- Align conclusions with the highest level actually demonstrated, not the strongest verb in the objectives.

## 6. Claim and evidence discipline

- Do not strengthen a scientific claim beyond its source.
- Important claims should map to a Zotero reference and, where relevant, a page-specific evidence record.
- Do not fabricate citations, authors, dates, DOI, page numbers, results, or equations.
- A paper's presence in the curated collection does not prove it supports a sentence.
- Keep evidence verification status explicit. Extracted candidates remain unverified until checked against the original source.
- Preserve conflicting evidence and publication-date discrepancies.
- A result from another domain (e.g. HVAC/industrial process) may support a transferable concept, but is not direct AWS validation unless evidence establishes that.

## 7. Methodological consistency checks

Before approving a revised section, check:
- Classification target and class definitions are explicit and consistent.
- Physical rules are stated in an operationalizable form.
- Physics-based loss is distinguished from data/classification loss.
- Variables used by the physical term are independently available and do not leak target or label.
- Rule assumptions and validity domain are acknowledged.
- Loss formulation can be evaluated, ablated, or compared with a baseline where appropriate.
- Metrics match the classification task and class balance.
- A residual is not automatically equated with a confirmed sensor fault.
- Claims do not exceed available data, labels, instrumentation, or validation.

## 8. New-session checklist

1. Load this document.
2. Load the latest user-approved proposal, not an old generated draft.
3. Load current outline and supervisor/institutional requirements.
4. Confirm the subsection and requested scope.
5. Preserve wording and argument that do not need changing.
6. Use relevant verified evidence and Zotero references only.
7. End with a concise change log and unresolved questions.

**Default instruction:** improve the proposal without taking it away from its author. Precision first; minimal effective change; no invented method details.


## 9. Relationship to the existing thesis style profile

This document is a task-specific revision contract, not a replacement for THESIS_STYLE_PROFILE.md or the C4 Academic Writing Governance materials. Use them together:
- THESIS_STYLE_PROFILE.md describes genre conventions and the current limits of the available author-voice evidence.
- C4 Academic Writing Governance provides the deeper academic-analysis vocabulary and review process.
- This document locks the user's current preferences, central methodological emphasis, diction cautions, and minimal-change rule for the proposal fast-track.

If a generic style recommendation conflicts with the latest proposal's established voice or an explicit user instruction, preserve the user's voice unless doing so creates a factual, grammatical, or academic-integrity problem. Do not claim to have modeled the user's personal voice from genre samples alone.
