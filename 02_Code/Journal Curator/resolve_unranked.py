from __future__ import annotations

"""Resolve YearPass + UNRANKED journal records without re-screening their PDFs.

The resolver reads only the previous Journal Curator XML report. It writes
proposed Scimago findings to a new report and never edits the source report or
manual_overrides.csv.
"""

import argparse
import csv
import datetime as dt
import importlib.util
import json
import os
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional


PROJECT_ROOT = Path(__file__).resolve().parents[2]
CURATOR_SCRIPT = Path(__file__).with_name("journal_curator_V-1-3.py")
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "01_Literature" / "index" / "scimago_resolution"


def _field(paper: ET.Element, name: str) -> str:
    return (paper.findtext(name) or "").strip()


def select_unranked_records(report_path: Path) -> List[Dict[str, Any]]:
    """Select only recent-year records explicitly left UNRANKED in XML."""
    root = ET.parse(report_path).getroot()
    papers = root.findall("./Papers/Paper")
    selected: List[Dict[str, Any]] = []

    for paper in papers:
        if _field(paper, "YearPass").lower() != "true":
            continue
        quartile = (_field(paper, "ScimagoQuartile") or "UNRANKED").upper()
        if quartile != "UNRANKED":
            continue

        filename = _field(paper, "Filename")
        journal_title = _field(paper, "JournalTitle")
        issns = [x.strip() for x in _field(paper, "ISSNs").split(",") if x.strip()]
        venue = (_field(paper, "VenueCategory") or "").upper()

        if not filename:
            continue
        # Conference proceedings, theses and repository/preprint records are
        # intentionally excluded from a journal-quartile resolver.
        if venue and venue not in {"JOURNAL", "UNKNOWN"}:
            continue
        if not journal_title and not issns:
            continue

        selected.append({
            "filename": filename,
            "file_path": _field(paper, "FilePath"),
            "source_sha256": _field(paper, "SourceSHA256"),
            "curator_status": (paper.attrib.get("status") or "").upper(),
            "venue_category": venue or "UNKNOWN",
            "title": _field(paper, "Title"),
            "authors": _field(paper, "Authors"),
            "year": _field(paper, "Year"),
            "year_source": _field(paper, "YearSource"),
            "doi": _field(paper, "DOI"),
            "journal_title": journal_title,
            "publisher": _field(paper, "Publisher"),
            "issns": issns,
            "previous_scimago_match_method": _field(paper, "ScimagoMatchMethod"),
            "previous_scimago_url": _field(paper, "ScimagoURL"),
        })

    return selected


def _load_curator_module():
    spec = importlib.util.spec_from_file_location("journal_curator_v13", CURATOR_SCRIPT)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load Journal Curator module: {CURATOR_SCRIPT}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def resolve_records(
    records: List[Dict[str, Any]],
    api_key: str,
    output_checkpoint: Optional[Path] = None,
    delay_seconds: float = 0.2,
    max_items: Optional[int] = None,
) -> List[Dict[str, Any]]:
    curator = _load_curator_module()
    scimago = curator.ScimagoDatabase()
    selected = records[:max_items] if max_items else records
    resolved: List[Dict[str, Any]] = []

    for index, record in enumerate(selected, start=1):
        item = dict(record)
        diagnostics: Dict[str, Any] = {}
        scopus_hit = None

        if api_key:
            scopus_hit = curator.query_scopus_serial_api(
                issns=item["issns"],
                journal_title=item["journal_title"],
                api_key=api_key,
                diagnostics=diagnostics,
                publisher=item["publisher"],
            )
        else:
            diagnostics = {
                "api_status": "credentials_missing",
                "http_status": "",
                "diagnostic": "SCOPUS_API_KEY is not set; Scimago web lookup will still be attempted",
            }

        item["scopus_api_status"] = diagnostics.get("api_status", "not_attempted")
        item["scopus_api_http_status"] = diagnostics.get("http_status") or ""
        item["scopus_api_diagnostic"] = diagnostics.get("diagnostic", "")
        item["scopus_source_id"] = (scopus_hit or {}).get("sourceid", "")
        item["scopus_journal"] = (scopus_hit or {}).get("journal", "")
        item["scopus_publisher"] = (scopus_hit or {}).get("publisher", "")
        item["scopus_citescore"] = (scopus_hit or {}).get("citescore", "")
        item["scopus_citescore_year"] = (scopus_hit or {}).get("citescore_year") or ""
        item["scopus_citescore_percentile"] = (scopus_hit or {}).get("percentile")
        item["scopus_citescore_quartile"] = (scopus_hit or {}).get("citescore_quartile", "UNRANKED")
        item["scopus_subject_ranks"] = (scopus_hit or {}).get("subject_ranks", [])

        # Scopus identifies a candidate serial and supplies independent CiteScore
        # metrics. Only Scimago's own profile lookup can fill Scimago quartile.
        lookup_title = item["journal_title"]
        lookup_issns = list(item["issns"])
        if scopus_hit:
            lookup_title = scopus_hit.get("journal") or lookup_title
            lookup_issns = list(dict.fromkeys(lookup_issns + list(scopus_hit.get("issns") or [])))

        try:
            live_hit = scimago.lookup_live_web(
                lookup_issns, lookup_title, paper_title=item["title"],
            )
        except Exception as exc:
            live_hit = None
            item["scimago_resolution_diagnostic"] = f"{type(exc).__name__}: {exc}"

        if live_hit and live_hit.get("quartile") in curator.QUARTILE_RANK:
            item["scimago_resolution_status"] = "candidate_found_review_required"
            item["resolved_scimago_quartile"] = live_hit["quartile"]
            item["resolved_scimago_journal"] = live_hit.get("journal", "")
            item["resolved_scimago_publisher"] = live_hit.get("publisher", "")
            item["resolved_scimago_source_id"] = live_hit.get("sourceid", "")
            item["resolved_scimago_url"] = live_hit.get("url", "")
            item["scimago_resolution_diagnostic"] = item.get("scimago_resolution_diagnostic", "")
        else:
            item["scimago_resolution_status"] = "unresolved"
            item["resolved_scimago_quartile"] = "UNRANKED"
            item["resolved_scimago_journal"] = ""
            item["resolved_scimago_publisher"] = ""
            item["resolved_scimago_source_id"] = ""
            query = lookup_issns[0] if lookup_issns else lookup_title
            import urllib.parse
            item["resolved_scimago_url"] = (
                f"https://www.scimagojr.com/journalsearch.php?q={urllib.parse.quote(query)}"
            )
            item.setdefault("scimago_resolution_diagnostic", "No confirmed Scimago profile/quartile was found automatically")

        resolved.append(item)
        if output_checkpoint:
            output_checkpoint.parent.mkdir(parents=True, exist_ok=True)
            with output_checkpoint.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(item, ensure_ascii=False) + "\n")

        print(
            f"[{index}/{len(selected)}] {item['filename']} -> "
            f"{item['scimago_resolution_status']} "
            f"(Scopus API: {item['scopus_api_status']})"
        )
        if delay_seconds > 0 and index < len(selected):
            time.sleep(delay_seconds)

    return resolved


