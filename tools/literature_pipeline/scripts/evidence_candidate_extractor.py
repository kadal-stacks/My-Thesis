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
CHECKPOINT_SCHEMA_VERSION = "2.0"
VALID_EVIDENCE_TYPES = {
    "direct_quote", "numerical_finding", "methodology", "research_result",
    "limitation", "supporting_statement", "contradictory_finding",
    "research_gap_candidate",
}
VALID_VENUE_CATEGORIES = {
    "JOURNAL", "CONFERENCE_PROCEEDINGS", "PREPRINT_OR_REPOSITORY",
    "THESIS_OR_REPORT", "UNKNOWN",
}


def norm_text(value: str) -> str:
    value = (value or "").lower()
    value = re.sub(r"[^a-z0-9]+", " ", value)
    return re.sub(r"\s+", " ", value).strip()


def _node_text(paper: ET.Element, name: str) -> str:
    return (paper.findtext(name) or "").strip()


def classify_legacy_venue(
    filename: str = "",
    journal_title: str = "",
    source_type: str = "",
    publication_type: str = "",
    container_title: str = "",
    conference_name: str = "",
    venue_title: str = "",
) -> str:
    """Conservatively infer publication type from typed metadata, not filename/ISSN."""
    raw_type = norm_text(f"{source_type} {publication_type}")
    names = norm_text(" ".join((journal_title, container_title, conference_name, venue_title)))
    if re.search(r"\b(thesis|dissertation|technical report|research report)\b", raw_type):
        return "THESIS_OR_REPORT"
    if re.search(r"\b(preprint|posted content|repository|arxiv|ssrn|biorxiv)\b", raw_type):
        return "PREPRINT_OR_REPOSITORY"
    if re.search(r"\b(proceedings(?: article| paper| series)?|conference paper|conference proceedings|conference|workshop paper|symposium paper|congress paper)\b", raw_type):
        return "CONFERENCE_PROCEEDINGS"
    if conference_name or re.search(r"\b(conference|proceedings|symposium|workshop|congress)\b", names):
        return "CONFERENCE_PROCEEDINGS"
    if re.search(r"\b(journal article|journal|periodical)\b", raw_type):
        return "JOURNAL"
    if journal_title:
        return "JOURNAL"
    if re.search(r"\b(journal|jurnal)\b", names):
        return "JOURNAL"
    if re.search(r"\b(thesis|dissertation|technical report|research report)\b", names):
        return "THESIS_OR_REPORT"
    if re.search(r"\b(preprint|arxiv|ssrn|biorxiv)\b", names):
        return "PREPRINT_OR_REPOSITORY"
    return "UNKNOWN"


