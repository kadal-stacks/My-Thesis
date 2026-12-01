from __future__ import annotations

"""Deterministic, threaded evidence-candidate extraction from curated PDF page text.

This is a staging tool: it does not call an LLM, modify source text, or insert
records into Thesis Copilot's evidence table. Every candidate remains unverified.
"""

import argparse
import concurrent.futures
import csv
import datetime as dt
import hashlib
import json
import re
import sqlite3
import sys
import xml.etree.ElementTree as ET
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple


ROOT = Path(__file__).resolve().parents[3]
DEFAULT_DB = ROOT / "01_Literature" / "index" / "thesis_copilot.sqlite3"
DEFAULT_PROFILE = Path(__file__).resolve().parents[1] / "config" / "evidence_profile_aws_soft_sensor_v1.json"
DEFAULT_OUTPUT_DIR = ROOT / "01_Literature" / "evidence" / "candidates"
SCHEMA_VERSION = "1.0"
VALID_EVIDENCE_TYPES = {
    "direct_quote", "numerical_finding", "methodology", "research_result",
    "limitation", "supporting_statement", "contradictory_finding",
    "research_gap_candidate",
}


def norm_text(value: str) -> str:
    value = (value or "").lower()
    value = re.sub(r"[^a-z0-9]+", " ", value)
    return re.sub(r"\s+", " ", value).strip()


def _node_text(paper: ET.Element, name: str) -> str:
    return (paper.findtext(name) or "").strip()


def read_curator_sources(report_path: Path, include_non_journal: bool = False) -> List[Dict[str, Any]]:
    """Select YearPass + PASS records from a Curator XML report."""
    root = ET.parse(report_path).getroot()
    selected: List[Dict[str, Any]] = []
    for paper in root.findall("./Papers/Paper"):
        status = (paper.attrib.get("status") or "").upper()
        if status != "PASS" or _node_text(paper, "YearPass").lower() != "true":
            continue

        venue = (_node_text(paper, "VenueCategory") or "UNKNOWN").upper()
        if not include_non_journal and venue != "JOURNAL":
            continue

        filename = _node_text(paper, "Filename")
        if not filename:
            continue
        digest = _node_text(paper, "SourceSHA256").lower()
        if digest and not re.fullmatch(r"[0-9a-f]{64}", digest):
            digest = ""

        selected.append({
            "filename": filename,
            "file_path": _node_text(paper, "FilePath"),
            "source_sha256": digest,
            "source_id": f"sha256:{digest}" if digest else "",
            "year": _node_text(paper, "Year"),
            "title": _node_text(paper, "Title"),
            "authors": _node_text(paper, "Authors"),
            "doi": _node_text(paper, "DOI"),
            "journal_title": _node_text(paper, "JournalTitle"),
            "publisher": _node_text(paper, "Publisher"),
            "issns": [x.strip() for x in _node_text(paper, "ISSNs").split(",") if x.strip()],
            "curator_status": status,
            "venue_category": venue,
            "scimago_quartile": _node_text(paper, "ScimagoQuartile"),
            "scimago_match_method": _node_text(paper, "ScimagoMatchMethod"),
        })
    return selected


