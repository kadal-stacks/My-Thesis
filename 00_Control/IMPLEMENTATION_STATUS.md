# Implementation Status

**Baseline date:** 2026-11-26  
**Repository ref audited:** main, before architecture branch  
**Status vocabulary:** implemented, partial, not implemented, not verified, blocked.

This file records what was observed in the repository. PRD requirements are not evidence of implementation.

## 1. Verified Repository Inventory

| Area | Observed state | Status |
|---|---|---|
| Product requirements | PRD v1.1, 32,667 bytes | Documentation present |
| Project instructions | Root AGENTS.md with academic/evidence rules | Present |
| RTK instructions | Root RTK.md | Present |
| Token Discipline skill | codex-token-discipline/SKILL.md | Present |
| Token Report skill | codex-token-report/SKILL.md | Present |
| PDF profiling | profile_pdfs.py | Implemented |
| Page text extraction | extract_text.py | Implemented |
| Metadata candidates | enrich_metadata.py | Implemented |
| Shared PDF helpers | common.py | Implemented |
| SQLite store | No implementation found in audited tree | Not implemented |
| FTS5 retrieval | No implementation found in audited tree | Not implemented |
| Evidence store | No implementation found in audited tree | Not implemented |
| Literature matrix | No implementation found in audited tree | Not implemented |
| Integrated CLI entry point | No package entry point found in audited pyproject | Not implemented |
| Quality audit | No dedicated extraction quality auditor found | Not implemented |
| OCR | Pipeline README says OCR is not included | Not implemented |
| DOCX generation | Official UI DOCX template is tracked; generator not found | Not implemented |
| GUI/dashboard | No implementation found in audited tree | Not implemented |

## 2. Corpus and Artifact Counts Observed on GitHub

- Source PDFs under 01_Literature/source_PDFs: 38.
- Page-level JSONL files under 01_Literature/extracted/text: 38.
- Profiling manifest records: 38.
- Extraction manifest records: 38.
- Profiling manifest: 38 ok, 0 errors, 0 password-protected; all classified text_based; 0 duplicate groups reported.
- Extraction manifest: 38 successes, 0 skipped, 0 errors.
- Metadata candidate records: 38.
- The 01_Literature tree contains approximately 161 MB of tracked content, including PDFs and derived text/index artifacts.

These counts demonstrate process completion, not extraction quality or academic suitability.

## 3. Confirmed Quality Concerns

Two page-level JSONL files were opened and inspected:

1. Jiang et al. (2021), A Review on Soft Sensors for Monitoring, Control, and Optimization of Industrial Processes.pdf
   - One physical page extracted.
   - Text is an early-access notice and bibliographic front matter pointing to IEEE Xplore.
   - It does not contain the review article's substantive content.

2. New Equations for Computing Vapor Pressure and Enhancement Factor.pdf
   - Six physical pages extracted.
   - All six contain only the repeated download watermark: "Unauthenticated | Downloaded 11/22/26 07:13 AM UTC".
   - The extraction script completed, but usable scientific text was not obtained.

These are confirmed review candidates. Do not infer from the text_based profiling label that extracted text is substantively useful.

Additional observation:
- Current extraction manifests contain absolute paths such as C:\Users\Kadal\Documents\Skripsi\..., reducing portability.
- Existing output JSONL has page number and source hash but no explicit schema version, extractor version, or extraction timestamp.

## 4. Current Pipeline Behavior

Observed scripts:
- common.py: source paths, SHA-256, filename-safe stems, text classification, DOI matching, PDF opening.
- profile_pdfs.py: hashes, page count, text-character counts, low-text pages, image-page count, PDF metadata, DOI candidates, and duplicate groups.
- extract_text.py: extracts every page to JSONL; skips existing same-hash output by default; --overwrite forces re-extraction; writes CSV/JSON manifests.
- enrich_metadata.py: embedded PDF metadata, DOI candidates, year candidates with context, and first-page preview; creates a blank manual override template.

Observed dependency declarations:
- Python requirement: >=3.13.
- pymupdf>=2.1, pypdf>=7.1.1, httpx>=0.28.1, rapidfuzz>=3.14.6.
- requirements.txt pins pymupdf==2.2.
- Do not remove or upgrade dependencies without checking actual imports, lockfile, and local environment.

## 5. Next Implementation Sequence

| Order | Work item | Reason |
|---:|---|---|
| 1 | Read-only extraction quality audit | Trustworthy corpus baseline without rewriting data |
| 2 | Resolve manual review candidates | Avoid indexing unusable pages as healthy literature |
| 3 | Portable source/page normalization | Stable data contracts without re-extracting PDFs |
| 4 | SQLite schema and import | Queryable operational store |
| 5 | FTS5 capability check and lexical retrieval | Traceable local search |
| 6 | Evidence records and bounded context export | Connect retrieval to academic reasoning |
| 7 | Literature matrix and synthesis workflow | Cross-paper analysis |
| 8 | Claim/source validation and DOCX generation | Proposal drafts safely |

## 6. Verification Boundary

This baseline is derived from GitHub tree contents, manifests, scripts, and the two JSONL files explicitly inspected. It does not verify the user's current local working tree, installed runtime, dependency cache, actual SQLite FTS5 support, or current backup state.

No claim is made that scripts were executed during this repository audit. No corpus files were modified on main.