def audit_curator_report(report_path: Path, include_non_journal: bool = False) -> Dict[str, Any]:
    """Audit selection and classify only missing legacy venue fields conservatively."""
    root = ET.parse(report_path).getroot()
    selected: List[Dict[str, Any]] = []
    excluded: List[Dict[str, str]] = []
    papers = root.findall("./Papers/Paper")
    status_counts: Dict[str, int] = {}
    venue_counts: Dict[str, int] = {}
    yearpass_true_count = 0
    curator_pass_count = 0
    missing_venue_count = 0
    inferred_venue_count = 0
    non_journal_opt_in_count = 0

    for paper in papers:
        status = (paper.attrib.get("status") or "").upper()
        status_counts[status or "<MISSING>"] = status_counts.get(status or "<MISSING>", 0) + 1
        year_pass = _node_text(paper, "YearPass").lower() == "true"
        if year_pass:
            yearpass_true_count += 1
        if status == "PASS":
            curator_pass_count += 1

        filename = _node_text(paper, "Filename")
        raw_venue = _node_text(paper, "VenueCategory").upper()
        venue_missing = not raw_venue
        if venue_missing:
            missing_venue_count += 1
            venue = classify_legacy_venue(
                filename,
                _node_text(paper, "JournalTitle"),
                publication_type=_node_text(paper, "PublicationType"),
                container_title=_node_text(paper, "ContainerTitle"),
                conference_name=_node_text(paper, "ConferenceName"),
                venue_title=_node_text(paper, "VenueTitle"),
            )
            if venue != "UNKNOWN":
                inferred_venue_count += 1
        else:
            venue = raw_venue if raw_venue in VALID_VENUE_CATEGORIES else "UNKNOWN"
        venue_counts[venue] = venue_counts.get(venue, 0) + 1
        if (
            status == "PASS"
            and year_pass
            and venue in {"CONFERENCE_PROCEEDINGS", "PREPRINT_OR_REPOSITORY", "THESIS_OR_REPORT"}
        ):
            non_journal_opt_in_count += 1

        if status != "PASS":
            excluded.append({"filename": filename, "reason": "curator_status_not_pass"})
            continue
        if not year_pass:
            excluded.append({"filename": filename, "reason": "yearpass_false"})
            continue
        if venue == "UNKNOWN":
            excluded.append({"filename": filename, "reason": "unknown_venue_unclassified"})
            continue
        if not include_non_journal and venue != "JOURNAL":
            reason = (
                "conference_venue_default_excluded"
                if venue == "CONFERENCE_PROCEEDINGS"
                else "non_journal_venue_default_excluded"
            )
            excluded.append({"filename": filename, "reason": reason})
            continue

        if not filename:
            excluded.append({"filename": "", "reason": "missing_filename"})
            continue
        raw_digest = _node_text(paper, "SourceSHA256").lower()
        digest = raw_digest if re.fullmatch(r"[0-9a-f]{64}", raw_digest) else ""

        selected.append({
            "filename": filename,
            "file_path": _node_text(paper, "FilePath"),
            "source_sha256": digest,
            "source_id": f"sha256:{digest}" if digest else "",
            "source_hash_present": bool(raw_digest),
            "source_hash_invalid": bool(raw_digest and not digest),
            "year": _node_text(paper, "Year"),
            "title": _node_text(paper, "Title"),
            "authors": _node_text(paper, "Authors"),
            "doi": _node_text(paper, "DOI"),
            "journal_title": _node_text(paper, "JournalTitle"),
            "publisher": _node_text(paper, "Publisher"),
            "publication_type": _node_text(paper, "PublicationType"),
            "container_title": _node_text(paper, "ContainerTitle"),
            "conference_name": _node_text(paper, "ConferenceName"),
            "venue_title": _node_text(paper, "VenueTitle"),
            "venue_evidence": _node_text(paper, "VenueEvidence"),
            "venue_category": venue,
            "issns": [x.strip() for x in _node_text(paper, "ISSNs").split(",") if x.strip()],
            "curator_status": status,
            "venue_metadata_missing": venue_missing,
            "scimago_quartile": _node_text(paper, "ScimagoQuartile"),
            "scimago_match_method": _node_text(paper, "ScimagoMatchMethod"),
        })
    return {
        "selected_sources": selected,
        "excluded_records": excluded,
        "summary": {
            "total_curator_records": len(papers),
            "curator_status_counts": status_counts,
            "yearpass_true_count": yearpass_true_count,
            "curator_pass_count": curator_pass_count,
            "venue_category_counts": venue_counts,
            "venue_metadata_missing_count": missing_venue_count,
            "venue_metadata_inferred_count": inferred_venue_count,
            "include_non_journal": include_non_journal,
            "records_classified_as_conference": venue_counts.get("CONFERENCE_PROCEEDINGS", 0),
            "records_classified_as_unknown": venue_counts.get("UNKNOWN", 0),
            "records_classified_as_non_journal": sum(
                venue_counts.get(category, 0)
                for category in ("CONFERENCE_PROCEEDINGS", "PREPRINT_OR_REPOSITORY", "THESIS_OR_REPORT")
            ),
            "classified_conference_records": venue_counts.get("CONFERENCE_PROCEEDINGS", 0),
            "conference_records_excluded_from_default_evidence": venue_counts.get("CONFERENCE_PROCEEDINGS", 0),
            "unknown_venue_records_excluded": venue_counts.get("UNKNOWN", 0),
            "non_journal_sources_require_opt_in": non_journal_opt_in_count,
            "non_journal_sources_included_by_opt_in": sum(
                1 for source in selected if source["venue_category"] != "JOURNAL"
            ) if include_non_journal else 0,
        },
    }


def read_curator_sources(report_path: Path, include_non_journal: bool = False) -> List[Dict[str, Any]]:
    """Compatibility wrapper returning selected Curator records."""
    return audit_curator_report(report_path, include_non_journal)["selected_sources"]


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

    if curator_record.get("source_hash_invalid"):
        return None, "source_hash_invalid"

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


