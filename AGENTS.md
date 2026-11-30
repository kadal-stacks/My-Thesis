# RTK command-output guidance

Before using terminal commands in this repository, read `RTK.md` and follow its output-handling guidance. The file is a reference, not an assumed automatic include.

<!-- BEGIN MANAGED: THESIS-COPILOT-RULES -->
# Thesis Copilot Project Rules

## Mission

Support the preparation of a defensible thesis proposal, working incrementally through Bab I, Bab II, and Bab III. Follow the user's university template, supervisor guidance, and approved research direction. Do not invent a research topic, method, result, or institutional requirement.

## Source of Truth

Use this priority:
1. University or department thesis guidelines and templates.
2. Explicit supervisor instructions and user decisions.
3. The current approved outline and project notes.
4. The user's curated literature corpus.
5. External research, only when needed or requested.

If sources conflict, identify the conflict. Do not silently reconcile them.

## Literature Corpus

- The project contains a curated corpus of approximately 38 PDF papers. Do not load or summarize the entire corpus for every task.
- Build and reuse a compact source register. Useful fields: filename, title, authors, year, journal/conference, DOI, topic, abstract, relevance, eligibility, and extraction status.
- Search metadata and abstracts first. Read full text only for sources selected for the current research question.
- Inspect methods, results, limitations, and relevant figures when the claim requires them.
- Keep source identity and page numbers attached to extracted evidence.
- Do not trust filenames as bibliographic metadata.

## Publication Recency

The intended publication window is five years. The cutoff in the current working research context was 2026-11-26; confirm the intended rolling/calendar-year rule again before starting a new literature search. Older foundational or seminal sources may be proposed as explicit exceptions, not silently mixed into the recent-literature set.

## Evidence and Citation Integrity

- Never fabricate authors, titles, publication years, journal names, DOI, URLs, page numbers, quotations, or findings.
- Every substantive scientific claim must be traceable to a real source.
- Distinguish source findings, the author's interpretation, and unresolved uncertainty.
- Do not present an abstract as evidence for detailed experimental procedures or results that require the full paper.
- Maintain a compact claim-to-source record for important statements.
- Prefer accurate paraphrase over long quotations.
- Flag missing bibliographic information instead of guessing.

## Chapter-by-Chapter Workflow

Work only on the chapter or subsection currently requested.

For each writing task:
1. Identify the section's purpose and required output.
2. Review only relevant project notes and selected literature.
3. Build a concise argument outline.
4. Map important claims to sources and page references.
5. Draft the requested section.
6. Review logic, transitions, repetition, terminology, and citation coverage.
7. Report unresolved evidence gaps separately.

Do not draft all three chapters in one pass unless explicitly requested.

## Academic Writing Quality

- Avoid generic openings, filler, redundant explanations, unsupported claims, artificial research gaps, and inflated conclusions.
- Make every paragraph perform a clear argumentative function.
- Explain why a cited finding matters to this research rather than merely listing studies.
- Preserve technical precision without turning the proposal into a textbook.
- Do not disguise uncertainty with confident language.
- Consult `00_Control/THESIS_STYLE_PROFILE.md` when it exists. Treat it as a limited, advisory sample of observed thesis-genre and template conventions, not a universal Indonesian thesis standard or a profile of the researcher's personal voice.
- Follow the university/department guide, official template, supervisor decisions, and explicit user decisions over the style profile.
- Do not imitate passages or infer personal voice from third-party thesis examples. Personal voice calibration requires 1–3 pages explicitly identified by the user as their unassisted writing.
- Keep taxonomy invisible in ordinary prose where natural. C4 governs analytical depth; it does not require using the word "menganalisis" or taxonomy sub-process labels in every sentence.

## Academic Skill Routing

- Use `academic-thesis-coach` for thesis planning, research-question/objective development, and thesis-structure coaching.
- Use `c4-academic-writing` for Revised Bloom C1–C6 classification and C4/objective–method–evidence alignment.
- Use `codex-research` for literature discovery and research evidence tasks.
- Use `citation-verification` for source and citation verification.
- Use `codex-token-discipline` for code, local extraction, and implementation tasks.
- Use `unslop-academic-writing` only for final prose cleanup after the content is stable.
- These are phase-specific routes, not a requirement to load every skill on every prompt. If a user-level skill is not discovered in the current Codex session, report that and continue with available project rules instead of pretending it ran.

## Physics and Quantitative Work

- Check dimensional consistency, symbols, units, assumptions, and boundary conditions.
- Distinguish theoretical models, measured values, estimates, and proposed procedures.
- Do not invent expected results or measurement accuracy.
- For experimental methods, align objectives, variables, instruments, procedures, calibration, uncertainty analysis, and data processing.

## Word and Document Handling

- Preserve the original template, styles, numbering, captions, and citation conventions.
- Work on a copy when making substantial document changes.
- Do not rewrite an entire DOCX to fix one section.
- Use heading styles and structured numbering rather than visual formatting alone.
- Do not overwrite source PDFs or original documents.
- Never claim that Word fields, references, tables of contents, or pagination were updated unless actually done.
- Prefer deterministic file/OOXML/Word Object Model operations over repeated GUI search, selection, deletion, and retyping for routine edits.
- Treat dynamic captions, numbering, bookmarks, and cross-references as structured Word objects/fields; do not hardcode visible numbers as a substitute.
- Use `Ctrl+A` + `F9` only as a manual fallback. A complete automated refresh must account for Word story ranges and TOC/figure/table lists and must record what was actually updated.
- `Ctrl+Shift+Alt+S` opens Word's Styles pane for inspection; automated formatting should apply styles defined by the approved template.
- Recalibration passes must produce an issue ledger and targeted patches. Do not silently rewrite approved blocks or the whole document on every pass.
- Until the document engine is implemented and verified, `docx-export` remains a basic append-only draft exporter, not a complete thesis authoring/formatting engine.

## Token-Efficient Research Workflow

- Do not feed all PDFs into the model at once.
- Prefer local metadata extraction, keyword search, page selection, and batch processing before model analysis.
- Reuse previously extracted evidence and bibliographic records.
- Keep evidence summaries compact but include source filename and page.
- Do not reread a source unless the current claim requires additional evidence.
- Use one relevant skill at a time. Token Report is for explicit usage analysis, not routine writing.
- For a long session, maintain a concise project checkpoint containing the current chapter, decisions, sources reviewed, gaps, and next action.
- Local hooks and scripts may retrieve project context without a model call, but any text injected into Codex still consumes model context; cap it to the relevant decision/evidence slice.

## Academic Integrity

- The researcher remains the final authority for research direction, methodology, interpretation, and the final submitted document.
- A skill, knowledge graph, or AI-generated review is advisory; it does not make a source verified or a claim academically valid.
- Keep PDFs, full extracted text, local databases, indexes, evidence exports, and thesis drafts local unless the user explicitly authorizes external transfer.
<!-- END MANAGED: THESIS-COPILOT-RULES -->