def _readonly_connection(db_path: Path) -> sqlite3.Connection:
    uri = db_path.resolve().as_uri() + "?mode=ro"
    conn = sqlite3.connect(uri, uri=True, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only=ON")
    conn.execute("PRAGMA busy_timeout=10000")
    return conn


def _normalized_path(value: str) -> str:
    raw = (value or "").replace("\\", "/").strip()
    if not raw:
        return ""
    win = PureWindowsPath(raw)
    posix = PurePosixPath(raw)
    if win.is_absolute() or posix.is_absolute():
        raw = win.name if win.is_absolute() else posix.name
    return str(PurePosixPath(raw))


def resolve_source(
    conn: sqlite3.Connection,
    curator_record: Dict[str, Any],
    include_review_required: bool = False,
) -> Tuple[Optional[Dict[str, Any]], str]:
    """Resolve by full source hash first; use filename/path only for legacy XML."""
    source_id = curator_record.get("source_id") or ""
    rows: List[sqlite3.Row] = []
    identity_method = ""

    if source_id:
        row = conn.execute(
            """SELECT source_id,sha256,filename,source_relative_path,quality_status,
                      metadata_verification_status,metadata_candidate_json
               FROM sources WHERE source_id=?""",
            (source_id,),
        ).fetchone()
        if row is None:
            return None, "source_hash_not_in_database"
        rows = [row]
        identity_method = "sha256_exact"
    else:
        rows = conn.execute(
            """SELECT source_id,sha256,filename,source_relative_path,quality_status,
                      metadata_verification_status,metadata_candidate_json
               FROM sources WHERE filename=?""",
            (curator_record["filename"],),
        ).fetchall()
        report_path = _normalized_path(curator_record.get("file_path", ""))
        if report_path:
            exact_path = [
                row for row in rows
                if _normalized_path(str(row["source_relative_path"] or "")) == report_path
            ]
            if exact_path:
                rows = exact_path
        if len(rows) != 1:
            return None, "legacy_identity_ambiguous_or_missing"
        identity_method = "legacy_unique_filename_path"

    if len(rows) != 1:
        return None, "source_identity_ambiguous"

    row = rows[0]
    quality = str(row["quality_status"] or "not_assessed")
    if quality == "fail":
        return None, "source_quality_fail"
    if quality == "review_required" and not include_review_required:
        return None, "source_quality_review_required_opt_in_needed"
    if quality != "pass" and not (quality == "review_required" and include_review_required):
        return None, "source_quality_not_pass"

    return {
        "source_id": row["source_id"],
        "source_sha256": row["sha256"],
        "filename": row["filename"],
        "source_relative_path": row["source_relative_path"] or "",
        "quality_status": quality,
        "metadata_verification_status": row["metadata_verification_status"] or "candidate",
        "metadata_candidate_json": row["metadata_candidate_json"] or "{}",
    }, identity_method


def load_profile(profile_path: Path) -> Dict[str, Any]:
    profile = json.loads(profile_path.read_text(encoding="utf-8"))
    categories = profile.get("categories")
    if not isinstance(categories, list) or not categories:
        raise ValueError("Evidence profile must contain a non-empty 'categories' array")
    for category in categories:
        if not category.get("category_id") or not isinstance(category.get("phrases"), list):
            raise ValueError("Each category requires category_id and phrases[]")
        evidence_type = category.get("evidence_type", "supporting_statement")
        if evidence_type not in VALID_EVIDENCE_TYPES:
            raise ValueError(f"Unsupported evidence_type in profile: {evidence_type}")
        category["evidence_type"] = evidence_type
    return profile


def split_page_passages(page_text: str, max_chars: int = 1600) -> List[str]:
    """Create bounded passages while preserving text content after whitespace normalization."""
    raw_blocks = re.split(r"\n\s*\n+", (page_text or "").strip())
    blocks: List[str] = []
    pending = ""

    for raw in raw_blocks:
        cleaned = re.sub(r"\s+", " ", raw).strip()
        if not cleaned:
            continue
        if pending:
            pending = (pending + " " + cleaned).strip()
            if len(pending) >= 180:
                blocks.append(pending)
                pending = ""
        elif len(cleaned) < 60:
            pending = cleaned
        else:
            blocks.append(cleaned)

    if pending:
        if blocks:
            blocks[-1] = (blocks[-1] + " " + pending).strip()
        else:
            blocks.append(pending)

    passages: List[str] = []
    for block in blocks:
        if len(block) <= max_chars:
            passages.append(block)
            continue
        # Sentence windows preserve sentence order and provide readable excerpts.
        sentences = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9(])", block)
        current = ""
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
            if current and len(current) + len(sentence) + 1 > max_chars:
                passages.append(current)
                current = sentence
            else:
                current = (current + " " + sentence).strip()
        if current:
            passages.append(current)
    return [item for item in passages if len(item) >= 60]


def score_passage(passage: str, category: Dict[str, Any]) -> Dict[str, Any]:
    normalized = " " + norm_text(passage) + " "
    matches = []
    seen_normalized: set[str] = set()
    for phrase in category.get("phrases", []):
        original = str(phrase)
        needle = norm_text(original)
        if needle and needle not in seen_normalized and f" {needle} " in normalized:
            matches.append(original)
            seen_normalized.add(needle)
    unique = matches
    return {
        "matched_terms": unique,
        "match_score": round(sum(float(category.get("phrase_weights", {}).get(term, 1.0)) for term in unique), 3),
    }