def qualify_curator_sources(
    db_path: Path,
    curator_sources: List[Dict[str, Any]],
    include_review_required: bool = False,
) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """Preflight exact source identity and quality before counting eligible inputs."""
    eligible: List[Dict[str, Any]] = []
    excluded_identity: List[Dict[str, str]] = []
    excluded_quality: List[Dict[str, str]] = []
    identity_counts: Dict[str, int] = {}
    quality_counts: Dict[str, int] = {}
    conn = _readonly_connection(db_path)
    try:
        for record in curator_sources:
            source, method = resolve_source(conn, record, include_review_required)
            if source is None:
                identity = method in {
                    "source_hash_invalid", "source_hash_not_in_database",
                    "legacy_identity_ambiguous_or_missing", "source_identity_ambiguous",
                }
                if identity:
                    identity_counts[method] = identity_counts.get(method, 0) + 1
                    excluded_identity.append({"filename": record.get("filename", ""), "reason": method})
                else:
                    quality_counts[method] = quality_counts.get(method, 0) + 1
                    excluded_quality.append({"filename": record.get("filename", ""), "reason": method})
                continue
            qualified = dict(record)
            qualified.update(source)
            qualified["identity_match_method"] = method
            eligible.append(qualified)
    finally:
        conn.close()
    return eligible, {
        "excluded_source_identity_count": len(excluded_identity),
        "excluded_source_identity_counts": identity_counts,
        "excluded_source_identity_diagnostics": excluded_identity,
        "excluded_source_quality_count": len(excluded_quality),
        "excluded_source_quality_counts": quality_counts,
        "excluded_source_quality_diagnostics": excluded_quality,
    }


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
        try:
            minimum_matches = int(category.get("min_match_count", 1))
        except (TypeError, ValueError) as exc:
            raise ValueError("min_match_count must be a positive integer") from exc
        if minimum_matches < 1:
            raise ValueError("min_match_count must be a positive integer")
        required = category.get("required_any_phrases", [])
        if not isinstance(required, list) or any(not isinstance(value, str) or not value.strip() for value in required):
            raise ValueError("required_any_phrases must be a list of non-empty strings")
    return profile


