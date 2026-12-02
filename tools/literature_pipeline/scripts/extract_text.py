from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from common import PDF_ROOT, LITERATURE_ROOT, open_pdf, relative_posix, safe_stem, sha256_file


def output_name(path: Path, root: Path, digest: str) -> str:
    rel = path.resolve().relative_to(root.resolve())
    parent = "_".join(rel.parent.parts)
    prefix = f"{parent}_" if parent and parent != "." else ""
    return f"{prefix}{safe_stem(path)}__{digest[:10]}.jsonl"


def extract_one(path: Path, root: Path, output_dir: Path, overwrite: bool) -> dict[str, Any]:
    digest = sha256_file(path)
    destination = output_dir / output_name(path, root, digest)
    result: dict[str, Any] = {
        "filename": path.name,
        "relative_path": relative_posix(path, root),
        "sha256": digest,
        "status": "ok",
        "page_count": 0,
        "pages_extracted": 0,
        "output_file": destination.name,
        "error": "",
    }
    
    if destination.exists() and not overwrite:
        try:
            # Verify actual PDF page count without re-extracting text.
            with open_pdf(path) as doc:
                expected_pages = len(doc)

            records = 0

            # Validate existing JSONL and recover its page count.
            with destination.open("r", encoding="utf-8") as stream:
                for line_no, line in enumerate(stream, start=1):
                    if not line.strip():
                        raise ValueError(
                            f"Blank JSONL record at line {line_no}"
                        )

                    record = json.loads(line)

                    page_no = record.get("page_number")
                    if (
                        not isinstance(page_no, int)
                        or isinstance(page_no, bool)
                        or page_no != line_no
                    ):
                        raise ValueError(
                            f"Invalid page number at line {line_no}"
                        )

                    record_hash = record.get("sha256")
                    if (
                        not isinstance(record_hash, str)
                        or record_hash.lower() != digest
                    ):
                        raise ValueError(
                            f"Source hash mismatch at line {line_no}"
                        )

                    if not isinstance(record.get("text"), str):
                        raise ValueError(
                            f"Invalid text field at line {line_no}"
                        )

                    records += 1

            if records != expected_pages:
                raise ValueError(
                    f"Page count mismatch: PDF={expected_pages}, "
                    f"JSONL={records}"
                )

            result["page_count"] = expected_pages
            result["pages_extracted"] = records
            result["status"] = "skipped_existing"
            return result

        except Exception as exc:
            result["status"] = "error"
            result["error"] = (
                "Existing JSONL validation failed: " + str(exc)
            )
            return result


    temp_path = destination.with_suffix(destination.suffix + ".tmp")
    try:
        with open_pdf(path) as doc:
            if doc.needs_pass:
                result["status"] = "password_protected"
                result["error"] = "PDF requires a password"
                return result
            result["page_count"] = len(doc)
            with temp_path.open("w", encoding="utf-8", newline="\n") as stream:
                for page_no, page in enumerate(doc, start=1):
                    record = {
                        "source_file": path.name,
                        "source_relative_path": result["relative_path"],
                        "sha256": digest,
                        "page_number": page_no,
                        "text": page.get_text("text", sort=True),
                    }
                    stream.write(json.dumps(record, ensure_ascii=False) + "\n")
                    result["pages_extracted"] += 1
        temp_path.replace(destination)
    except Exception as exc:
        result["status"] = "error"
        result["error"] = f"{type(exc).__name__}: {exc}"
        try:
            temp_path.unlink(missing_ok=True)
        except OSError:
            pass
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract page-level text from a PDF corpus into JSONL.")
    parser.add_argument("--input", type=Path, default=PDF_ROOT)
    parser.add_argument("--output", type=Path, default=LITERATURE_ROOT / "extracted" / "text")
    parser.add_argument("--overwrite", action="store_true", help="Re-extract even when output already exists.")
    args = parser.parse_args()

    root = args.input.expanduser().resolve()
    output = args.output.expanduser().resolve()
    if not root.is_dir():
        print(f"PDF input directory not found: {root}", file=sys.stderr)
        return 2
    pdfs = sorted(p for p in root.rglob("*") if p.is_file() and p.suffix.lower() == ".pdf")
    output.mkdir(parents=True, exist_ok=True)
    records = []
    print(f"Found {len(pdfs)} PDF(s). Extracting page text locally...")
    for index, path in enumerate(pdfs, 1):
        print(f"[{index}/{len(pdfs)}] {path.name}")
        records.append(extract_one(path, root, output, args.overwrite))

    manifest_dir = LITERATURE_ROOT / "index" / "extraction"
    manifest_dir.mkdir(parents=True, exist_ok=True)
    csv_path = manifest_dir / "extraction_manifest.csv"
    json_path = manifest_dir / "extraction_manifest.json"
    with csv_path.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(records[0].keys()) if records else [
            "filename", "relative_path", "sha256", "status", "page_count", "pages_extracted", "output_file", "error"
        ])
        writer.writeheader()
        writer.writerows(records)
    payload = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "input_directory": root.name,
        "output_directory": output.name,
        "path_convention": {
            "relative_path": "relative to the configured --input directory",
            "output_file": "relative to the configured --output directory",
        },
        "document_count": len(records),
        "success_count": sum(r["status"] == "ok" for r in records),
        "skipped_count": sum(r["status"] == "skipped_existing" for r in records),
        "error_count": sum(r["status"] == "error" for r in records),
        "documents": records,
    }
    json_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote: {csv_path}")
    print(f"Wrote: {json_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