def _candidate_id(source_id: str, page_number: int, category_id: str, excerpt: str) -> str:
    payload = "|".join([source_id, str(page_number), category_id, norm_text(excerpt)])
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def process_one_source(
    db_path: Path,
    curator_record: Dict[str, Any],
    profile: Dict[str, Any],
    max_per_source_category: int,
    max_passage_chars: int,
    include_review_required: bool,
) -> Dict[str, Any]:
    conn = _readonly_connection(db_path)
    try:
        source, identity_method = resolve_source(conn, curator_record, include_review_required)
        if source is None:
            return {"source": curator_record, "identity_method": identity_method, "candidates": [], "error": identity_method}

        pages = conn.execute(
            """SELECT page_number,text FROM pages
               WHERE source_id=? ORDER BY page_number ASC""",
            (source["source_id"],),
        ).fetchall()

        metadata = {}
        try:
            metadata = json.loads(source["metadata_candidate_json"] or "{}")
        except (TypeError, ValueError):
            metadata = {}

        candidates: List[Dict[str, Any]] = []
        for page in pages:
            page_number = int(page["page_number"])
            for passage in split_page_passages(str(page["text"] or ""), max_chars=max_passage_chars):
                for category in profile["categories"]:
                    category_id = category["category_id"]
                    score = score_passage(passage, category)
                    if not score["matched_terms"]:
                        continue
                    candidate_id = _candidate_id(source["source_id"], page_number, category_id, passage)
                    candidates.append({
                        "schema_version": SCHEMA_VERSION,
                        "candidate_id": candidate_id,
                        "source_id": source["source_id"],
                        "source_sha256": source["source_sha256"],
                        "filename": source["filename"],
                        "source_relative_path": source["source_relative_path"],
                        "publication_year": curator_record.get("year", ""),
                        "title": curator_record.get("title") or metadata.get("pdf_metadata_title") or source["filename"],
                        "authors": curator_record.get("authors", ""),
                        "doi": curator_record.get("doi", ""),
                        "journal_title": curator_record.get("journal_title", ""),
                        "scimago_quartile": curator_record.get("scimago_quartile", ""),
                        "scimago_match_method": curator_record.get("scimago_match_method", ""),
                        "curator_status": curator_record.get("curator_status", ""),
                        "identity_match_method": identity_method,
                        "source_quality_status": source["quality_status"],
                        "metadata_verification_status": source["metadata_verification_status"],
                        "page_number": page_number,
                        "evidence_profile_category": category_id,
                        "category_label": category.get("label", category_id),
                        "evidence_type": category["evidence_type"],
                        "matched_terms": score["matched_terms"],
                        "match_score": score["match_score"],
                        "source_excerpt": passage,
                        "extracted_finding": None,
                        "researcher_interpretation": None,
                        "verification_status": "unverified",
                    })

        # Keep the strongest matches per source/topic rather than the first
        # occurrences in PDF reading order.
        by_category: Dict[str, List[Dict[str, Any]]] = {}
        for candidate in candidates:
            by_category.setdefault(candidate["evidence_profile_category"], []).append(candidate)
        bounded: List[Dict[str, Any]] = []
        for category_id, rows in by_category.items():
            rows.sort(key=lambda row: (-row["match_score"], row["page_number"], row["candidate_id"]))
            bounded.extend(rows[:max_per_source_category])

        return {"source": curator_record, "identity_match_method": identity_method, "candidates": bounded, "error": ""}
    finally:
        conn.close()