def write_reports(records: List[Dict[str, Any]], output_dir: Path, prefix: str) -> Dict[str, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / f"{prefix}.json"
    csv_path = output_dir / f"{prefix}.csv"
    suggestions_path = output_dir / f"{prefix}_manual_review_suggestions.csv"

    json_path.write_text(
        json.dumps({
            "schema_version": "1.0",
            "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
            "automatic_decisions_applied": False,
            "records": records,
        }, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    fields = [
        "filename", "file_path", "source_sha256", "curator_status",
        "venue_category", "title", "year", "doi", "journal_title", "publisher",
        "issns", "scopus_api_status", "scopus_api_http_status", "scopus_api_diagnostic",
        "scopus_source_id", "scopus_journal", "scopus_publisher", "scopus_citescore",
        "scopus_citescore_year", "scopus_citescore_percentile", "scopus_citescore_quartile",
        "scimago_resolution_status", "resolved_scimago_quartile",
        "resolved_scimago_journal", "resolved_scimago_publisher",
        "resolved_scimago_source_id", "resolved_scimago_url", "scimago_resolution_diagnostic",
    ]
    with csv_path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for row in records:
            item = dict(row)
            item["issns"] = ", ".join(item.get("issns") or [])
            writer.writerow(item)

    with suggestions_path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.writer(handle)
        writer.writerow(["Filename", "Quartile", "ScimagoURL", "ReviewStatus"])
        for row in records:
            if row.get("scimago_resolution_status") == "candidate_found_review_required":
                writer.writerow([
                    row["filename"], row["resolved_scimago_quartile"],
                    row["resolved_scimago_url"], "HUMAN_REVIEW_REQUIRED",
                ])

    return {"json": json_path, "csv": csv_path, "manual_review_suggestions": suggestions_path}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Resolve YearPass + UNRANKED Curator journals without re-reading or extracting PDFs."
    )
    parser.add_argument("--report", type=Path, required=True, help="Previous Journal Curator XML report")
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--prefix", default="")
    parser.add_argument("--max-items", type=int, default=None, help="Optional small-batch test limit")
    parser.add_argument("--delay", type=float, default=0.2, help="Delay between serial lookups in seconds")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    if not args.report.is_file():
        print(f"ERROR: report not found: {args.report}", file=sys.stderr)
        return 2

    try:
        records = select_unranked_records(args.report)
        if args.max_items is not None and args.max_items < 1:
            raise ValueError("--max-items must be >= 1")
        if args.delay < 0:
            raise ValueError("--delay must be >= 0")
        prefix = args.prefix or f"scimago_resolution_{dt.datetime.now().strftime('%Y%m%d_%H%M%S')}"
        checkpoint = args.output_dir / f"{prefix}_checkpoint.jsonl"
        results = resolve_records(
            records,
            api_key=os.environ.get("SCOPUS_API_KEY", ""),
            output_checkpoint=checkpoint,
            delay_seconds=args.delay,
            max_items=args.max_items,
        )
        paths = write_reports(results, args.output_dir, prefix)
        print(json.dumps({
            "selected": len(records),
            "processed": len(results),
            "candidate_found": sum(x["scimago_resolution_status"] == "candidate_found_review_required" for x in results),
            "unresolved": sum(x["scimago_resolution_status"] == "unresolved" for x in results),
            "outputs": {key: str(value) for key, value in paths.items()},
            "checkpoint": str(checkpoint),
            "manual_overrides_modified": False,
            "source_report_modified": False,
            "pdfs_reopened": False,
        }, ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError, ET.ParseError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
