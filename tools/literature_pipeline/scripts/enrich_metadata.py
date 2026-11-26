from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from common import PDF_ROOT, LITERATURE_ROOT, find_dois, open_pdf, relative_posix

YEAR_PATTERN = re.compile(r"\b(?:19|20)\d{2}\b")


def extract_candidates(path: Path, root: Path, preview_pages: int) -> dict[str, Any]:
    result: dict[str, Any] = {
        "filename": path.name,
        "relative_path": relative_posix(path, root),
        "pdf_metadata_title": "",
        "pdf_metadata_author": "",
        "pdf_metadata_subject": "",
        "pdf_metadata_keywords": "",
        "doi_candidates": [],
        "year_candidates_with_context": [],
        "first_page_preview": "",
        "status": "ok",
        "error": "",
        "review_note": "Candidates only. Confirm against the article itself or a trusted bibliographic record.",
    }
    try:
        with open_pdf(path) as doc:
            if doc.needs_pass:
                result["status"] = "password_protected"
                result["error"] = "PDF requires a password"
                return result
            metadata = doc.metadata or {}
            result["pdf_metadata_title"] = metadata.get("title") or ""
            result["pdf_metadata_author"] = metadata.get("author") or ""
            result["pdf_metadata_subject"] = metadata.get("subject") or ""
            result["pdf_metadata_keywords"] = metadata.get("keywords") or ""

            pages_text: list[str] = []
            for page in list(doc)[:preview_pages]:
                pages_text.append(page.get_text("text", sort=True))
            sample = "\n".join(pages_text)
            result["doi_candidates"] = find_dois(sample)
            result["first_page_preview"] = (pages_text[0] if pages_text else "")[:2500]

            year_contexts = []
            for match in YEAR_PATTERN.finditer(sample):
                start = max(0, match.start() - 75)
                end = min(len(sample), match.end() + 75)
                snippet = re.sub(r"\s+", " ", sample[start:end]).strip()
                candidate = {"year": match.group(0), "context": snippet}
                if candidate not in year_contexts:
                    year_contexts.append(candidate)
                if len(year_contexts) >= 20:
                    break
            result["year_candidates_with_context"] = year_contexts
    except Exception as exc:
        result["status"] = "error"
        result["error"] = f"{type(exc).__name__}: {exc}"
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Collect bibliographic metadata candidates for manual verification.")
    parser.add_argument("--input", type=Path, default=PDF_ROOT)
    parser.add_argument("--output", type=Path, default=LITERATURE_ROOT / "index" / "metadata")
    parser.add_argument("--preview-pages", type=int, default=3)
    args = parser.parse_args()

    root = args.input.expanduser().resolve()
    output = args.output.expanduser().resolve()
    if not root.is_dir():
        print(f"PDF input directory not found: {root}", file=sys.stderr)
        return 2
    if args.preview_pages < 1:
        print("--preview-pages must be >= 1", file=sys.stderr)
        return 2

    pdfs = sorted(p for p in root.rglob("*") if p.is_file() and p.suffix.lower() == ".pdf")
    output.mkdir(parents=True, exist_ok=True)
    records = []
    print(f"Found {len(pdfs)} PDF(s). Collecting metadata candidates...")
    for index, path in enumerate(pdfs, 1):
        print(f"[{index}/{len(pdfs)}] {path.name}")
        records.append(extract_candidates(path, root, args.preview_pages))

    json_path = output / "metadata_candidates.json"
    csv_path = output / "metadata_candidates.csv"
    payload = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "input_directory": str(root),
        "document_count": len(records),
        "documents": records,
    }
    json_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    fields = [
        "filename", "relative_path", "status", "pdf_metadata_title", "pdf_metadata_author",
        "pdf_metadata_subject", "pdf_metadata_keywords", "doi_candidates",
        "year_candidates_with_context", "error", "review_note"
    ]
    with csv_path.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for item in records:
            row = dict(item)
            row["doi_candidates"] = "; ".join(item["doi_candidates"])
            row["year_candidates_with_context"] = json.dumps(item["year_candidates_with_context"], ensure_ascii=False)
            row.pop("first_page_preview", None)
            writer.writerow(row)

    # A separate manual override sheet is deliberately blank: the tool must not guess missing facts.
    override_path = output / "metadata_overrides_template.csv"
    if not override_path.exists():
        with override_path.open("w", newline="", encoding="utf-8-sig") as stream:
            writer = csv.writer(stream)
            writer.writerow([
                "relative_path", "verified_title", "verified_authors", "verified_year", "journal_or_conference",
                "volume", "issue", "pages", "doi", "url", "publication_type", "verification_source", "notes"
            ])

    print(f"Wrote: {json_path}")
    print(f"Wrote: {csv_path}")
    print(f"Wrote: {override_path}")
    print("Reminder: candidate values are not verified bibliographic facts.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
