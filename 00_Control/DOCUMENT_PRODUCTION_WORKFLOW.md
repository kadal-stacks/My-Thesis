# Document Production Workflow

**Status:** Design baseline; implementation not started  
**Updated:** 2026-11-30  
**Owner:** Researcher / solo builder  
**Primary platform:** Windows 11 + Microsoft Word  
**Related:** `ARCHITECTURE.md`, `QUALITY_GATES.md`, `C4_AWG_INTEGRATION_STATUS.md`

## 1. Purpose

Define a reliable, repeatable way to produce and revise thesis DOCX files from the official university template. The system must support:

- Template-preserving document generation.
- Paragraphs and heading styles.
- Tables, figures, captions, and equations.
- Automatic numbering and cross-references.
- Table of contents, list of figures, and list of tables.
- Word field updates after structural changes.
- Several controlled rounds of academic and editorial recalibration.
- Traceable, reversible edits without repeatedly searching and rewriting the whole document through GUI actions.

This document specifies the intended workflow. It does not claim that these capabilities are already implemented.

## 2. Verified current baseline

The current CLI has a `docx-export` command in `tools/literature_pipeline/scripts/thesis_copilot.py`.

The current `export_docx()` implementation:

1. Reads the selected draft and evidence records from SQLite.
2. Builds basic Word paragraph XML fragments using `word_p()`.
3. Opens the official template as a ZIP package.
4. Inserts generated paragraphs into `word/document.xml` before the final section properties.
5. Writes a new output file and refuses to overwrite the template or an existing output.
6. Uses citation placeholders because the final institutional citation style is not yet established.

This is a useful conservative prototype, not a general DOCX authoring engine. The implementation currently appends text and headings; it does not yet provide a complete object model for figures, tables, native equations, caption numbering, bookmarks, dynamic cross-references, or comprehensive field refresh.

The repository already contains `03_Proposal/Template Tugas Akhir UI.docx`. Its style inventory, numbering definitions, section rules, captions, headers/footers, and citation conventions still need a deliberate audit before the template is treated as a frozen rendering contract.

## 3. Design principles

1. **Template is the formatting source of truth.** Reuse its style definitions, section settings, numbering, margins, headers, footers, and caption conventions. Do not approximate them from screenshots.
2. **Structured content before rendering.** The reasoning layer returns a document specification or targeted edit plan, not instructions to click and type through Word.
3. **Stable identity before cross-reference.** Every generated figure, table, equation, heading anchor, and citation target receives a stable internal ID.
4. **Fields, not hardcoded numbers.** Caption numbers and cross-reference numbers must be dynamic Word fields or native Word cross-reference objects.
5. **Patch narrowly.** Change only approved blocks. Do not regenerate the entire document for a local revision.
6. **Preserve package parts.** Images, relationships, numbering, styles, bookmarks, equations, comments, footnotes, and other OOXML parts must not be discarded by a simplistic round-trip.
7. **Human approval remains authoritative.** A model may recommend revisions; the researcher approves substantive claims, methods, and final layout.

## 4. Proposed component boundary

Keep document production separate from the literature pipeline:

```text
tools/
  literature_pipeline/       # source, metadata, page text, evidence, retrieval
  document_engine/            # proposed; DOCX inspection, render, patch, verify
    inspect_template.py
    build_document.py
    apply_patch.py
    update_fields.py
    verify_docx.py
    models/
    tests/
```

The directory name is provisional. Do not create it until the template audit and a small proof of concept have been approved.

### 4.1 Semantic document specification

The document engine should consume a validated structured representation. A future JSON/Python contract should support at least:

- `document_id`, `template_id`, `template_sha256`, `schema_version`.
- `block_id` for each paragraph, heading, table, figure, equation, caption, and reference.
- `kind`, `style_id`, `content`, `position`, and optional `source_evidence_ids`.
- Object-specific data: image path and alt text; table cells and table style; equation source/representation; caption label; cross-reference target ID.
- Edit operations with `target_block_id`, expected original hash/text, operation, replacement payload, and rationale.

A missing or ambiguous target must stop the patch. The engine must not guess a paragraph based on a short phrase that may occur more than once.

## 5. Rendering and editing strategy

Use a hybrid approach, selected per operation rather than forcing one library to do everything.

| Component | Intended responsibility | Status |
|---|---|---|
| `python-docx` | Convenient inspection and ordinary paragraph/table/style operations | Candidate; not in current dependencies |
| `lxml` / direct OOXML | Precise XML work for fields, bookmarks, relationships, and unsupported structures | Candidate; not in current dependencies |
| `pywin32` + Word COM | Word-native operations, fields, cross-reference insertion, repagination, and visual review on Windows | Candidate; requires installed desktop Word |
| Microsoft Word GUI | Final human visual inspection and exceptional interactive actions | Existing application; not the default editing mechanism |

Do not add all packages to `pyproject.toml` before a compatibility prototype. Test them against a copy of the actual UI template and preserve a hash of the original.

