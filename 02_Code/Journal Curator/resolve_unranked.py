from __future__ import annotations

"""Resolve YearPass + UNRANKED journal records without full PDF re-extraction.

The resolver may read the first pages of a local PDF when a legacy XML report
lacks enough publication-type metadata. It writes proposed findings only and
never edits the source report or manual_overrides.csv.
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
from pathlib import Path, PureWindowsPath
from typing import Any, Dict, Iterable, List, Optional


PROJECT_ROOT = Path(__file__).resolve().parents[2]
CURATOR_SCRIPT = Path(__file__).with_name("journal_curator_V-1-3.py")
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "01_Literature" / "index" / "scimago_resolution"


def _field(paper: ET.Element, name: str) -> str:
    return (paper.findtext(name) or "").strip()


PUBLICATION_TYPES = {
    "JOURNAL", "CONFERENCE_PROCEEDINGS", "PREPRINT_OR_REPOSITORY",
    "THESIS_OR_REPORT", "UNKNOWN",
}


def _local_pdf_path(record: ET.Element, pdf_root: Path) -> Optional[Path]:
    raw_path = _field(record, "FilePath")
    filename = _field(record, "Filename")
    candidates: List[Path] = []
    if raw_path:
        source = Path(raw_path)
        if source.is_absolute():
            candidates.append(source)
        else:
            candidates.append(PROJECT_ROOT / source)
            windows = PureWindowsPath(raw_path)
            if windows.is_absolute():
                candidates.append(pdf_root / windows.name)
    if filename:
        candidates.append(pdf_root / filename)
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    return None


def audit_unranked_records(report_path: Path, pdf_root: Optional[Path] = None) -> Dict[str, Any]:
    """Classify legacy records and select only YearPass + UNRANKED journals."""
    root = ET.parse(report_path).getroot()
    papers = root.findall("./Papers/Paper")
    selected: List[Dict[str, Any]] = []
    curator = _load_curator_module()
    source_pdf_dir = pdf_root or PROJECT_ROOT / "01_Literature" / "source_PDFs"
    year_pass_count = 0
    unranked_count = 0
    yearpass_unranked_count = 0
    skipped_conference: List[Dict[str, str]] = []
    skipped_non_journal: List[Dict[str, str]] = []
    skipped_unknown: List[Dict[str, str]] = []
    skipped_identifiers: List[Dict[str, str]] = []
    local_pdf_headers_inspected = 0

    for paper in papers:
        year_pass = _field(paper, "YearPass").lower() == "true"
        if year_pass:
            year_pass_count += 1
        quartile = (_field(paper, "ScimagoQuartile") or "UNRANKED").upper()
        is_unranked = quartile == "UNRANKED"
        if is_unranked:
            unranked_count += 1
        if not year_pass or not is_unranked:
            continue
        yearpass_unranked_count += 1

        filename = _field(paper, "Filename")
        title = _field(paper, "Title")
        if title.lower().startswith("paper title"):
            title = ""
        journal_title = _field(paper, "JournalTitle")
        publisher = _field(paper, "Publisher")
        doi = _field(paper, "DOI")
        raw_issns = [x.strip() for x in _field(paper, "ISSNs").split(",") if x.strip()]
        issns, rejected_issns = curator.validate_issn_candidates(raw_issns, "curator_report")
        raw_venue = _field(paper, "VenueCategory").upper()
        publication_type = _field(paper, "PublicationType")
        publication_type_source = _field(paper, "PublicationTypeSource")
        container_title = _field(paper, "ContainerTitle")
        conference_name = _field(paper, "ConferenceName")
        venue_title = _field(paper, "VenueTitle")
        venue_evidence = _field(paper, "VenueEvidence")
        author_orcids, author_orcid_diagnostics = curator.validate_orcid_candidates(
            [value.strip() for value in _field(paper, "AuthorORCIDs").split(",") if value.strip()],
            "curator_report",
        )
        classification_source = "curator_xml" if raw_venue else "legacy_xml_metadata"

        if raw_venue:
            venue = raw_venue if raw_venue in PUBLICATION_TYPES else "UNKNOWN"
        else:
            venue = curator.classify_venue(
                filename, journal_title, publication_type=publication_type,
                container_title=container_title, conference_name=conference_name,
                venue_title=venue_title,
            )
            if venue == "UNKNOWN":
                pdf_path = _local_pdf_path(paper, source_pdf_dir)
                if pdf_path:
                    local_pdf_headers_inspected += 1
                    hints = curator.extract_pdf_local_hints(pdf_path, deep_scan=False)
                    title = title or hints.get("title", "")
                    journal_title = journal_title or hints.get("journal_title", "")
                    publisher = publisher or hints.get("publisher", "")
                    doi = doi or hints.get("doi", "")
                    container_title = container_title or hints.get("container_title", "")
                    conference_name = conference_name or hints.get("conference_name", "")
                    venue_title = venue_title or hints.get("venue_title", "")
                    venue_evidence = venue_evidence or hints.get("venue_evidence", "")
                    publication_type = publication_type or hints.get("publication_type", "")
                    publication_type_source = publication_type_source or hints.get("publication_type_source", "")
                    pdf_issn_candidates = list(hints.get("pdf_issn_candidates") or [])
                    for value in hints.get("issns") or []:
                        if curator.normalize_issn(value) not in {curator.normalize_issn(x) for x in issns}:
                            issns.append(value)
                    hints_orcids = hints.get("author_orcids") or []
                    author_orcids = list(dict.fromkeys([*author_orcids, *hints_orcids]))
                    author_orcid_diagnostics = list(dict.fromkeys([
                        *author_orcid_diagnostics, *hints.get("orcid_diagnostics", []),
                    ]))
                    rejected_issns = list(dict.fromkeys([
                        *rejected_issns, *hints.get("issn_diagnostics", []),
                    ]))
                    venue = curator.classify_venue(
                        filename, journal_title,
                        publication_type=publication_type,
                        container_title=container_title,
                        conference_name=conference_name,
                        venue_title=venue_title,
                        first_page_text=hints.get("first_page_text", ""),
                    )
                    classification_source = hints.get("publication_type_source") or "legacy_pdf_first_page"
                else:
                    pdf_issn_candidates = []
            else:
                pdf_issn_candidates = []

        if raw_venue:
            pdf_issn_candidates = []

        exclusion = {
            "filename": filename,
            "title": title,
            "publisher": publisher,
            "venue_category": venue,
            "classification_source": classification_source,
            "publication_type": publication_type,
            "publication_type_source": publication_type_source,
            "container_title": container_title,
            "conference_name": conference_name,
            "venue_title": venue_title,
            "venue_evidence": venue_evidence,
            "journal_title": journal_title,
            "year": _field(paper, "Year"),
            "year_pass": year_pass,
            "quartile": quartile,
            "doi": doi,
            "issns": issns,
            "rejected_issns": rejected_issns,
            "author_orcids": author_orcids,
            "orcid_diagnostics": author_orcid_diagnostics,
        }
        if not filename:
            exclusion["reason"] = "missing_filename"
            skipped_unknown.append(exclusion)
            continue
        if venue == "CONFERENCE_PROCEEDINGS":
            exclusion["reason"] = "conference_proceedings_not_journal"
            skipped_conference.append(exclusion)
            continue
        if venue in {"PREPRINT_OR_REPOSITORY", "THESIS_OR_REPORT"}:
            exclusion["reason"] = f"{venue.lower()}_not_journal"
            skipped_non_journal.append(exclusion)
            continue
        if venue != "JOURNAL":
            exclusion["reason"] = "unknown_venue_not_ranked"
            skipped_unknown.append(exclusion)
            continue
        if not journal_title and not issns:
            exclusion["reason"] = "journal_missing_resolver_identifiers"
            skipped_identifiers.append(exclusion)
            continue

        selected.append({
            "filename": filename,
            "file_path": _field(paper, "FilePath"),
            "source_sha256": _field(paper, "SourceSHA256"),
            "curator_status": (paper.attrib.get("status") or "").upper(),
            "venue_category": venue,
            "classification_source": classification_source,
            "title": title,
            "authors": _field(paper, "Authors"),
            "author_orcids": author_orcids,
            "orcid_diagnostics": author_orcid_diagnostics,
            "year": _field(paper, "Year"),
            "year_source": _field(paper, "YearSource"),
            "doi": doi,
            "journal_title": journal_title,
            "publisher": publisher,
            "publication_type": publication_type,
            "publication_type_source": publication_type_source,
            "container_title": container_title,
            "conference_name": conference_name,
            "venue_title": venue_title,
            "venue_evidence": venue_evidence,
            "issns": issns,
            "pdf_issn_candidates": pdf_issn_candidates,
            "rejected_issns": rejected_issns,
            "previous_scimago_match_method": _field(paper, "ScimagoMatchMethod"),
            "previous_scimago_url": _field(paper, "ScimagoURL"),
        })

    summary = {
        "total_records": len(papers),
        "year_pass_records": year_pass_count,
        "unranked_records": unranked_count,
        "yearpass_unranked_records": yearpass_unranked_count,
        "selected_journal_records": len(selected),
        "skipped_conference_records": len(skipped_conference),
        "skipped_non_journal_records": len(skipped_non_journal),
        "skipped_unknown_venue_records": len(skipped_unknown),
        "skipped_missing_identifier_records": len(skipped_identifiers),
        "local_pdf_headers_inspected_read_only": local_pdf_headers_inspected,
        "excluded_by_reason": {
            "conference_proceedings_not_journal": len(skipped_conference),
            "other_non_journal_not_journal": len(skipped_non_journal),
            "unknown_venue_not_ranked": len(skipped_unknown),
            "journal_missing_resolver_identifiers": len(skipped_identifiers),
        },
        "excluded_records": [*skipped_conference, *skipped_non_journal, *skipped_unknown, *skipped_identifiers],
    }
    return {"selected_journal_records": selected, "summary": summary}


def select_unranked_records(
    report_path: Path, pdf_root: Optional[Path] = None,
) -> List[Dict[str, Any]]:
    """Compatibility wrapper returning eligible, checksum-identified journals only."""
    return audit_unranked_records(report_path, pdf_root)["selected_journal_records"]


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
        venue = str(item.get("venue_category") or "UNKNOWN").upper()
        if venue != "JOURNAL":
            item.update({
                "scopus_api_status": "not_attempted",
                "scopus_api_http_status": "",
                "scopus_api_diagnostic": f"Scopus lookup skipped for venue category {venue}",
                "scopus_api_request_diagnostics": [],
                "scimago_resolution_status": "skipped_non_journal",
                "scimago_resolution_diagnostic": f"Scimago lookup skipped for venue category {venue}",
                "scimago_candidate_evidence": [],
                "resolved_scimago_quartile": "UNRANKED",
                "resolved_scimago_journal": "",
                "resolved_scimago_publisher": "",
                "resolved_scimago_source_id": "",
                "resolved_scimago_url": "",
                "resolution_skip_reason": "venue_not_journal",
            })
            resolved.append(item)
            if output_checkpoint:
                output_checkpoint.parent.mkdir(parents=True, exist_ok=True)
                with output_checkpoint.open("a", encoding="utf-8") as handle:
                    handle.write(json.dumps(item, ensure_ascii=False) + "\n")
            print(f"[{index}/{len(selected)}] {item.get('filename', '')} -> skipped_non_journal ({venue})")
            continue
        diagnostics: Dict[str, Any] = {}
        scopus_hit = None
        valid_issns, rejected_issns = curator.validate_issn_candidates(
            item.get("issns") or [], "resolver_input",
        )
        item["issns"] = valid_issns
        item["rejected_issns"] = list(dict.fromkeys([
            *(item.get("rejected_issns") or []), *rejected_issns,
        ]))

        if not item.get("journal_title") and not valid_issns:
            diagnostics = {
                "api_status": "insufficient_identifiers",
                "http_status": "",
                "diagnostic": "No journal title or checksum-valid ISSN; Scopus request skipped",
                "request_diagnostics": [],
            }
        elif api_key:
            scopus_hit = curator.query_scopus_serial_api(
                issns=valid_issns,
                journal_title=item.get("journal_title", ""),
                api_key=api_key,
                diagnostics=diagnostics,
                publisher=item["publisher"],
            )
        else:
            diagnostics = {
                "api_status": "credentials_missing",
                "http_status": "",
                "diagnostic": "SCOPUS_API_KEY is not set; Scimago web lookup will still be attempted",
                "request_diagnostics": [],
            }

        item["scopus_api_status"] = diagnostics.get("api_status", "not_attempted")
        item["scopus_api_http_status"] = diagnostics.get("http_status") or ""
        item["scopus_api_diagnostic"] = diagnostics.get("diagnostic", "")
        item["scopus_api_rate_limit_limit"] = diagnostics.get("rate_limit_limit", "")
        item["scopus_api_rate_limit_remaining"] = diagnostics.get("rate_limit_remaining", "")
        item["scopus_api_rate_limit_reset"] = diagnostics.get("rate_limit_reset", "")
        item["scopus_api_request_diagnostics"] = diagnostics.get("request_diagnostics", [])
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
        lookup_title = item.get("journal_title", "")
        lookup_issns = list(valid_issns)
        if scopus_hit:
            lookup_title = scopus_hit.get("journal") or lookup_title
            lookup_issns = list(dict.fromkeys(lookup_issns + list(scopus_hit.get("issns") or [])))

        try:
            live_hit = scimago.lookup_live_web(
                lookup_issns, lookup_title, paper_title=item["title"],
                publisher=item["publisher"],
            )
        except Exception as exc:
            live_hit = {
                "quartile": "UNRANKED",
                "candidate_evidence": [],
                "diagnostic": f"{type(exc).__name__}: {exc}",
            }
            item["scimago_resolution_diagnostic"] = f"{type(exc).__name__}: {exc}"

        item["scimago_candidate_evidence"] = (live_hit or {}).get("candidate_evidence", [])
        if live_hit and live_hit.get("quartile") in curator.QUARTILE_RANK:
            item["scimago_resolution_status"] = "candidate_found_review_required"
            item["resolved_scimago_quartile"] = live_hit["quartile"]
            item["resolved_scimago_journal"] = live_hit.get("journal", "")
            item["resolved_scimago_publisher"] = live_hit.get("publisher", "")
            item["resolved_scimago_source_id"] = live_hit.get("sourceid", "")
            item["resolved_scimago_url"] = live_hit.get("url", "")
            item["scimago_identity_method"] = live_hit.get("identity_method", "")
            item["scimago_resolution_diagnostic"] = live_hit.get("diagnostic", "")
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
                if query else ""
            )
            diagnostics_text = (live_hit or {}).get("diagnostic", "No confirmed Scimago profile/quartile was found automatically")
            if item.get("rejected_issns"):
                diagnostics_text += "; " + "; ".join(item["rejected_issns"])
            item["scimago_resolution_diagnostic"] = diagnostics_text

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


def write_reports(
    records: List[Dict[str, Any]], output_dir: Path, prefix: str,
    selection_summary: Optional[Dict[str, Any]] = None,
) -> Dict[str, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / f"{prefix}.json"
    csv_path = output_dir / f"{prefix}.csv"
    suggestions_path = output_dir / f"{prefix}_manual_review_suggestions.csv"

    json_path.write_text(
        json.dumps({
            "schema_version": "1.0",
            "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
            "automatic_decisions_applied": False,
            "selection_summary": selection_summary or {},
            "records": records,
        }, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    fields = [
        "filename", "file_path", "source_sha256", "curator_status",
        "venue_category", "classification_source", "publication_type", "publication_type_source",
        "container_title", "conference_name", "venue_title", "venue_evidence",
        "title", "year", "doi", "journal_title", "publisher", "author_orcids",
        "issns", "pdf_issn_candidates", "scopus_api_status", "scopus_api_http_status", "scopus_api_diagnostic",
        "rejected_issns", "scopus_api_rate_limit_limit", "scopus_api_rate_limit_remaining",
        "scopus_api_rate_limit_reset", "scopus_api_request_diagnostics",
        "scopus_source_id", "scopus_journal", "scopus_publisher", "scopus_citescore",
        "scopus_citescore_year", "scopus_citescore_percentile", "scopus_citescore_quartile",
        "scimago_resolution_status", "resolved_scimago_quartile",
        "resolved_scimago_journal", "resolved_scimago_publisher",
        "resolved_scimago_source_id", "resolved_scimago_url", "scimago_resolution_diagnostic",
        "scimago_identity_method", "scimago_candidate_evidence",
    ]
    with csv_path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for row in records:
            item = dict(row)
            item["issns"] = ", ".join(item.get("issns") or [])
            item["pdf_issn_candidates"] = ", ".join(item.get("pdf_issn_candidates") or [])
            item["author_orcids"] = ", ".join(item.get("author_orcids") or [])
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
        description="Resolve YearPass + UNRANKED journals; infer legacy publication type from local first-page metadata."
    )
    parser.add_argument("--report", type=Path, required=True, help="Previous Journal Curator XML report")
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--prefix", default="")
    parser.add_argument("--max-items", type=int, default=None, help="Optional small-batch test limit")
    parser.add_argument("--skip-items", type=int, default=0, help="Skip an initial number of selected records")
    parser.add_argument("--delay", type=float, default=0.2, help="Delay between serial lookups in seconds")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    if not args.report.is_file():
        print(f"ERROR: report not found: {args.report}", file=sys.stderr)
        return 2

    try:
        audit = audit_unranked_records(args.report)
        all_records = audit["selected_journal_records"]
        if args.skip_items < 0:
            raise ValueError("--skip-items must be >= 0")
        records = all_records[args.skip_items:]
        if args.max_items is not None and args.max_items < 1:
            raise ValueError("--max-items must be >= 1")
        if args.delay < 0:
            raise ValueError("--delay must be >= 0")
        prefix = args.prefix or f"scimago_resolution_{dt.datetime.now().strftime('%Y%m%d_%H%M%S')}"
        checkpoint = args.output_dir / f"{prefix}_checkpoint.jsonl"
        output_files = [
            args.output_dir / f"{prefix}.json",
            args.output_dir / f"{prefix}.csv",
            args.output_dir / f"{prefix}_manual_review_suggestions.csv",
            checkpoint,
        ]
        collisions = [path for path in output_files if path.exists()]
        if collisions:
            raise FileExistsError(
                "Resolver output already exists; choose a new --prefix: "
                + ", ".join(str(path) for path in collisions)
            )
        results = resolve_records(
            records,
            api_key=os.environ.get("SCOPUS_API_KEY", ""),
            output_checkpoint=checkpoint,
            delay_seconds=args.delay,
            max_items=args.max_items,
        )
        processed_count = sum(
            row.get("scimago_resolution_status") in {"candidate_found_review_required", "unresolved"}
            for row in results
        )
        summary = dict(audit["summary"])
        summary.update({
            "selected": len(all_records),
            "skipped": min(args.skip_items, len(all_records)),
            "skipped_by_offset": min(args.skip_items, len(all_records)),
            "remaining_after_skip": len(records),
            "selected_for_run": len(results),
            "skipped_by_max_items": max(0, len(records) - len(results)),
            "processed": processed_count,
            "candidate_found": sum(x.get("scimago_resolution_status") == "candidate_found_review_required" for x in results),
            "unresolved": sum(x.get("scimago_resolution_status") == "unresolved" for x in results),
            "manual_overrides_modified": False,
            "source_report_modified": False,
            "pdfs_modified": False,
        })
        paths = write_reports(results, args.output_dir, prefix, selection_summary=summary)
        print(json.dumps({
            **summary,
            "outputs": {key: str(value) for key, value in paths.items()},
            "checkpoint": str(checkpoint),
        }, ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError, ET.ParseError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
