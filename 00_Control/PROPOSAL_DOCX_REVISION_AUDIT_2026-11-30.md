# Proposal DOCX Revision Audit — 2026-11-30

**Project:** Thesis Copilot  
**Scope:** Review of the Codex session transcript for the proposed revision of the user's S1 thesis proposal.  
**Evidence source:** User-provided session export `Pasted text(20261130-022422).txt`.  
**Status:** <strong>Intermediate working copy; not ready to replace the original or submit.</strong>

## 1. What this audit does—and does not—establish

This note records what the session transcript shows about the editing process. The attached source was a session transcript containing commands, tool output, and UI observations—not the actual revised DOCX. Therefore, this audit does not independently verify the saved DOCX package, its final appearance, or the correctness of its academic content.

The session's saved working copy and the open Word buffer must be treated as separate states. The transcript says the saved copy was 32 pages. A stray `25` appeared in the open buffer during a later navigation attempt; the session explicitly says that change was unsaved. The original proposal was not replaced.

## 2. Requested revision scope

The session was instructed to:
- Preserve the approved UI thesis template and its styles, tables, images, equations, citations, headers, and references.
- Incorporate material from the existing Bab I–III draft.
- Keep Bab II focused on relevant prior research rather than turning it into a basic-theory chapter.
- Use natural academic Indonesian with analytical depth, while avoiding inflated diction and the terms the user specifically rejected.
- Observe the language and diction of the two supplied thesis examples without copying their structure or prose.
- Apply an IMRaD-informed structure where appropriate for a proposal.

The session used a staged copy of the approved template rather than overwriting the original file.

## 3. Work reported as saved

The final session handoff reports that the saved working copy contained:
- A 32-page proposal with Bab I, Bab II, and Bab III material integrated.
- Bab II organized into five study-focused subsections (2.1–2.5).
- Two tables, including a prior-research comparison table and a data/method decision table.
- Ten manually supplied bibliography entries.
- Five equations reported as native Word equation objects.
- A refreshed table of contents and table list after a Word field-update pass.

The table of contents shown in the transcript included the revised chapter/subchapter hierarchy. The list of tables showed the two tables. The list of figures displayed “No table of figures entries found.” The transcript also states that the session did not open any source PDFs during this revision stretch. Earlier evidence-map or citation-check preparation is mentioned, but the transcript alone does not establish that every citation in the revised text was checked against the original paper.

## 4. Defects and risks identified in the transcript

### 4.1 Numbering defect — confirmed in the working-copy view

The transcript shows duplicate numbering in Bab I: list items displayed forms such as `1. 1.`, `2. 2.`, and so on. The cause described in the session was a combination of numbering carried over from the template and literal number prefixes in the inserted text. The attempted repair was not completed before the session stopped.

**Required repair:** inspect the actual paragraph numbering properties and numbering definitions in the DOCX. Decide whether numbering is controlled by Word numbering definitions or literal text, then use one mechanism consistently. Rebuild the affected list numbering and verify that each section restarts or continues exactly as intended.

### 4.2 Paragraph-run loss risk — confirmed in the editing helper

The helper shown in the transcript clears a paragraph and inserts a new plain run. This removes the paragraph's existing inline runs and can discard run-level formatting or objects such as bold/italic spans, superscript/subscript, hyperlinks, fields, and other inline structures.

**Required repair:** compare the saved DOCX against the source template and draft at the OOXML level. For targeted text edits, preserve existing runs and relationships where possible. Where full paragraph replacement is intentional, record the formatting loss as deliberate and rebuild the required structures explicitly.

### 4.3 Global terminology replacement — confirmed in the script

The script applies a sequence of broad, case-sensitive string replacements, including a global replacement of `objective` with `fungsi objektif`. This can alter unrelated contexts, terminology, or parts of longer words. It is not a reliable substitute for contextual academic editing.

**Required repair:** remove broad global replacement from the production path. Use a phrase-level issue list with target paragraph IDs, intended meaning, replacement, and reviewer status. Inspect every modified occurrence in context. Do not mechanically convert domain terms such as “objective” without checking whether the context actually means an optimization objective.