The engine should support two modes:
- **File mode (default):** process a named input DOCX and write a new versioned output.
- **Word session mode (optional):** attach to or open a named document through COM when Word-native interaction is necessary. Never assume that the active window contains the intended document.

## 6. Styles and formatting

The shortcut `Ctrl+Shift+Alt+S` opens Word's Styles pane. It is useful for manual inspection and diagnosis, but it is not the automation contract.

The engine should inspect the template's style IDs and relationships, then apply those styles by ID/name through OOXML or Word's Styles/Paragraph objects. Avoid formatting each paragraph by repeatedly changing font, spacing, indentation, and alignment manually.

Required template audit:
- Normal/body, Title, Subtitle, Heading 1–n, caption, bibliography, equation, and table styles.
- Font family/size, bold/italic, color, line spacing, before/after spacing, first-line/hanging indent.
- Page size, margins, section breaks, page numbering, headers/footers.
- Multilevel numbering and heading-numbering linkage.
- Existing caption labels and numbering conventions.
- Table styles, image wrapping/alignment, and equation alignment.
- TOC/TOF/LOT styles and their field definitions.

No style values should be invented before this audit.

## 7. Captions, numbering, and cross-references

Captions must be represented as objects, not static strings.

### 7.1 Figures, tables, and equations

Each object has a stable internal ID such as `fig-<uuid>`, `tbl-<uuid>`, or `eq-<uuid>`. Rendering creates:
- The actual image, table, or editable equation.
- A caption paragraph using the template's caption style and approved label.
- A dynamic sequence field for the number (for example, Word's `SEQ` field).
- A bookmark or equivalent stable target for references.
- Metadata that maps the stable object ID to its document location.

Do not assume chapter-based numbering (for example, Figure 2.3) versus continuous numbering. This is an institutional-template decision and remains open until audited.

### 7.2 Cross-references

A cross-reference must point to the target object/heading and remain valid when an earlier object is inserted, removed, or moved.

Preferred implementation order:
1. Use Word's native cross-reference insertion API when operating through Word COM.
2. Where Word COM is unavailable, create valid OOXML field structures and bookmarks, then verify them in Word.
3. Never replace dynamic references with hardcoded visible numbers as a shortcut.

Use `REF` fields/bookmarks or Word's `Range.InsertCrossReference` for supported target types. The reference contract must state whether the visible result is the full label and number, number only, page number, or caption text.

### 7.3 Insertion/reordering transaction

When a figure, table, or equation is added, deleted, or moved:
1. Apply the structural patch to a working copy.
2. Create/update its caption, sequence field, and bookmark.
3. Validate all reference targets.
4. Update fields and tables of contents/lists.
5. Repaginate and save a new version.
6. Check unresolved references, duplicate bookmarks, stale numbers, and layout.

## 8. Word field refresh

The user's manual fallback is `Ctrl+A`, then `F9`. This is useful for a quick field refresh, but the automation must not depend on simulated keystrokes as its sole mechanism.

Important distinction: Microsoft documents `Document.Fields` / `Fields.Update` as updating fields in the document's main story. Headers, footers, text frames, footnotes, and other stories should be handled deliberately through `Document.StoryRanges` and each available `NextStoryRange`. Tables of contents and lists of figures/tables should receive their appropriate update operation as well.

A proposed Word COM refresh pass:

1. Save a working copy.
2. Repaginate the document.
3. Update fields in the main story.
4. Iterate all available story ranges and update each range's fields.
5. Update every TOC and table/list of figures as applicable.
6. Repaginate again; save.
7. Inspect returned field/update errors and unresolved references.
8. Reopen the saved output or inspect it in Word before marking the operation complete.

Do not claim that all fields were refreshed unless the relevant story ranges and TOC/TOF objects were actually processed. If Word is not installed or COM fails, report a partial refresh rather than simulating success.

## 9. Equations

Equations should remain editable as native Word equations (OMML) when feasible. A raster image is not an acceptable default replacement for a mathematical expression.

The proof of concept must test:
- Equation insertion and alignment.
- Inline versus display equations.
- Numbering and caption/label conventions.
- Cross-references to equations.
- Greek symbols, subscripts/superscripts, fractions, matrices, and multiline expressions.
- Font/rendering behavior when reopened in Microsoft Word.

The equation representation contract is still open. Do not choose LaTeX-to-OMML or Word COM `OMaths` as a final path until a test document is inspected.

## 10. Iterative academic recalibration

Recalibration should be an issue-driven review loop, not repeated whole-document rewrites.

```text
Draft N
  -> structural and evidence inspection
  -> academic review
  -> prose/flow review
  -> issue ledger with stable IDs and severity
  -> targeted edit plan
  -> apply only approved patches
  -> rerun affected checks
  -> Draft N+1
  -> human acceptance or further revision
```

Review dimensions:
- Research question, objectives, hypotheses, and scope.
- Objective–method–data–analysis–output alignment.
- Evidence coverage, citation traceability, unsupported claims, and uncertainty.
- Argument structure, paragraph function, transitions, and repetition.
- Terminology and discipline-appropriate academic diction.
- Readability, sentence rhythm, and author voice.
- Compliance with official university guidance and the actual template.
- Captions, equations, tables, numbering, fields, references, and pagination.

Every issue should contain a stable issue ID, target block ID, severity, criterion, evidence, proposed action, and resolution status. Approved paragraphs/sections may be marked locked. A later pass must not silently rewrite them.

C4-AWG governs analytical depth; it must not force C4 vocabulary into every sentence. Natural academic phrasing and discipline convention remain separate editorial concerns.

## 11. Acceptance gates

A generated or revised DOCX is eligible for researcher review only when:

- The official template remains unchanged.
- The output opens as a valid DOCX package in Word.
- All required styles and section properties are preserved.
- Every inserted object has a stable internal ID.
- Captions and numbering follow the confirmed institutional convention.
- Cross-references resolve to the intended targets.
- No placeholder citation or unresolved evidence marker remains in a claimed-final export.
- Fields, TOC, and lists were refreshed using a recorded method.
- The document passes text/structure comparison against the intended patch.
- A visual inspection checks pagination, tables, images, equations, headers/footers, and page numbers.
- The output is versioned and a change log exists.

Automated checks do not replace human visual or academic review.

## 12. Dependencies and non-goals

No new dependency is approved by this design document. Candidate packages are `python-docx`, `lxml`, and `pywin32`; actual choices depend on a template-preservation prototype.

The engine is not intended to:
- Rewrite a complete thesis on every iteration.
- Invent formatting rules absent from the university guide/template.
- Convert editable equations into screenshots by default.
- silently alter citations or bibliography style.
- use mouse/keyboard automation for routine text and style changes.
- declare academic acceptance based only on a script score.

## 13. External technical references

- Microsoft Word `Document.Fields`: https://learn.microsoft.com/en-us/office/vba/api/word.document.fields
- Microsoft Word `Fields.Update`: https://learn.microsoft.com/en-us/office/vba/api/word.fields.update
- Microsoft Word `Document.StoryRanges`: https://learn.microsoft.com/en-us/office/vba/api/word.document.storyranges
- Microsoft Word `Range.InsertCrossReference`: https://learn.microsoft.com/en-us/office/vba/api/word.range.insertcrossreference
- Microsoft Word `Document.Styles`: https://learn.microsoft.com/en-us/office/vba/api/word.document.styles
- Microsoft Word `TableOfContents.Update`: https://learn.microsoft.com/en-us/office/vba/api/word.tableofcontents.update


## 14. Operational safeguards from the 2026-11-30 proposal-revision session

A transcript review of a real proposal-editing attempt exposed several failure modes that should be guarded against in future document-engine work. See `PROPOSAL_DOCX_REVISION_AUDIT_2026-11-30.md` for the session-specific record.

### 14.1 Preserve paragraph-level content

Do not use a paragraph-clear-and-reinsert helper as a default text-editing operation when template fidelity matters. Clearing a paragraph and adding one new run can remove inline run formatting, hyperlinks, fields, bookmarks, and other run-level structures. Prefer stable block IDs and targeted run-aware edits. If an entire paragraph is intentionally replaced, explicitly restore every required inline object and formatting feature, then validate the resulting OOXML.

### 14.2 Do not use global vocabulary substitutions as academic editing

Global replacement is unsafe for context-sensitive terminology. A replacement such as `objective` → `fungsi objektif` can damage prose when the term does not refer to an optimization objective. Use a contextual issue ledger with paragraph target, source phrase, intended meaning, proposed wording, and review status. Search results are a way to locate candidates, not evidence that every candidate should be changed.

### 14.3 Treat numbering as structured state

Do not mix Word list-numbering definitions with manually typed number prefixes. Inspect `w:numPr`, abstract numbering definitions, paragraph styles, and literal text before editing. Check list restart/continuation behavior at each section boundary and verify rendered numbering after fields are updated.

### 14.4 Validate equations independently

A count of equations or a report that Word's equation editor was used is not enough. Inspect the actual OMML objects, the sequence/number fields, the caption or bookmark targets, and the displayed references. Equation source, rendered appearance, numbering, and cross-reference target are separate acceptance checks.

### 14.5 Make the final Word pass deliberate

`Ctrl+Shift+Alt+S` is for opening the Styles pane, not cross-reference synchronization. A `Ctrl+A` + `F9` pass is a useful manual fallback, but it is not by itself an end-to-end validation. After all structural changes, refresh the appropriate document stories and TOC/figure/table lists, repaginate, save a new version, reopen it, and inspect the rendered output. If Word becomes unresponsive, stop GUI retries and recover from the last saved copy before continuing.

### 14.6 Make document edits transactional

Every edit pass should have:
- A known input file and hash.
- A separate versioned output path.
- An explicit list of target blocks and expected changes.
- Pre/post structural checks.
- A rollback point.
- A rendered visual check before acceptance.

Never overwrite the user's original document as part of an experimental or partially validated pass.
