#!/usr/bin/env python3
"""Build a sanitized, reproducible literature-index snapshot for Git.

Run from the Thesis Copilot repository root:
    py .\\build_repository_release.py

This script only writes under 01_Literature/index/repository_release/.
It does not modify source indexes, PDFs, JSONL full text, figures, backups, or Git state.
"""
from __future__ import annotations

import csv
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path.cwd()
INDEX = ROOT / "01_Literature" / "index"
OUT = INDEX / "repository_release"
EXCLUDED_TOKENS = ("khalisha", "naila")
YEAR_RE = re.compile(r"\b(?:19|20)\d{2}\b")
WIN_ABS_RE = re.compile(r"\b[A-Za-z]:[\\/]\\S*")
POSIX_ABS_RE = re.compile(r"(?<![A-Za-z0-9_])/(?:mnt|home|Users|tmp|var|opt|workspace)/\S*")

# Fields that can contain source-PDF excerpts, image captions, local output paths,
# or references to local-only extracted full text.
DROP_KEY_PARTS = (
    "first_page_preview", "year_candidates_with_context", "repeated_lines",
    "content_warnings", "structural_issues", "saved_path", "figures_folder",
    "caption", "extracted_visual", "output_file", "absolute_path",
    "file_path", "source_path", "preview", "snippet", "excerpt",
)


def fail(message: str) -> None:
    raise RuntimeError(message)


def read_json(path: Path) -> Any:
    if not path.exists():
        fail(f"Required input missing: {path.relative_to(ROOT)}")
    return json.loads(path.read_text(encoding="utf-8"))


def records_key(data: Any) -> tuple[list[dict[str, Any]], str | None]:
    if isinstance(data, list):
        return [x for x in data if isinstance(x, dict)], None
    if isinstance(data, dict):
        for key in ("documents", "records", "papers", "items", "results", "files", "entries"):
            value = data.get(key)
            if isinstance(value, list) and (not value or isinstance(value[0], dict)):
                return value, key
    fail("Could not identify a list of records in a JSON input.")


def record_is_excluded(record: dict[str, Any]) -> bool:
    # Match only identity/path-like fields, not arbitrary metadata such as authors.
    identity_keys = {"filename", "file_name", "file", "relative_path", "file_path", "source_file", "source_filename", "pdf_filename", "pdf_file", "document_name"}
    for key, value in record.items():
        if key.lower() in identity_keys and isinstance(value, (str, int, float)):
            text = str(value).lower()
            if any(token in text for token in EXCLUDED_TOKENS):
                return True
    return False


def clean_scalar(value: Any, key: str = "") -> Any:
    if not isinstance(value, str):
        return value
    # Preserve relative paths; reduce any accidental absolute path to a basename.
    if key.lower() == "relative_path":
        if re.match(r"^[A-Za-z]:[\\/]", value) or value.startswith("/"):
            return Path(value.replace("\\", "/")).name
        return value.replace("\\", "/")
    if re.search(r"[A-Za-z]:\\", value) or re.search(r"[A-Za-z]:/", value):
        return Path(value.replace("\\", "/")).name
    if POSIX_ABS_RE.search(value):
        return Path(value).name
    return value