def run_extraction(
    db_path: Path,
    curator_sources: List[Dict[str, Any]],
    profile: Dict[str, Any],
    workers: int = 2,
    max_per_source_category: int = 4,
    max_passage_chars: int = 1600,
    include_review_required: bool = False,
    checkpoint_path: Optional[Path] = None,
    resume_from_checkpoint: Optional[Path] = None,
) -> Tuple[List[Dict[str, Any]], List[Dict[str, str]]]:
    if workers < 1 or workers > 8:
        raise ValueError("--workers must be between 1 and 8")
    if max_per_source_category < 1:
        raise ValueError("--max-per-source-category must be >= 1")
    if max_passage_chars < 300:
        raise ValueError("--max-passage-chars must be >= 300")

    results: List[Dict[str, Any]] = []
    errors: List[Dict[str, str]] = []
    completed_keys: set[str] = set()
    if resume_from_checkpoint:
        if not resume_from_checkpoint.is_file():
            raise FileNotFoundError(f"Checkpoint not found: {resume_from_checkpoint}")
        with resume_from_checkpoint.open("r", encoding="utf-8") as handle:
            for line_number, line in enumerate(handle, 1):
                if not line.strip():
                    continue
                try:
                    item = json.loads(line)
                except json.JSONDecodeError as exc:
                    raise ValueError(
                        f"Invalid checkpoint JSON on line {line_number}: {exc}"
                    ) from exc
                if item.get("record_type") == "source_complete":
                    completed_keys.add(str(item.get("source_key", "")))
                    if item.get("error"):
                        errors.append({
                            "filename": str(item.get("filename", "")),
                            "error": str(item["error"]),
                        })
                elif item.get("record_type") == "candidate" and isinstance(item.get("candidate"), dict):
                    results.append(item["candidate"])

    def source_key(record: Dict[str, Any]) -> str:
        return str(record.get("source_id") or (
            str(record.get("file_path") or "") + "|" + str(record.get("filename") or "")
        ))

    pending_sources = [
        record for record in curator_sources
        if source_key(record) not in completed_keys
    ]
    if checkpoint_path:
        checkpoint_path.parent.mkdir(parents=True, exist_ok=True)
        if resume_from_checkpoint and checkpoint_path.resolve() != resume_from_checkpoint.resolve():
            raise ValueError("--checkpoint destination must be the same file as --resume-from-checkpoint")
        if not resume_from_checkpoint and checkpoint_path.exists():
            raise FileExistsError(
                f"Checkpoint already exists: {checkpoint_path}. Use --resume-from-checkpoint to continue it."
            )

    # Each worker creates its own read-only SQLite connection. No worker writes
    # to SQLite; the main thread alone appends candidate and source-complete
    # checkpoint records as each source finishes.
    checkpoint_handle = checkpoint_path.open("a", encoding="utf-8", newline="\n") if checkpoint_path else None
    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=workers, thread_name_prefix="evidence") as pool:
            futures = {
                pool.submit(
                    process_one_source,
                    db_path,
                    record,
                    profile,
                    max_per_source_category,
                    max_passage_chars,
                    include_review_required,
                ): record
                for record in pending_sources
            }
            for future in concurrent.futures.as_completed(futures):
                source_record = futures[future]
                key = source_key(source_record)
                try:
                    result = future.result()
                    source_candidates = result["candidates"]
                    source_error = result["error"]
                except Exception as exc:
                    source_candidates = []
                    source_error = f"{type(exc).__name__}: {exc}"
                if source_error:
                    errors.append({
                        "filename": source_record.get("filename", ""),
                        "error": source_error,
                    })
                results.extend(source_candidates)

                if checkpoint_handle:
                    for candidate in source_candidates:
                        checkpoint_handle.write(json.dumps({
                            "record_type": "candidate",
                            "candidate": candidate,
                        }, ensure_ascii=False, sort_keys=True) + "\n")
                    checkpoint_handle.write(json.dumps({
                        "record_type": "source_complete",
                        "source_key": key,
                        "filename": source_record.get("filename", ""),
                        "candidate_count": len(source_candidates),
                        "error": source_error,
                    }, ensure_ascii=False, sort_keys=True) + "\n")
                    checkpoint_handle.flush()
    finally:
        if checkpoint_handle:
            checkpoint_handle.close()

    # Stable output order and deterministic candidate de-duplication.
    unique = {row["candidate_id"]: row for row in results}
    ordered = sorted(
        unique.values(),
        key=lambda row: (
            row["filename"], row["page_number"], row["evidence_profile_category"],
            -row["match_score"], row["candidate_id"],
        ),
    )
    return ordered, errors


