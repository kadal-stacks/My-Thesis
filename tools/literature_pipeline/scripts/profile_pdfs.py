from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from common import PDF_ROOT, LITERATURE_ROOT, find_dois, open_pdf, relative_posix, sha256_file, text_classification


def profile_one(path: Path, root: Path, sample_pages: int) -> dict[str, Any]:
    record: dict[str, Any] = {
        "filename": path.name,
        "relative_path": relative_posix(path, root),
        "size_bytes": path.stat().st_size,
        "sha256": "",
        "status": "ok",
        "error": "",
        "page_count": 0,
        "metadata_title": "",
        "metadata_author": "",
        "metadata_subject": "",
        "metadata_keywords": "",
        "pdf_creation_date": "",
        "total_text_chars": 0,
        "pages_with_text": 0,
        "pages_low_text": 0,
        "pages_with_images": 0,
        "text_classification": "",
        "doi_candidates": [],
    }
    try:
        record["sha256"] = sha256_file(path)
        with open_pdf(path) as doc:
            if doc.needs_pass:
                record["status"] = "password_protected"
                record["error"] = "PDF requires a password"
                return record
            metadata = doc.metadata or {}
            record.update({
                "page_count": len(doc),
                "metadata_title": metadata.get("title") or "",
                "metadata_author": metadata.get("author") or "",
                "metadata_subject": metadata.get("subject") or "",
                "metadata_keywords": metadata.get("keywords") or "",
                "pdf_creation_date": metadata.get("creationDate") or "",
            })
            counts: list[int] = []
            sampled_text: list[str] = []
            for page_no, page in enumerate(doc):
                text = page.get_text("text", sort=True)
                count = len(text.strip())
                counts.append(count)
                record["total_text_chars"] += count
                if count > 0:
                    record["pages_with_text"] += 1
                if count < 40:
                    record["pages_low_text"] += 1
                if page.get_images(full=True):
                    record["pages_with_images"] += 1
                if page_no < sample_pages:
                    sampled_text.append(text)
            record["text_classification"] = text_classification(counts)
            record["doi_candidates"] = find_dois("\n".join(sampled_text))
    except Exception as exc:  # A damaged or unsupported PDF must not stop the batch.
        record["status"] = "error"
        record["error"] = f"{type(exc).__name__}: {exc}"
    return record


def main() -> int:
    parser = argparse.ArgumentParser(description="Profile PDF files without modifying source PDFs.")
    parser.add_argument("--input", type=Path, default=PDF_ROOT)
    parser.add_argument("--output", type=Path, default=LITERATURE_ROOT / "index" / "profiling")
    parser.add_argument("--sample-pages", type=int, default=5)
    args = parser.parse_args()

    root = args.input.expanduser().resolve()
    output = args.output.expanduser().resolve()
    if not root.is_dir():
        print(f"PDF input directory not found: {root}", file=sys.stderr)
        return 2
    if args.sample_pages < 1:
        print("--sample-pages must be >= 1", file=sys.stderr)
        return 2

    pdfs = sorted(p for p in root.rglob("*") if p.is_file() and p.suffix.lower() == ".pdf")
    output.mkdir(parents=True, exist_ok=True)
    records = []
    print(f"Found {len(pdfs)} PDF(s). Profiling locally...")
    for index, path in enumerate(pdfs, 1):
        print(f"[{index}/{len(pdfs)}] {path.name}")
        records.append(profile_one(path, root, args.sample_pages))

    hash_groups: dict[str, list[str]] = defaultdict(list)
    for item in records:
        if item["sha256"]:
            hash_groups[item["sha256"]].append(item["relative_path"])
    duplicates = [paths for paths in hash_groups.values() if len(paths) > 1]

    payload = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "input_directory": str(root),
        "document_count": len(records),
        "ok_count": sum(item["status"] == "ok" for item in records),
        "error_count": sum(item["status"] == "error" for item in records),
        "password_protected_count": sum(item["status"] == "password_protected" for item in records),
        "classification_counts": {},
        "duplicate_groups": duplicates,
        "documents": records,
    }
    for item in records:
        key = item["text_classification"] or item["status"]
        payload["classification_counts"][key] = payload["classification_counts"].get(key, 0) + 1

    json_path = output / "manifest.json"
    csv_path = output / "manifest.csv"
    json_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    fields = list(records[0].keys()) if records else [
        "filename", "relative_path", "size_bytes", "sha256", "status", "error", "page_count",
        "metadata_title", "metadata_author", "metadata_subject", "metadata_keywords",
        "pdf_creation_date", "total_text_chars", "pages_with_text", "pages_low_text",
        "pages_with_images", "text_classification", "doi_candidates"
    ]
    with csv_path.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for item in records:
            row = dict(item)
            row["doi_candidates"] = "; ".join(row["doi_candidates"])
            writer.writerow(row)

    print(f"Wrote: {csv_path}")
    print(f"Wrote: {json_path}")
    print(f"Duplicate content groups: {len(duplicates)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