### 4.4 List/table styling and template fidelity — unverified risk

The script assigns a generic `Table Grid` style and named paragraph styles for table content. The transcript does not establish that these match the exact styles or table properties used by the approved UI template.

**Required repair:** inspect the source template's style IDs, table properties, borders, cell margins, header formatting, widths, and caption conventions. Apply the template's own styles/properties rather than assuming a generic style is equivalent.

### 4.5 Equation numbering and cross-reference state — not verified

The session reports five equations entered through Word's equation editor and one field-refresh pass. However, the transcript does not provide a final equation-by-equation validation. The generated equation-number field construction also warrants direct OOXML/Word inspection.

**Required repair:** verify that all five equations exist as editable OMML/Word equation objects, that every displayed equation has the correct number, and that each reference points to the intended equation. Inspect sequence-field instructions and results in Word; do not infer correctness from the equation count alone.

### 4.6 Figure list and visual layout — incomplete

The table of figures was empty, and no inserted figures are established by the transcript. No final PDF render or page-by-page visual inspection was completed.

**Required repair:** confirm whether figures are required. If they are, insert actual figures with template-compliant captions and dynamic numbering. If none are needed, remove or retain the empty figure list according to the official template. Render the saved DOCX to PDF and inspect every page for pagination, tables, equations, headers/footers, blank pages, and overflow.

### 4.7 Field refresh was not a final synchronization check

The transcript records one `Ctrl+A` + `F9` update before the later edits and numbering defect were resolved. The session explicitly says that no final refresh and verification took place after all edits.

Important shortcut distinction:
- `Ctrl+Shift+Alt+S` opens the Styles pane; it does not synchronize references.
- `Ctrl+A` + `F9` requests a field update in Word, but that action alone does not prove that all references are valid or that every document story/list was refreshed correctly.

**Required repair:** perform a controlled final update after structural repairs. Prefer Word COM/automation that deliberately processes story ranges, TOCs, and figure/table lists; record what was updated and any errors. Then inspect the actual references and list entries.

## 5. Session-efficiency assessment

The session used a reasonable initial strategy by building a staged copy and using scripted structure edits for bulk assembly. The inefficient part came later: repeated Word-window recovery, search/navigation attempts, and GUI interactions did not resolve the remaining numbering and equation checks. The transcript itself acknowledges that this stretch consumed interactions without meaningful progress.

Exact token or usage consumption cannot be calculated from this transcript. The defensible conclusion is qualitative: the last part of the session was not token-efficient, and it should have stopped earlier once the Word UI became unresponsive.

## 6. Recommended recovery sequence

1. **Recover, do not recreate.** Locate the last saved staged DOCX. Keep the original template and original proposal unchanged.
2. **Inspect the saved artifact.** Record its hash, page count, section count, paragraph/table counts, styles, hyperlinks, bookmarks, field codes, numbering definitions, and equation objects.
3. **Build an issue ledger.** Assign stable IDs to the duplicate numbering, any lost inline formatting, table-style mismatches, equation-numbering concerns, and citation/evidence gaps.
4. **Apply targeted repairs only.** Fix paragraph numbering, preserve or reconstruct runs, validate table styles, and correct contextual terminology. Avoid whole-document rewrites.
5. **Verify evidence independently.** Reopen the cited source PDFs for claims that need checking. Trace each substantive claim and bibliography item to source metadata and page-level evidence. Do not treat prior summaries as proof.
6. **Use one controlled Word session.** Save a versioned copy, update fields/TOCs/lists after repairs, repaginate, and record the operation. Do not repeatedly open and close Word to search for words.
7. **Render and inspect.** Export the saved version to PDF and perform a page-by-page visual review. Resolve the figure list, tables, equations, numbering, headers/footers, and pagination.
8. **Obtain researcher approval.** Only after structural, evidence, and visual checks should the working copy be considered for replacement of the original.

## 7. Repository boundary

This audit is documentation only. The revised DOCX, source PDFs, extracted literature corpus, and local Codex visualization/staging files were not uploaded to GitHub as part of this update. The user's Windows worktree was not modified. This note does not imply that the local workspace is synchronized with this documentation branch.