def write_outputs(
    candidates: List[Dict[str, Any]],
    errors: List[Dict[str, str]],
    output_dir: Path,
    prefix: str,
    workers: int,
    profile: Dict[str, Any],
    checkpoint_path: Optional[Path] = None,
    eligible_source_count: Optional[int] = None,
) -> Dict[str, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    jsonl_path = output_dir / f"{prefix}.jsonl"
    csv_path = output_dir / f"{prefix}.csv"
    summary_path = output_dir / f"{prefix}_summary.json"

    with jsonl_path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in candidates:
            handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")

    fields = [
        "candidate_id", "source_id", "source_sha256", "filename", "publication_year",
        "title", "authors", "doi", "journal_title", "scimago_quartile",
        "scimago_match_method", "curator_status", "identity_match_method",
        "source_quality_status", "metadata_verification_status", "page_number",
        "evidence_profile_category", "category_label", "evidence_type",
        "matched_terms", "match_score", "source_excerpt", "verification_status",
    ]
    with csv_path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for row in candidates:
            item = dict(row)
            item["matched_terms"] = "; ".join(item.get("matched_terms") or [])
            writer.writerow(item)

    summary = {
        "schema_version": SCHEMA_VERSION,
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "profile_name": profile.get("profile_name", ""),
        "worker_type": "ThreadPoolExecutor",
        "workers": workers,
        "eligible_source_count": eligible_source_count,
        "sources_with_candidates": len({row["filename"] for row in candidates}),
        "candidate_count": len(candidates),
        "candidate_counts_by_category": {},
        "candidate_counts_by_source": {},
        "error_count": len(errors),
        "errors": errors,
        "staging_only": True,
        "sqlite_modified": False,
        "verification_status": "unverified",
        "outputs": {
            "jsonl": str(jsonl_path),
            "csv": str(csv_path),
            "checkpoint": str(checkpoint_path) if checkpoint_path else "",
        },
    }
    for row in candidates:
        category = row["evidence_profile_category"]
        summary["candidate_counts_by_category"][category] = summary["candidate_counts_by_category"].get(category, 0) + 1
        filename = row["filename"]
        summary["candidate_counts_by_source"][filename] = summary["candidate_counts_by_source"].get(filename, 0) + 1
    summary["curator_eligible_source_count"] = len(summary["candidate_counts_by_source"])
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"jsonl": jsonl_path, "csv": csv_path, "summary": summary_path}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Extract ranked evidence candidates from Curator PASS sources and existing SQLite page text."
    )
    parser.add_argument("--curator-report", type=Path, required=True, help="Curator XML report with SourceSHA256 fields")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB, help="Existing Thesis Copilot SQLite database")
    parser.add_argument("--profile", type=Path, default=DEFAULT_PROFILE)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--prefix", default="")
    parser.add_argument("--workers", type=int, default=2, help="Read-only worker threads (default: 2; max: 8)")
    parser.add_argument("--max-per-source-category", type=int, default=4)
    parser.add_argument("--max-passage-chars", type=int, default=1600)
    parser.add_argument("--max-sources", type=int, default=None, help="Optional small-batch smoke test")
    parser.add_argument("--resume-from-checkpoint", type=Path, default=None, help="Resume from a prior JSONL checkpoint")
    parser.add_argument("--include-non-journal", action="store_true", help="Also include curator-PASS non-journal sources")
    parser.add_argument("--include-review-required", action="store_true", help="Explicitly include review_required page text")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if not args.curator_report.is_file():
            raise FileNotFoundError(f"Curator report not found: {args.curator_report}")
        if not args.db.is_file():
            raise FileNotFoundError(f"SQLite database not found: {args.db}")
        profile = load_profile(args.profile)
        sources = read_curator_sources(args.curator_report, include_non_journal=args.include_non_journal)
        if args.max_sources is not None:
            if args.max_sources < 1:
                raise ValueError("--max-sources must be >= 1")
            sources = sources[:args.max_sources]
        prefix = args.prefix or f"evidence_candidates_{dt.datetime.now().strftime('%Y%m%d_%H%M%S')}"
        checkpoint = args.resume_from_checkpoint or (args.output_dir / f"{prefix}_checkpoint.jsonl")
        candidates, errors = run_extraction(
            args.db,
            sources,
            profile,
            workers=args.workers,
            max_per_source_category=args.max_per_source_category,
            max_passage_chars=args.max_passage_chars,
            include_review_required=args.include_review_required,
            checkpoint_path=checkpoint,
            resume_from_checkpoint=args.resume_from_checkpoint,
        )
        outputs = write_outputs(
            candidates, errors, args.output_dir, prefix, args.workers, profile,
            checkpoint_path=checkpoint,
            eligible_source_count=len(sources),
        )
        print(json.dumps({
            "curator_eligible_sources": len(sources),
            "candidate_count": len(candidates),
            "worker_type": "ThreadPoolExecutor",
            "workers": args.workers,
            "errors": len(errors),
            "outputs": {key: str(value) for key, value in outputs.items()},
            "checkpoint_resumed": bool(args.resume_from_checkpoint),
            "staging_only": True,
            "sqlite_modified": False,
            "pdfs_reextracted": False,
            "verification_status": "unverified",
        }, ensure_ascii=False, indent=2))
        return 1 if errors else 0
    except (OSError, ValueError, KeyError, sqlite3.Error, ET.ParseError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