def sanitize_tree(value: Any, key: str = "") -> Any:
    if isinstance(value, dict):
        result: dict[str, Any] = {}
        for k, v in value.items():
            normalized = k.lower()
            if any(part in normalized for part in DROP_KEY_PARTS):
                continue
            if normalized in {"input_directory", "output_directory", "figures_directory", "source_directory"}:
                continue
            result[k] = sanitize_tree(v, k)
        return result
    if isinstance(value, list):
        cleaned = []
        for item in value:
            if isinstance(item, dict) and record_is_excluded(item):
                continue
            cleaned.append(sanitize_tree(item, key))
        return cleaned
    return clean_scalar(value, key)


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_generic_manifest(stem: str, source_json: Path, source_csv: Path, target_dir: Path) -> int:
    data = read_json(source_json)
    records, key = records_key(data)
    kept = [sanitize_tree(row) for row in records if not record_is_excluded(row)]
    if key is None:
        cleaned_json: Any = kept
    else:
        cleaned_json = sanitize_tree(data)
        cleaned_json[key] = kept
    write_json(target_dir / f"{stem}.json", cleaned_json)

    if not source_csv.exists():
        fail(f"Required input missing: {source_csv.relative_to(ROOT)}")
    with source_csv.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
        fieldnames = list(rows[0].keys()) if rows else []
    safe_rows = [sanitize_tree(row) for row in rows if not record_is_excluded(row)]
    # Remove any columns that the JSON sanitizer removes.
    safe_rows = [r for r in safe_rows if isinstance(r, dict)]
    safe_fields = [f for f in fieldnames if not any(p in f.lower() for p in DROP_KEY_PARTS)
                   and f.lower() not in {"input_directory", "output_directory", "figures_directory", "source_directory"}]
    target_dir.mkdir(parents=True, exist_ok=True)
    with (target_dir / f"{stem}.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=safe_fields, extrasaction="ignore")
        writer.writeheader()
        for row in safe_rows:
            writer.writerow({k: row.get(k, "") for k in safe_fields})
    return len(kept)


def year_values(value: Any) -> list[str]:
    """Extract year values without publishing their surrounding PDF quotations."""
    found: list[str] = []

    def add_scalar(item: Any) -> None:
        if isinstance(item, (str, int, float)):
            for year in YEAR_RE.findall(str(item)):
                if year not in found:
                    found.append(year)

    def walk(item: Any) -> None:
        if isinstance(item, list):
            for part in item:
                walk(part)
        elif isinstance(item, dict):
            # Read explicit candidate/value fields only; never scan context/excerpt fields.
            for key, part in item.items():
                if key.lower() in {"year", "candidate", "year_candidate", "year_value", "value", "match"}:
                    add_scalar(part)
        else:
            add_scalar(item)

    walk(value)
    return found


def build_metadata_release(target_dir: Path) -> int:
    source = read_json(INDEX / "metadata" / "metadata_candidates.json")
    records, key = records_key(source)
    rows = []
    for record in records:
        if record_is_excluded(record):
            continue
        years = year_values(record.get("year_candidates_with_context"))
        rows.append({
            "filename": record.get("filename", ""),
            "relative_path": clean_scalar(record.get("relative_path", ""), "relative_path"),
            "title_candidate": record.get("pdf_metadata_title", ""),
            "author_candidate": record.get("pdf_metadata_author", ""),
            "doi_candidates": record.get("doi_candidates", []),
            "year_candidates": years,
            "status": record.get("status", ""),
        })
    result = {
        "schema_version": "repository-release-1",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source_note": "Bibliographic metadata candidates only; not independently verified.",
        "source_pdfs_included": False,
        "records": rows,
    }
    write_json(target_dir / "metadata_candidates.json", result)
    with (target_dir / "metadata_candidates.csv").open("w", encoding="utf-8-sig", newline="") as f:
        fields = ["filename", "relative_path", "title_candidate", "author_candidate", "doi_candidates", "year_candidates", "status"]
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({**row,
                "doi_candidates": "; ".join(map(str, row["doi_candidates"])) if isinstance(row["doi_candidates"], list) else row["doi_candidates"],
                "year_candidates": "; ".join(row["year_candidates"]),
            })
    return len(rows)


def build_audit_summary(filename: str, out_dir: Path) -> int:
    data = read_json(INDEX / "extraction" / filename)
    docs = data.get("documents")
    if not isinstance(docs, list):
        fail(f"Unexpected audit JSON structure: {filename}")
    summary_docs = []
    for doc in docs:
        if not isinstance(doc, dict) or record_is_excluded(doc):
            continue
        summary_docs.append({
            "filename": doc.get("filename", ""),
            "status": doc.get("status", ""),
            "expected_pages": doc.get("expected_pages"),
            "actual_records": doc.get("actual_records"),
            "total_chars": doc.get("total_chars"),
            "substantive_chars": doc.get("substantive_chars"),
            "empty_pages": doc.get("empty_pages"),
            "low_text_pages": doc.get("low_text_pages"),
            "structural_issue_count": len(doc.get("structural_issues") or []),
            "content_warning_count": len(doc.get("content_warnings") or []),
            "repeated_line_count": len(doc.get("repeated_lines") or []),
        })
    result = {
        "schema_version": "repository-release-1",
        "generated_at": data.get("generated_at"),
        "read_only_audit": data.get("read_only"),
        "source_pdfs_included": False,
        "summary": sanitize_tree(data.get("summary", {})),
        "documents": summary_docs,
        "redaction_note": "Textual warning/issue/repeated-line contents and local output paths were omitted; only counts and structural metrics remain.",
    }
    target = out_dir / filename.replace(".json", "_summary.json")
    write_json(target, result)
    csv_target = out_dir / filename.replace(".json", "_summary.csv")
    fields = list(summary_docs[0].keys()) if summary_docs else ["filename", "status"]
    with csv_target.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(summary_docs)
    return len(summary_docs)


def local_tag(tag: str) -> str:
    return tag.rsplit("}", 1)[-1].lower()


def child_text(node: ET.Element, names: set[str]) -> str:
    for child in node.iter():
        if local_tag(child.tag) in names and child.text:
            return child.text.strip()
    return ""


def build_journal_summary(out_dir: Path) -> dict[str, Any]:
    source = INDEX / "journal_curation_report_20261130_030349.xml"
    if not source.exists():
        fail(f"Required input missing: {source.relative_to(ROOT)}")
    root = ET.parse(source).getroot()
    papers = [node for node in root.iter() if local_tag(node.tag) == "paper"]
    kept = []
    for paper in papers:
        filename = child_text(paper, {"filename", "file_name", "pdf_filename"})
        if any(token in filename.lower() for token in EXCLUDED_TOKENS):
            continue
        fail_reasons = child_text(paper, {"failreasons", "fail_reasons"})
        visual_nodes = [n for n in paper.iter() if local_tag(n.tag) == "visual"]
        visual_count_text = child_text(paper, {"visualscount", "visuals_count", "totalvisuals"})
        try:
            visual_count = int(float(visual_count_text)) if visual_count_text else len(visual_nodes)
        except ValueError:
            visual_count = len(visual_nodes)
        kept.append({
            "filename": filename,
            "year": child_text(paper, {"year", "publicationyear", "publication_year"}),
            "journal_or_venue": child_text(paper, {"journal", "journalname", "venue", "publication"}),
            "scimago_quartile": child_text(paper, {"scimagoquartile", "quartile"}),
            "passed_screening": not bool(fail_reasons),
            "visuals_count": visual_count,
        })
    if len(papers) != 39:
        fail(f"Expected 39 paper records in Journal Curator XML, found {len(papers)}. Stop rather than publish an incomplete summary.")
    total_passed = sum(1 for row in kept if row["passed_screening"])
    total_failed = len(kept) - total_passed
    total_visuals = sum(row["visuals_count"] for row in kept)
    # These are the already-audited source totals after excluding the one third-party thesis.
    # Fail closed if the input differs, rather than publishing guessed or inconsistent totals.
    if (len(kept), total_passed, total_failed, total_visuals) != (38, 13, 25, 422):
        fail(
            "Journal summary did not match expected filtered totals "
            f"(38 scanned / 13 passed / 25 failed / 422 visuals); got "
            f"({len(kept)} / {total_passed} / {total_failed} / {total_visuals})."
        )
    result = {
        "schema_version": "repository-release-1",
        "generated_at": child_text(root, {"generatedat", "generated_at"}) or "2026-11-30",
        "source_pdfs_included": False,
        "total_scanned": len(kept),
        "total_passed": total_passed,
        "total_failed": total_failed,
        "total_visuals_extracted_count_only": total_visuals,
        "screening_records": kept,
        "redaction_note": "Third-party thesis records, extracted image files, visual filenames, figure paths, and PDF-derived captions were excluded.",
    }
    write_json(out_dir / "journal_curation_summary.json", result)
    with (out_dir / "journal_curation_summary.csv").open("w", encoding="utf-8-sig", newline="") as f:
        fields = ["filename", "year", "journal_or_venue", "scimago_quartile", "passed_screening", "visuals_count"]
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(kept)
    return result


def write_readme(out_dir: Path, counts: dict[str, Any]) -> None:
    text = f"""# Literature index — repository release snapshot

Generated: {datetime.now(timezone.utc).isoformat(timespec='seconds')}

This directory contains a sanitized, reproducible subset of the local literature-index outputs.
It is not a copy of the source corpus.

## Included

- Extraction and profiling manifests with local absolute paths and full-text output references removed.
- Metadata candidates limited to bibliographic candidates; PDF page previews and contextual quotations are omitted.
- Audit summaries retaining structural counts and document-level metrics, but not quoted warning/issue/repeated-line contents.
- Journal-curation screening summary and aggregate visual-extraction counts; no extracted images, visual filenames, captions, or figure paths.
- The blank metadata override template, for later human verification.

## Excluded

- Source PDFs, extracted JSONL full text, extracted images, local caches, backups, temporary files, and third-party thesis records.
- PDF-derived excerpts, page previews, repeated-line samples, image captions, and local machine paths.

## Important limitations

Bibliographic metadata values are candidates, not verified facts. Confirm them against the paper and a trusted bibliographic source before using them in a thesis bibliography. The source PDFs and full-text extraction outputs remain local-only and are not included in this release.

## Build counts

- Extraction manifest records: {counts.get('extraction', 'n/a')}
- Profiling manifest records: {counts.get('profiling', 'n/a')}
- Metadata candidate records: {counts.get('metadata', 'n/a')}
- Diagnostic audit records: {counts.get('audit_diagnostic', 'n/a')}
- Repaired audit records: {counts.get('audit_repaired', 'n/a')}
- Journal Curator records: {counts.get('journal_scanned', 'n/a')} scanned; {counts.get('journal_passed', 'n/a')} passed; {counts.get('journal_failed', 'n/a')} failed.
"""
    (out_dir / "README.md").write_text(text, encoding="utf-8")


def validate_release(out_dir: Path) -> list[str]:
    problems: list[str] = []
    for path in out_dir.rglob("*"):
        if not path.is_file():
            continue
        raw = path.read_text(encoding="utf-8-sig", errors="replace")
        low = raw.lower()
        if any(token in low for token in EXCLUDED_TOKENS):
            problems.append(f"Excluded third-party thesis identifier found in {path.name}")
        if re.search(r"[A-Za-z]:[\\/]", raw) or POSIX_ABS_RE.search(raw):
            problems.append(f"Absolute local path detected in {path.name}")
        if "first_page_preview" in low or "year_candidates_with_context" in low:
            problems.append(f"PDF excerpt/context field detected in {path.name}")
        if path.suffix.lower() == ".json":
            try:
                json.loads(raw)
            except json.JSONDecodeError as exc:
                problems.append(f"Invalid JSON in {path.name}: {exc}")
        if path.suffix.lower() == ".csv":
            try:
                with path.open("r", encoding="utf-8-sig", newline="") as f:
                    list(csv.reader(f))
            except Exception as exc:
                problems.append(f"Invalid CSV in {path.name}: {exc}")
    return problems


def main() -> int:
    if not INDEX.exists():
        fail("Run this script from the repository root (01_Literature/index was not found).")
    # Never overwrite or delete an existing release folder; source data is untouched.
    if OUT.exists() and any(OUT.iterdir()):
        fail("repository_release already exists and is not empty. Move/rename it manually if you intend to rebuild; no files were overwritten.")
    (OUT / "extraction").mkdir(parents=True, exist_ok=True)
    (OUT / "metadata").mkdir(parents=True, exist_ok=True)
    (OUT / "profiling").mkdir(parents=True, exist_ok=True)

    counts: dict[str, Any] = {}
    counts["extraction"] = write_generic_manifest(
        "extraction_manifest",
        INDEX / "extraction" / "extraction_manifest.json",
        INDEX / "extraction" / "extraction_manifest.csv",
        OUT / "extraction",
    )
    counts["profiling"] = write_generic_manifest(
        "profiling_manifest",
        INDEX / "profiling" / "manifest.json",
        INDEX / "profiling" / "manifest.csv",
        OUT / "profiling",
    )
    counts["metadata"] = build_metadata_release(OUT / "metadata")
    counts["audit_diagnostic"] = build_audit_summary("audit_diagnostic.json", OUT / "extraction")
    counts["audit_repaired"] = build_audit_summary("audit_repaired.json", OUT / "extraction")

    template = INDEX / "metadata" / "metadata_overrides_template.csv"
    if not template.exists():
        fail(f"Required input missing: {template.relative_to(ROOT)}")
    (OUT / "metadata" / "metadata_overrides_template.csv").write_bytes(template.read_bytes())

    journal = build_journal_summary(OUT)
    counts["journal_scanned"] = journal["total_scanned"]
    counts["journal_passed"] = journal["total_passed"]
    counts["journal_failed"] = journal["total_failed"]
    write_readme(OUT, counts)

    problems = validate_release(OUT)
    if problems:
        print("VALIDATION FAILED — snapshot was created but must not be staged:")
        for problem in problems:
            print(" -", problem)
        return 2

    print("REPOSITORY RELEASE SNAPSHOT CREATED AND VALIDATED")
    print("Output:", OUT.relative_to(ROOT))
    print("Counts:", json.dumps(counts, ensure_ascii=False))
    print("Files:")
    for path in sorted(p for p in OUT.rglob("*") if p.is_file()):
        print(f" - {path.relative_to(ROOT)} ({path.stat().st_size:,} bytes)")
    print("Validation: PASS — no excluded thesis identifiers, absolute local paths, or known excerpt fields.")
    print("Git status unchanged by this script; nothing was staged, committed, or pushed.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