def split_page_passages(
    page_text: str, max_chars: int = 1600, preserve_structural_boundaries: bool = False,
) -> List[str]:
    """Split page text into bounded literal excerpts, optionally preserving section headings."""
    text = page_text or ""
    if not text.strip():
        return []

    paragraph_spans: List[Tuple[int, int]] = []

    def append_normal_paragraph_spans(chunk_start: int, chunk_end: int) -> None:
        cursor = chunk_start
        for separator in re.compile(r"\n[ \t]*\n+").finditer(text, chunk_start, chunk_end):
            raw = text[cursor:separator.start()]
            left = len(raw) - len(raw.lstrip())
            right = len(raw.rstrip())
            if right > left:
                paragraph_spans.append((cursor + left, cursor + right))
            cursor = separator.end()
        raw = text[cursor:chunk_end]
        left = len(raw) - len(raw.lstrip())
        right = len(raw.rstrip())
        if right > left:
            paragraph_spans.append((cursor + left, cursor + right))

    if preserve_structural_boundaries:
        cursor = 0
        for line_match in re.finditer(r"(?m)^[ \t]*[^\r\n]+[ \t]*$", text):
            line = line_match.group().strip()
            is_boundary = (
                is_reference_section_heading(line)
                or is_appendix_section_heading(line)
                or bool(_METADATA_ONLY_RE.fullmatch(line))
                or bool(_REVIEWER_COMMENT_RE.match(line))
            )
            if not is_boundary:
                continue
            append_normal_paragraph_spans(cursor, line_match.start())
            paragraph_spans.append((line_match.start(), line_match.end()))
            cursor = line_match.end()
        append_normal_paragraph_spans(cursor, len(text))
    else:
        append_normal_paragraph_spans(0, len(text))

    groups: List[Tuple[int, int]] = []
    pending: Optional[Tuple[int, int]] = None
    for start, end in paragraph_spans:
        paragraph = text[start:end].strip()
        if preserve_structural_boundaries and is_structural_boundary_passage(paragraph):
            if pending is not None:
                groups.append(pending)
                pending = None
            groups.append((start, end))
            continue
        if pending is not None:
            pending = (pending[0], end)
            if end - pending[0] >= 180:
                groups.append(pending)
                pending = None
        elif end - start < 60:
            pending = (start, end)
        else:
            groups.append((start, end))
    if pending is not None:
        if groups:
            groups[-1] = (groups[-1][0], pending[1])
        else:
            groups.append(pending)

    passages: List[str] = []
    for start, end in groups:
        while end - start > max_chars:
            split_at = text.rfind(" ", start + max_chars // 2, start + max_chars)
            if split_at <= start:
                split_at = start + max_chars
            excerpt = text[start:split_at].strip()
            if len(excerpt) >= 60:
                passages.append(excerpt)
            start = split_at
            while start < end and text[start].isspace():
                start += 1
        excerpt = text[start:end].strip()
        if len(excerpt) >= 60 or (
            preserve_structural_boundaries and is_structural_boundary_passage(excerpt)
        ):
            passages.append(excerpt)
    return passages


def _first_nonempty_line(passage: str) -> str:
    for line in (passage or "").splitlines():
        value = line.strip()
        if value:
            return value
    return ""


_REFERENCE_HEADING_RE = re.compile(
    r"^(?:(?:\d+(?:\.\d+)*|[A-Z])(?:[.)])?\s+)?"
    r"(?:references|bibliography|literature cited|works cited|reference list)"
    r"\s*[:.]?\s*$",
    re.IGNORECASE,
)
_APPENDIX_HEADING_RE = re.compile(
    r"^(?:appendix(?:\s+[A-Z0-9]+)?|appendices|supplementary material|"
    r"supplementary information|supplemental material)\s*[:.]?\s*$",
    re.IGNORECASE,
)
_METADATA_ONLY_RE = re.compile(
    r"^(?:keywords?|index terms?|nomenclature|glossary|abbreviations?|"
    r"list of symbols|list of abbreviations|symbols and abbreviations)"
    r"\s*(?:[:—–-].*)?$",
    re.IGNORECASE,
)
_REVIEWER_COMMENT_RE = re.compile(
    r"^(?:reviewer\s*(?:#|no\.?|number)?\s*\d+|"
    r"comments? from (?:the )?reviewers?|reviewers?['’] comments?|"
    r"response to (?:the )?reviewers?|response to reviewer|"
    r"editor(?:ial)? comments?|associate editor comments?)"
    r"\s*[:—–-]?",
    re.IGNORECASE,
)
_METRIC_DEFINITION_RE = re.compile(
    r"\b(?:is|are|was|were)?\s*(?:defined as|calculated as|computed as|"
    r"formulated as|given by|denotes|refers to|measures?|quantifies?|"
    r"is the square root of|can be expressed as)\b",
    re.IGNORECASE,
)


def is_reference_section_heading(passage: str) -> bool:
    """Detect a standalone bibliography heading, not incidental body mentions."""
    return bool(_REFERENCE_HEADING_RE.fullmatch(_first_nonempty_line(passage)))


def is_appendix_section_heading(passage: str) -> bool:
    """Recognize appendices that may legitimately follow a reference section."""
    return bool(_APPENDIX_HEADING_RE.fullmatch(_first_nonempty_line(passage)))


def is_metadata_only_passage(passage: str) -> bool:
    """Detect keyword/index/glossary blocks by their explicit opening label."""
    return bool(_METADATA_ONLY_RE.match(_first_nonempty_line(passage)))


def is_reviewer_comment_passage(passage: str) -> bool:
    """Detect explicit editorial/reviewer labels without filtering ordinary critique."""
    return bool(_REVIEWER_COMMENT_RE.match(_first_nonempty_line(passage)))


def is_structural_boundary_passage(passage: str) -> bool:
    """Keep short structural headings visible to the page/section state machine."""
    first_line = _first_nonempty_line(passage)
    return bool(
        _REFERENCE_HEADING_RE.fullmatch(first_line)
        or _APPENDIX_HEADING_RE.fullmatch(first_line)
        or _METADATA_ONLY_RE.match(first_line)
        or _REVIEWER_COMMENT_RE.match(first_line)
        or _METRIC_DEFINITION_RE.search(passage or "")
    )


def is_metric_definition_passage(passage: str) -> bool:
    """Detect text defining or deriving a metric rather than reporting a result."""
    return bool(_METRIC_DEFINITION_RE.search(passage or ""))


def has_numeric_result_value(passage: str) -> bool:
    """Require a numeric literal for quantitative-result evidence."""
    return bool(re.search(r"(?<![A-Za-z])[-+]?\d+(?:[.,]\d+)?", passage or ""))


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

    required_phrases = [
        norm_text(value) for value in category.get("required_any_phrases", [])
        if norm_text(value)
    ]
    anchor_matches = [
        phrase for phrase in required_phrases if f" {phrase} " in normalized
    ]
    minimum_matches = int(category.get("min_match_count", 1))
    eligible = (
        len(matches) >= minimum_matches
        and (not required_phrases or bool(anchor_matches))
    )
    score = round(
        sum(float(category.get("phrase_weights", {}).get(term, 1.0)) for term in matches),
        3,
    )
    return {
        "matched_terms": matches if eligible else [],
        "detected_terms": matches,
        "required_anchor_matches": anchor_matches,
        "match_score": score if eligible else 0.0,
        "eligible": eligible,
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
        identity_method = curator_record.get("identity_match_method") or identity_method

        pages = conn.execute(
            """SELECT page_number,text FROM pages
               WHERE source_id=? ORDER BY page_number ASC""",
            (source["source_id"],),
        ).fetchall()
        if not pages:
            return {
                "source": curator_record,
                "identity_match_method": identity_method,
                "candidates": [],
                "error": "source_has_no_indexed_pages",
            }

        metadata = {}
        try:
            metadata = json.loads(source["metadata_candidate_json"] or "{}")
        except (TypeError, ValueError):
            metadata = {}

        candidates: List[Dict[str, Any]] = []
        structural_filters = profile.get("structural_filters") or {}
        preserve_structural_boundaries = any(bool(value) for value in structural_filters.values())
        in_reference_section = False
        for page in pages:
            page_number = int(page["page_number"])
            for passage in split_page_passages(
                str(page["text"] or ""), max_chars=max_passage_chars,
                preserve_structural_boundaries=preserve_structural_boundaries,
            ):
                if structural_filters.get("exclude_reference_sections", False):
                    if is_reference_section_heading(passage):
                        in_reference_section = True
                        continue
                    if (
                        in_reference_section
                        and structural_filters.get("resume_after_appendix_heading", True)
                        and is_appendix_section_heading(passage)
                    ):
                        in_reference_section = False
                    if in_reference_section:
                        continue

                if (
                    structural_filters.get("exclude_metadata_only_passages", False)
                    and is_metadata_only_passage(passage)
                ):
                    continue
                if (
                    structural_filters.get("exclude_reviewer_comments", False)
                    and is_reviewer_comment_passage(passage)
                ):
                    continue

                for category in profile["categories"]:
                    category_id = category["category_id"]
                    category_filters = category.get("retrieval_filters") or {}
                    if category_filters.get("require_numeric_value", False) and not has_numeric_result_value(passage):
                        continue
                    if (
                        category_filters.get("exclude_metric_definitions", False)
                        and is_metric_definition_passage(passage)
                    ):
                        continue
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



def _checkpoint_source_key(record: Dict[str, Any]) -> str:
    return str(record.get("source_id") or (
        str(record.get("file_path") or "") + "|" + str(record.get("filename") or "")
    ))


def _file_fingerprint_stat(path: Path) -> Optional[Dict[str, Any]]:
    try:
        stat = path.stat()
    except FileNotFoundError:
        return None
    return {
        "path": str(path.resolve()),
        "size_bytes": stat.st_size,
        "mtime_ns": stat.st_mtime_ns,
    }


def _checkpoint_fingerprint(
    db_path: Path,
    curator_sources: List[Dict[str, Any]],
    profile: Dict[str, Any],
    max_per_source_category: int,
    max_passage_chars: int,
    include_review_required: bool,
) -> str:
    """Bind resume data to the exact retrieval inputs and relevant DB snapshot."""
    source_records = [
        {"source_key": _checkpoint_source_key(record), "record": record}
        for record in curator_sources
    ]
    source_records.sort(key=lambda item: (
        item["source_key"],
        json.dumps(item["record"], ensure_ascii=False, sort_keys=True, default=str),
    ))
    database_state = {
        "main": _file_fingerprint_stat(db_path),
        "wal": _file_fingerprint_stat(Path(str(db_path) + "-wal")),
    }
    payload = {
        "checkpoint_schema_version": CHECKPOINT_SCHEMA_VERSION,
        "database": database_state,
        "curator_sources": source_records,
        "profile": profile,
        "max_per_source_category": max_per_source_category,
        "max_passage_chars": max_passage_chars,
        "include_review_required": include_review_required,
    }
    canonical = json.dumps(
        payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"), default=str,
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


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

    if resume_from_checkpoint and checkpoint_path is None:
        checkpoint_path = resume_from_checkpoint
    if checkpoint_path and resume_from_checkpoint and checkpoint_path.resolve() != resume_from_checkpoint.resolve():
        raise ValueError("--checkpoint destination must be the same file as --resume-from-checkpoint")

    expected_fingerprint = _checkpoint_fingerprint(
        db_path, curator_sources, profile, max_per_source_category,
        max_passage_chars, include_review_required,
    )
    results: List[Dict[str, Any]] = []
    errors: List[Dict[str, str]] = []
    completed_keys: set[str] = set()
    if resume_from_checkpoint:
        if not resume_from_checkpoint.is_file():
            raise FileNotFoundError(f"Checkpoint not found: {resume_from_checkpoint}")
        metadata_seen = False
        data_seen = False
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
                if item.get("record_type") == "run_metadata":
                    if metadata_seen or data_seen:
                        raise ValueError("Checkpoint run metadata must appear exactly once as the first record")
                    metadata_seen = True
                    if (
                        item.get("checkpoint_schema_version") != CHECKPOINT_SCHEMA_VERSION
                        or item.get("input_fingerprint") != expected_fingerprint
                    ):
                        raise ValueError(
                            "Checkpoint inputs do not match the current database, Curator sources, "
                            "evidence profile, or extraction parameters. Start a fresh run without "
                            "--resume-from-checkpoint; legacy checkpoints cannot be safely resumed."
                        )
                    continue
                data_seen = True
                if not metadata_seen:
                    raise ValueError(
                        "Checkpoint has no compatible run metadata and cannot be safely resumed. "
                        "Start a fresh run without --resume-from-checkpoint."
                    )
                if item.get("record_type") == "source_complete":
                    completed_keys.add(str(item.get("source_key", "")))
                    if item.get("error"):
                        errors.append({
                            "filename": str(item.get("filename", "")),
                            "error": str(item["error"]),
                        })
                elif item.get("record_type") == "candidate" and isinstance(item.get("candidate"), dict):
                    results.append(item["candidate"])
        if not metadata_seen:
            raise ValueError(
                "Checkpoint is empty or missing run metadata. Start a fresh run without "
                "--resume-from-checkpoint."
            )

    pending_sources = [
        record for record in curator_sources
        if _checkpoint_source_key(record) not in completed_keys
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
    if checkpoint_handle and not resume_from_checkpoint:
        checkpoint_handle.write(json.dumps({
            "record_type": "run_metadata",
            "checkpoint_schema_version": CHECKPOINT_SCHEMA_VERSION,
            "input_fingerprint": expected_fingerprint,
        }, sort_keys=True) + "\n")
        checkpoint_handle.flush()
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
                key = _checkpoint_source_key(source_record)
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
    audit_summary: Optional[Dict[str, Any]] = None,
    eligibility_summary: Optional[Dict[str, Any]] = None,
    sources_processed_count: int = 0,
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

    category_counts = {
        str(category["category_id"]): 0 for category in profile.get("categories", [])
    }
    summary = {
        "schema_version": SCHEMA_VERSION,
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "profile_name": profile.get("profile_name", ""),
        "worker_type": "ThreadPoolExecutor",
        "workers": workers,
        **(audit_summary or {}),
        **(eligibility_summary or {}),
        "eligible_source_count": eligible_source_count,
        "curator_eligible_source_count": eligible_source_count,
        "sources_processed_count": sources_processed_count,
        "sources_with_candidates": len({row["source_id"] for row in candidates}),
        "sources_processed_without_candidates": max(
            0, sources_processed_count - len({row["source_id"] for row in candidates}),
        ),
        "candidate_count": len(candidates),
        "candidate_counts_by_category": category_counts,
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
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"jsonl": jsonl_path, "csv": csv_path, "summary": summary_path}


def count_completed_sources(checkpoint_path: Path) -> int:
    if not checkpoint_path.is_file():
        return 0
    completed = set()
    with checkpoint_path.open("r", encoding="utf-8") as handle:
        for line in handle:
            try:
                item = json.loads(line)
            except json.JSONDecodeError:
                continue
            if item.get("record_type") == "source_complete":
                completed.add(str(item.get("source_key", "")))
    return len(completed)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Extract ranked evidence candidates from Curator PASS sources and existing SQLite page text."
    )
    parser.add_argument("--curator-report", type=Path, required=True, help="Curator XML report (legacy missing identity/venue fields are supported safely)")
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
        report_audit = audit_curator_report(
            args.curator_report, include_non_journal=args.include_non_journal,
        )
        selected_sources = report_audit["selected_sources"]
        sources, eligibility_summary = qualify_curator_sources(
            args.db, selected_sources,
            include_review_required=args.include_review_required,
        )
        excluded_counts: Dict[str, int] = {}
        for item in report_audit["excluded_records"]:
            reason = item["reason"]
            excluded_counts[reason] = excluded_counts.get(reason, 0) + 1
        report_summary = dict(report_audit["summary"])
        report_summary.update({
            "records_passing_yearpass": report_audit["summary"]["yearpass_true_count"],
            "records_with_curator_pass": report_audit["summary"]["curator_pass_count"],
            "records_classified_as_journal": report_audit["summary"]["venue_category_counts"].get("JOURNAL", 0),
            "records_classified_as_conference": report_audit["summary"]["records_classified_as_conference"],
            "records_classified_as_unknown": report_audit["summary"]["records_classified_as_unknown"],
            "records_excluded_missing_venue_metadata": excluded_counts.get("unknown_venue_unclassified", 0),
            "records_excluded_non_journal_venue": (
                excluded_counts.get("conference_venue_default_excluded", 0)
                + excluded_counts.get("non_journal_venue_default_excluded", 0)
            ),
            "records_excluded_curator_status": excluded_counts.get("curator_status_not_pass", 0),
            "records_excluded_yearpass": excluded_counts.get("yearpass_false", 0),
            "excluded_records_by_reason": excluded_counts,
            "excluded_records_diagnostics": report_audit["excluded_records"],
        })
        if args.max_sources is not None:
            if args.max_sources < 1:
                raise ValueError("--max-sources must be >= 1")
            sources_to_process = sources[:args.max_sources]
        else:
            sources_to_process = sources
        prefix = args.prefix or f"evidence_candidates_{dt.datetime.now().strftime('%Y%m%d_%H%M%S')}"
        checkpoint = args.resume_from_checkpoint or (args.output_dir / f"{prefix}_checkpoint.jsonl")
        for suffix in (".jsonl", ".csv", "_summary.json"):
            output_path = args.output_dir / f"{prefix}{suffix}"
            if output_path.exists():
                raise FileExistsError(f"Output already exists: {output_path}; choose a new --prefix")
        candidates, errors = run_extraction(
            args.db,
            sources_to_process,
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
            audit_summary=report_summary,
            eligibility_summary=eligibility_summary,
            sources_processed_count=count_completed_sources(checkpoint),
        )
        summary = json.loads(outputs["summary"].read_text(encoding="utf-8"))
        summary["checkpoint_resumed"] = bool(args.resume_from_checkpoint)
        summary["staging_only"] = True
        summary["sqlite_modified"] = False
        summary["pdfs_reextracted"] = False
        summary["verification_status"] = "unverified"
        outputs["summary"].write_text(
            json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8",
        )
        print(json.dumps({
            key: summary[key] for key in (
                "total_curator_records", "yearpass_true_count", "curator_pass_count",
                "records_passing_yearpass", "records_with_curator_pass",
                "records_classified_as_journal", "records_classified_as_conference",
                "records_classified_as_unknown", "records_classified_as_non_journal",
                "venue_category_counts", "venue_metadata_missing_count",
                "records_excluded_missing_venue_metadata", "excluded_source_identity_count",
                "conference_records_excluded_from_default_evidence", "unknown_venue_records_excluded",
                "non_journal_sources_require_opt_in", "non_journal_sources_included_by_opt_in",
                "include_non_journal", "excluded_source_quality_count", "eligible_source_count", "sources_processed_count",
                "sources_with_candidates", "candidate_count", "candidate_counts_by_category",
                "error_count", "workers", "checkpoint_resumed", "outputs",
                "staging_only", "sqlite_modified", "pdfs_reextracted", "verification_status",
            ) if key in summary
        }, ensure_ascii=False, indent=2))
        return 1 if errors else 0
    except (OSError, ValueError, KeyError, sqlite3.Error, ET.ParseError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
