from __future__ import annotations

"""Local-first Thesis Copilot CLI. Uses only the Python standard library."""

import argparse
import csv
import hashlib
import json
import re
import sqlite3
import sys
import uuid
import zipfile
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import Any
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape as xml_escape

APP_VERSION = "0.1.0"
SCHEMA_VERSION = 1
ROOT = Path(__file__).resolve().parents[3]
LIT = Path("01_Literature")
PROFILE = LIT / "index/profiling/manifest.json"
EXTRACTION = LIT / "index/extraction/extraction_manifest.json"
METADATA = LIT / "index/metadata/metadata_candidates.json"
EXTRACTED = LIT / "extracted/text"
QUALITY = LIT / "index/quality"
AUDIT_JSON = QUALITY / "extraction_quality.json"
DB_DEFAULT = LIT / "index/thesis_copilot.sqlite3"
TEMPLATE = Path("03_Proposal/Template Tugas Akhir UI.docx")
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
XML = "http://www.w3.org/XML/1998/namespace"
ET.register_namespace("w", W)

MATRIX_FIELDS = [
    "research_objective", "methodology", "sample_or_dataset", "variables_or_focus",
    "instruments_or_data_sources", "analysis_method", "main_findings", "limitations",
    "relevance_to_current_research"
]


def stamp() -> str:
    return datetime.now(timezone.utc).isoformat()


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s or "").strip()


def jdump(v: Any) -> str:
    return json.dumps(v, ensure_ascii=False, sort_keys=True)


def loadj(path: Path) -> Any:
    with path.open("r", encoding="utf-8-sig") as f:
        return json.load(f)


def writej(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def root_path(value: str | None) -> Path:
    p = Path(value).expanduser().resolve() if value else ROOT.resolve()
    if not p.is_dir():
        raise FileNotFoundError("Project root not found: " + str(p))
    return p


def safe_manifest_output(raw: str, extraction_dir: Path) -> Path:
    raw = str(raw or "").strip()
    if not raw:
        raise ValueError("empty output_file")
    win, posix = PureWindowsPath(raw), PurePosixPath(raw.replace("\\", "/"))
    base = extraction_dir.resolve()
    if win.is_absolute():
        candidate = base / win.name
    elif posix.is_absolute():
        candidate = base / posix.name
    else:
        if any(part in ("..", "") for part in posix.parts):
            raise ValueError("relative output path contains traversal")
        candidate = base.joinpath(*posix.parts)
    result = candidate.resolve()
    try:
        result.relative_to(base)
    except ValueError as exc:
        raise ValueError("resolved output escapes extraction directory") from exc
    if result == base:
        raise ValueError("resolved output is not a file path")
    return result


def jsonl(path: Path) -> tuple[list[dict[str, Any]], list[str]]:
    rows, errors = [], []
    try:
        with path.open("r", encoding="utf-8-sig") as f:
            for n, line in enumerate(f, 1):
                if not line.strip():
                    errors.append("line " + str(n) + ": blank")
                    continue
                try:
                    obj = json.loads(line)
                    if not isinstance(obj, dict):
                        raise ValueError("record is not an object")
                    rows.append(obj)
                except Exception as e:
                    errors.append("line " + str(n) + ": " + str(e))
    except OSError as e:
        errors.append(str(e))
    return rows, errors


def substantive(s: str) -> str:
    keep = []
    for line in (s or "").splitlines():
        line = norm(line)
        if line and not re.search(
            r"unauthenticated|downloaded\s+\d{1,2}/\d{1,2}/\d{2,4}|early access|"
            r"available online|published online|personal use only|all rights reserved",
            line, re.I
        ):
            keep.append(line)
    return "\n".join(keep)


def audit_document(item: dict[str, Any], outdir: Path) -> dict[str, Any]:
    filename = str(item.get("filename") or "")
    res = {
        "filename": filename, "status": "pass", "expected_pages": item.get("page_count"),
        "actual_records": 0, "total_chars": 0, "substantive_chars": 0,
        "empty_pages": [], "low_text_pages": [], "structural_issues": [],
        "content_warnings": [], "repeated_lines": [], "output_file": ""
    }
    try:
        path = safe_manifest_output(str(item.get("output_file") or ""), outdir)
        res["output_file"] = path.name
    except Exception as e:
        res["structural_issues"].append("unsafe_output_path: " + str(e))
        res["status"] = "fail"
        return res
    if not path.is_file():
        res["structural_issues"].append("missing_jsonl_output")
        res["status"] = "fail"
        return res
    rows, errors = jsonl(path)
    res["actual_records"] = len(rows)
    res["structural_issues"].extend("jsonl_parse_error: " + x for x in errors)
    nums, hashes, texts = [], set(), []
    for i, row in enumerate(rows, 1):
        page = row.get("page_number")
        if not isinstance(page, int) or isinstance(page, bool):
            res["structural_issues"].append("record " + str(i) + ": invalid_page_number")
            continue
        nums.append(page)
        page_hash = row.get("sha256")
        if not isinstance(page_hash, str) or not re.fullmatch(r"[0-9a-fA-F]{64}", page_hash):
            res["structural_issues"].append("page " + str(page) + ": missing_or_invalid_source_hash")
        else:
            hashes.add(page_hash.lower())
        text = row.get("text")
        if not isinstance(text, str):
            res["structural_issues"].append("page " + str(page) + ": text_not_string")
            text = ""
        texts.append(text)
        n = len(text.strip())
        res["total_chars"] += n
        res["substantive_chars"] += len(substantive(text))
        if n == 0:
            res["empty_pages"].append(page)
        elif n < 40:
            res["low_text_pages"].append(page)
    if len(nums) != len(set(nums)):
        res["structural_issues"].append("duplicate_page_numbers")
    expected = item.get("page_count")
    profile_expected = item.get("profile_page_count")
    if (
        isinstance(expected, int) and not isinstance(expected, bool) and
        isinstance(profile_expected, int) and not isinstance(profile_expected, bool) and
        expected != profile_expected
    ):
        res["structural_issues"].append(
            "profiling_extraction_page_count_mismatch: profile=" +
            str(profile_expected) + ", extraction=" + str(expected)
        )
    if not isinstance(expected, int) or isinstance(expected, bool) or expected < 1:
        res["structural_issues"].append("missing_or_invalid_expected_page_count")
    else:
        missing = sorted(set(range(1, expected + 1)) - set(nums))
        outside = sorted(x for x in set(nums) if x < 1 or x > expected)
        if missing:
            res["structural_issues"].append("missing_pages: " + ",".join(map(str, missing)))
        if outside:
            res["structural_issues"].append("out_of_range_pages: " + ",".join(map(str, outside)))
        if len(rows) != expected:
            res["structural_issues"].append("record_count_mismatch")
    extraction_hash = str(item.get("extraction_sha256", item.get("sha256")) or "").lower()
    expected_hash = str(item.get("sha256") or "").lower()
    profile_hash = str(item.get("profile_sha256") or "").lower()
    if item.get("profile_record_missing"):
        res["structural_issues"].append("missing_profiling_manifest_record")
    if not re.fullmatch(r"[0-9a-f]{64}", extraction_hash):
        res["structural_issues"].append("missing_or_invalid_extraction_manifest_sha256")
    if not re.fullmatch(r"[0-9a-f]{64}", profile_hash):
        res["structural_issues"].append("missing_or_invalid_profiling_manifest_sha256")
    if profile_hash and extraction_hash and profile_hash != extraction_hash:
        res["structural_issues"].append("profiling_extraction_manifest_hash_mismatch")
    if expected_hash and hashes and hashes != {expected_hash}:
        res["structural_issues"].append("manifest_page_hash_mismatch")
    elif expected_hash and not hashes:
        res["content_warnings"].append("page_hash_missing")

    line_pages: dict[str, set[int]] = {}
    for page, text in zip(nums, texts):
        for line in {norm(x).lower() for x in text.splitlines() if len(norm(x)) >= 18}:
            line_pages.setdefault(line, set()).add(page)
    repeated = [
        {"line": line[:160], "pages": sorted(pages), "occurrences": len(pages)}
        for line, pages in line_pages.items()
        if len(pages) >= 3 and len(pages) >= max(3, int(max(len(texts), 1) * 0.5))
    ]
    repeated.sort(key=lambda x: (-x["occurrences"], x["line"]))
    res["repeated_lines"] = repeated[:20]
    joined = "\n".join(texts)
    notices = len(re.findall(
        r"early access|available online|published online|unauthenticated|downloaded\s+\d",
        joined, re.I
    ))
    water = sum(len(x) for x in joined.splitlines() if re.search(
        r"unauthenticated|downloaded\s+\d", x, re.I
    ))
    total, sub = res["total_chars"], res["substantive_chars"]
    if res["empty_pages"]:
        res["content_warnings"].append("empty_pages_present")
    if res["low_text_pages"]:
        res["content_warnings"].append("low_text_pages_present")
    if total < 1200 and notices:
        res["content_warnings"].append("notice_dominated_short_document")
    if total and water >= 100 and water / total >= 0.35:
        res["content_warnings"].append("watermark_dominated_document")
    if len(repeated) >= 3:
        res["content_warnings"].append("repeated_boilerplate_across_pages")
    if total >= 500 and sub / total < 0.35 and notices:
        res["content_warnings"].append("low_substantive_text_ratio")
    res["status"] = "fail" if res["structural_issues"] else (
        "review_required" if res["content_warnings"] else "pass"
    )
    return res


def run_audit(root: Path, report_json: Path, report_csv: Path) -> dict[str, Any]:
    prof = loadj(root / PROFILE) if (root / PROFILE).is_file() else {}
    extraction = loadj(root / EXTRACTION)
    profiles = {str(x.get("filename")): x for x in prof.get("documents", [])}
    rows = []
    for item in extraction.get("documents", []):
        merged = dict(item)
        p = profiles.get(str(item.get("filename")), {})
        if merged.get("page_count") is None:
            merged["page_count"] = p.get("page_count")
        merged["profile_page_count"] = p.get("page_count")
        merged["profile_sha256"] = p.get("sha256")
        merged["extraction_sha256"] = item.get("sha256")
        merged["profile_record_missing"] = str(item.get("filename") or "") not in profiles
        merged["sha256"] = merged.get("sha256") or p.get("sha256")
        rows.append(audit_document(merged, root / EXTRACTED))
    present = {str(x.get("filename")) for x in extraction.get("documents", [])}
    for name, item in profiles.items():
        if name not in present:
            rows.append({
                "filename": name, "status": "fail", "expected_pages": item.get("page_count"),
                "actual_records": 0, "total_chars": 0, "substantive_chars": 0,
                "empty_pages": [], "low_text_pages": [],
                "structural_issues": ["missing_extraction_manifest_record"],
                "content_warnings": [], "repeated_lines": [], "output_file": ""
            })
    summary = {
        "documents": len(rows),
        "pass": sum(x["status"] == "pass" for x in rows),
        "review_required": sum(x["status"] == "review_required" for x in rows),
        "fail": sum(x["status"] == "fail" for x in rows)
    }
    payload = {
        "schema_version": "1.0", "generated_at": stamp(), "read_only": True,
        "source_pdfs_opened": False,
        "heuristic_thresholds": {
            "low_text_page_chars": 40, "short_notice_total_chars": 1200,
            "watermark_min_chars": 100, "watermark_ratio": 0.35,
            "repeated_line_min_occurrences": 3
        },
        "summary": summary, "documents": rows
    }
    writej(report_json, payload)
    report_csv.parent.mkdir(parents=True, exist_ok=True)
    keys = [
        "filename", "status", "expected_pages", "actual_records", "total_chars",
        "substantive_chars", "empty_pages", "low_text_pages", "structural_issues",
        "content_warnings", "repeated_lines", "output_file"
    ]
    with report_csv.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        for row in rows:
            item = dict(row)
            for k in ("empty_pages", "low_text_pages", "structural_issues", "content_warnings", "repeated_lines"):
                item[k] = jdump(item[k])
            w.writerow(item)
    return payload


SCHEMA = """
CREATE TABLE IF NOT EXISTS schema_meta(key TEXT PRIMARY KEY,value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS sources(
 source_id TEXT PRIMARY KEY,sha256 TEXT NOT NULL UNIQUE,filename TEXT NOT NULL,
 source_relative_path TEXT,size_bytes INTEGER,page_count INTEGER,
 processing_status TEXT NOT NULL,quality_status TEXT NOT NULL,
 metadata_candidate_json TEXT NOT NULL DEFAULT '{}',
 metadata_verification_status TEXT NOT NULL DEFAULT 'candidate',imported_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS source_locations(
 source_id TEXT NOT NULL REFERENCES sources(source_id) ON DELETE CASCADE,
 source_relative_path TEXT NOT NULL,filename TEXT NOT NULL,
 first_seen_at TEXT NOT NULL,last_seen_at TEXT NOT NULL,
 PRIMARY KEY(source_id,source_relative_path));
CREATE TABLE IF NOT EXISTS pages(
 page_id TEXT PRIMARY KEY,source_id TEXT NOT NULL REFERENCES sources(source_id) ON DELETE CASCADE,
 page_number INTEGER NOT NULL CHECK(page_number>=1),text TEXT NOT NULL,text_char_count INTEGER NOT NULL,
 extraction_method TEXT NOT NULL DEFAULT 'unknown_legacy',extracted_at TEXT,extractor_version TEXT,
 quality_status TEXT NOT NULL,UNIQUE(source_id,page_number));
CREATE TABLE IF NOT EXISTS bibliographic_metadata(
 metadata_id TEXT PRIMARY KEY,source_id TEXT NOT NULL REFERENCES sources(source_id) ON DELETE CASCADE,
 field_name TEXT NOT NULL,field_value TEXT NOT NULL,verification_status TEXT NOT NULL,
 verification_source TEXT,verified_at TEXT,notes TEXT,created_at TEXT NOT NULL,
 UNIQUE(source_id,field_name,verification_status));
CREATE TABLE IF NOT EXISTS evidence(
 evidence_id TEXT PRIMARY KEY,source_id TEXT NOT NULL,page_number INTEGER NOT NULL,
 evidence_type TEXT NOT NULL,source_excerpt TEXT NOT NULL,extracted_finding TEXT,
 researcher_interpretation TEXT,ai_synthesis TEXT,verification_status TEXT NOT NULL,
 locator_note TEXT,created_at TEXT NOT NULL,updated_at TEXT NOT NULL,
 FOREIGN KEY(source_id,page_number) REFERENCES pages(source_id,page_number));
CREATE TABLE IF NOT EXISTS literature_matrix(
 matrix_entry_id TEXT PRIMARY KEY,source_id TEXT NOT NULL UNIQUE REFERENCES sources(source_id) ON DELETE CASCADE,
 research_objective TEXT,methodology TEXT,sample_or_dataset TEXT,variables_or_focus TEXT,
 instruments_or_data_sources TEXT,analysis_method TEXT,main_findings TEXT,limitations TEXT,
 relevance_to_current_research TEXT,supporting_evidence_ids TEXT NOT NULL DEFAULT '[]',
 verification_status TEXT NOT NULL,updated_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS drafts(
 draft_id TEXT PRIMARY KEY,title TEXT NOT NULL,chapter TEXT,description TEXT,
 created_at TEXT NOT NULL,updated_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS draft_sections(
 section_id TEXT PRIMARY KEY,draft_id TEXT NOT NULL REFERENCES drafts(draft_id) ON DELETE CASCADE,
 position INTEGER NOT NULL,heading TEXT NOT NULL,body TEXT NOT NULL,
 evidence_ids TEXT NOT NULL DEFAULT '[]',created_at TEXT NOT NULL,UNIQUE(draft_id,position));
CREATE TABLE IF NOT EXISTS processing_runs(
 run_id TEXT PRIMARY KEY,operation TEXT NOT NULL,started_at TEXT NOT NULL,
 finished_at TEXT,status TEXT NOT NULL,summary_json TEXT NOT NULL DEFAULT '{}');
CREATE INDEX IF NOT EXISTS idx_pages_source ON pages(source_id,page_number);
CREATE INDEX IF NOT EXISTS idx_evidence_source ON evidence(source_id,page_number);
"""


def connect(db: Path) -> sqlite3.Connection:
    db.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(str(db))
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys=ON")
    c.execute("PRAGMA busy_timeout=5000")
    return c


def db_init(db: Path) -> bool:
    c = connect(db)
    try:
        c.executescript(SCHEMA)
        c.execute(
            "INSERT INTO schema_meta VALUES('schema_version',?) "
            "ON CONFLICT(key) DO UPDATE SET value=excluded.value", (str(SCHEMA_VERSION),)
        )
        c.execute("PRAGMA user_version=1")
        try:
            c.execute("CREATE VIRTUAL TABLE IF NOT EXISTS pages_fts USING "
                      "fts5(page_id UNINDEXED,source_id UNINDEXED,filename UNINDEXED,"
                      "page_number UNINDEXED,text,tokenize='unicode61')")
            ok = True
        except sqlite3.OperationalError:
            ok = False
        c.commit()
        return ok
    finally:
        c.close()


def do_import(root: Path, db: Path, include_review: bool) -> dict[str, Any]:
    audit_path = root / AUDIT_JSON
    if not audit_path.is_file():
        raise FileNotFoundError("Run audit-extraction first: " + str(audit_path))
    audit = loadj(audit_path)
    quality = {x["filename"]: x["status"] for x in audit["documents"]}
    profile = loadj(root / PROFILE)
    extraction = loadj(root / EXTRACTION)
    meta_path = root / METADATA
    metas = {x.get("filename"): x for x in loadj(meta_path).get("documents", [])} if meta_path.is_file() else {}
    ext = {x.get("filename"): x for x in extraction.get("documents", [])}
    conn = connect(db)
    summary = {"sources_imported": 0, "pages_imported": 0, "sources_skipped": 0, "errors": [], "fts5": False}
    try:
        conn.executescript(SCHEMA)
        conn.execute(
            "INSERT INTO schema_meta(key,value) VALUES('schema_version',?) "
            "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
            (str(SCHEMA_VERSION),)
        )
        conn.execute("PRAGMA user_version=1")
        try:
            conn.execute("CREATE VIRTUAL TABLE IF NOT EXISTS pages_fts USING "
                         "fts5(page_id UNINDEXED,source_id UNINDEXED,filename UNINDEXED,"
                         "page_number UNINDEXED,text,tokenize='unicode61')")
            summary["fts5"] = True
        except sqlite3.OperationalError:
            summary["fts5"] = False
        # DDL and schema-version metadata must be committed before opening
        # the explicit all-or-nothing corpus import transaction.
        conn.commit()
        conn.execute("BEGIN")
        for source in profile.get("documents", []):
            filename = str(source.get("filename") or "")
            digest = str(source.get("sha256") or "").lower()
            if not re.fullmatch(r"[0-9a-f]{64}", digest):
                summary["errors"].append({"filename": filename, "error": "missing_or_invalid_sha256"})
                continue
            sid = "sha256:" + digest
            qstatus = quality.get(filename, "not_assessed")
            e = ext.get(filename, {})
            m = metas.get(filename, {})
            conn.execute(
                """INSERT INTO sources VALUES(?,?,?,?,?,?,?,?,?,?,?)
                ON CONFLICT(source_id) DO UPDATE SET filename=excluded.filename,
                source_relative_path=excluded.source_relative_path,size_bytes=excluded.size_bytes,
                page_count=excluded.page_count,processing_status=excluded.processing_status,
                quality_status=excluded.quality_status,metadata_candidate_json=excluded.metadata_candidate_json""",
                (sid,digest,filename,source.get("relative_path"),source.get("size_bytes"),
                 source.get("page_count"),str(e.get("status") or source.get("status") or "discovered"),
                 qstatus,jdump(m),"candidate",stamp())
            )
            summary["sources_imported"] += 1
            relative_path = str(source.get("relative_path") or filename)
            conn.execute(
                """INSERT INTO source_locations(
                source_id,source_relative_path,filename,first_seen_at,last_seen_at)
                VALUES(?,?,?,?,?) ON CONFLICT(source_id,source_relative_path)
                DO UPDATE SET filename=excluded.filename,last_seen_at=excluded.last_seen_at""",
                (sid,relative_path,filename,stamp(),stamp())
            )
            candidates = {
                "title": m.get("pdf_metadata_title"),
                "authors": m.get("pdf_metadata_author"),
                "doi": "; ".join(m.get("doi_candidates", [])) or None,
                "year_candidates": jdump(m.get("year_candidates_with_context", []))
            }
            for field, value in candidates.items():
                if value:
                    conn.execute(
                        """INSERT INTO bibliographic_metadata(
                        metadata_id,source_id,field_name,field_value,verification_status,created_at)
                        VALUES(?,?,?,?,?,?) ON CONFLICT(source_id,field_name,verification_status)
                        DO UPDATE SET field_value=excluded.field_value""",
                        (str(uuid.uuid4()),sid,field,str(value),"candidate",stamp())
                    )
            eligible = qstatus == "pass" or (qstatus == "review_required" and include_review)
            has_evidence = conn.execute(
                "SELECT 1 FROM evidence WHERE source_id=? LIMIT 1", (sid,)
            ).fetchone() is not None
            if not eligible:
                if has_evidence:
                    raise ValueError(
                        "Source quality changed for " + filename +
                        " after evidence was curated; refusing destructive re-import"
                    )
                if summary["fts5"]:
                    conn.execute("DELETE FROM pages_fts WHERE source_id=?", (sid,))
                conn.execute("DELETE FROM pages WHERE source_id=?", (sid,))
                summary["sources_skipped"] += 1
                continue
            if e.get("status") not in ("ok","skipped_existing"):
                if has_evidence:
                    raise ValueError(
                        "Extraction status is no longer usable for " + filename +
                        " after evidence was curated; refusing destructive re-import"
                    )
                if summary["fts5"]:
                    conn.execute("DELETE FROM pages_fts WHERE source_id=?", (sid,))
                conn.execute("DELETE FROM pages WHERE source_id=?", (sid,))
                summary["errors"].append({
                    "filename":filename,
                    "error":"extraction status is not usable: "+str(e.get("status") or "missing manifest record")
                })
                continue
            if str(e.get("sha256") or "").lower() != digest:
                if has_evidence:
                    raise ValueError(
                        "Extraction manifest hash changed for " + filename +
                        " after evidence was curated; refusing destructive re-import"
                    )
                if summary["fts5"]:
                    conn.execute("DELETE FROM pages_fts WHERE source_id=?", (sid,))
                conn.execute("DELETE FROM pages WHERE source_id=?", (sid,))
                summary["errors"].append({"filename":filename,"error":"profiling/extraction manifest hash mismatch"})
                continue
            try:
                outdir=(root/EXTRACTED).resolve()
                path=safe_manifest_output(str(e.get("output_file") or ""),outdir)
            except Exception as ex:
                if has_evidence:
                    raise ValueError(
                        "Extraction output path changed for " + filename +
                        " after evidence was curated; refusing destructive re-import"
                    ) from ex
                if summary["fts5"]:
                    conn.execute("DELETE FROM pages_fts WHERE source_id=?", (sid,))
                conn.execute("DELETE FROM pages WHERE source_id=?", (sid,))
                summary["errors"].append({"filename":filename,"error":"unsafe output path: "+str(ex)})
                continue
            if not path.is_file():
                if has_evidence:
                    raise ValueError(
                        "JSONL output is missing for " + filename +
                        " after evidence was curated; refusing destructive re-import"
                    )
                if summary["fts5"]:
                    conn.execute("DELETE FROM pages_fts WHERE source_id=?", (sid,))
                conn.execute("DELETE FROM pages WHERE source_id=?", (sid,))
                summary["errors"].append({"filename":filename,"error":"missing JSONL"})
                continue
            rows, errors=jsonl(path)
            seen=set()
            page_rows=[]
            for row in rows:
                n=row.get("page_number")
                if not isinstance(n,int) or isinstance(n,bool) or n<1 or n in seen:
                    errors.append("invalid or duplicate page number")
                    continue
                seen.add(n)
                if str(row.get("sha256") or "").lower()!=digest:
                    errors.append("page hash mismatch")
                if not isinstance(row.get("text"),str):
                    errors.append("page "+str(n)+": text_not_string")
                    continue
                text=row["text"]
                page_rows.append((sid+":p"+str(n).zfill(6),sid,n,text,len(text),"unknown_legacy",None,None,qstatus))
            expected=int(source.get("page_count") or 0)
            if expected and seen!=set(range(1,expected+1)):
                errors.append("page coverage mismatch")
            if errors:
                if has_evidence:
                    raise ValueError(
                        "Imported page data changed or failed validation for " + filename +
                        " after evidence was curated; refusing destructive re-import: " +
                        "; ".join(errors[:5])
                    )
                if summary["fts5"]:
                    conn.execute("DELETE FROM pages_fts WHERE source_id=?", (sid,))
                conn.execute("DELETE FROM pages WHERE source_id=?", (sid,))
                summary["errors"].append({"filename":filename,"error":"; ".join(errors[:5])})
                continue
            existing = conn.execute(
                "SELECT page_id,page_number,text FROM pages WHERE source_id=? ORDER BY page_number",
                (sid,)
            ).fetchall()
            unchanged = (
                len(existing) == len(page_rows) and
                all(
                    old["page_id"] == new[0] and
                    old["page_number"] == new[2] and
                    old["text"] == new[3]
                    for old, new in zip(existing, page_rows)
                )
            )
            if has_evidence and not unchanged:
                raise ValueError(
                    "Extracted page content changed for " + filename +
                    " after evidence was curated; refusing to replace cited page content"
                )
            if not unchanged:
                conn.execute("DELETE FROM pages WHERE source_id=?",(sid,))
                conn.executemany("INSERT INTO pages VALUES(?,?,?,?,?,?,?,?,?)",page_rows)
            else:
                conn.execute(
                    "UPDATE pages SET quality_status=? WHERE source_id=?",
                    (qstatus,sid)
                )
            if summary["fts5"]:
                conn.execute("DELETE FROM pages_fts WHERE source_id=?",(sid,))
                conn.executemany(
                    "INSERT INTO pages_fts VALUES(?,?,?,?,?)",
                    [(r[0],sid,filename,r[2],r[3]) for r in page_rows]
                )
            summary["pages_imported"]+=len(page_rows)
        conn.commit()
        return summary
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def do_search(db: Path, query: str, limit: int, include_review: bool, sid: str | None) -> list[sqlite3.Row]:
    c=connect(db)
    try:
        c.execute("SELECT 1 FROM pages_fts LIMIT 1")
        where=["pages_fts MATCH ?"]
        params: list[Any]=[query]
        if include_review:
            where.append("s.quality_status IN ('pass','review_required')")
        else:
            where.append("s.quality_status='pass'")
        if sid:
            where.append("p.source_id=?")
            params.append(sid)
        params.append(max(1,min(100,limit)))
        sql="""SELECT p.page_id,p.source_id,s.filename,p.page_number,
        snippet(pages_fts,4,'[',']',' ... ',18) AS excerpt,p.text AS context_text,
        s.quality_status,s.metadata_verification_status
        FROM pages_fts JOIN pages p ON p.page_id=pages_fts.page_id
        JOIN sources s ON s.source_id=p.source_id WHERE """+" AND ".join(where)+"""
        ORDER BY bm25(pages_fts) LIMIT ?"""
        return c.execute(sql,params).fetchall()
    finally:
        c.close()


def add_evidence(db: Path, sid: str, page: int, kind: str, excerpt: str,
                 finding: str | None, interpretation: str | None, allow_nonliteral: bool,
                 locator_note: str | None = None) -> str:
    c=connect(db)
    try:
        source=c.execute("SELECT 1 FROM sources WHERE source_id=?",(sid,)).fetchone()
        row=c.execute("SELECT text FROM pages WHERE source_id=? AND page_number=?",(sid,page)).fetchone()
        if source is None or row is None:
            raise ValueError("Source or page not imported")
        if not norm(excerpt):
            raise ValueError("Source excerpt must not be empty")
        if norm(excerpt).casefold() not in norm(row["text"]).casefold() and not allow_nonliteral:
            raise ValueError("Excerpt not found in extracted page; verify source or use --allow-nonliteral")
        eid=str(uuid.uuid4()); t=stamp()
        if allow_nonliteral and not (locator_note or "").strip():
            raise ValueError("--allow-nonliteral requires --locator-note explaining the checked correction")
        c.execute("""INSERT INTO evidence(evidence_id,source_id,page_number,evidence_type,source_excerpt,
        extracted_finding,researcher_interpretation,verification_status,locator_note,created_at,updated_at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
        (eid,sid,page,kind,excerpt,finding,interpretation,"unverified",(locator_note or "").strip() or None,t,t))
        c.commit(); return eid
    finally:
        c.close()


def evidence_update(db: Path, eid: str, finding: str | None, interpretation: str | None, status: str | None) -> None:
    allowed={"unverified","source_checked","researcher_verified","rejected"}
    if status and status not in allowed: raise ValueError("Invalid evidence status")
    c=connect(db)
    try:
        row=c.execute("SELECT * FROM evidence WHERE evidence_id=?",(eid,)).fetchone()
        if row is None: raise ValueError("Evidence not found")
        c.execute("""UPDATE evidence SET extracted_finding=?,researcher_interpretation=?,
        verification_status=?,updated_at=? WHERE evidence_id=?""",
        (finding if finding is not None else row["extracted_finding"],
         interpretation if interpretation is not None else row["researcher_interpretation"],
         status if status is not None else row["verification_status"],stamp(),eid))
        c.commit()
    finally: c.close()


def context_pack(db: Path, ids: list[str], cap: int) -> str:
    if not ids: raise ValueError("At least one evidence ID is required")
    c=connect(db)
    try:
        q=",".join("?" for _ in ids)
        rows=c.execute("""SELECT e.*,s.filename,s.sha256,s.quality_status,s.metadata_candidate_json,
        s.metadata_verification_status FROM evidence e JOIN sources s ON s.source_id=e.source_id
        WHERE e.evidence_id IN ("""+q+")",ids).fetchall()
        mp={r["evidence_id"]:r for r in rows}
        missing=[x for x in ids if x not in mp]
        if missing: raise ValueError("Unknown evidence IDs: "+", ".join(missing))
        if any(mp[x]["verification_status"] == "rejected" for x in ids):
            raise ValueError("Rejected evidence cannot be exported in a context pack")
        if cap < 500:
            raise ValueError("max_chars must be at least 500")
        blocks=["# Thesis Copilot Evidence Context Pack","","Generated: "+stamp(),
        "Only selected evidence is included. Verification states are preserved.",""]
        used=sum(map(len,blocks))
        for eid in ids:
            r=mp[eid]; m=json.loads(r["metadata_candidate_json"] or "{}")
            title=m.get("pdf_metadata_title") or r["filename"]
            b="\n".join([
                "## "+title,
                "- Evidence ID: "+eid,
                "- Source ID: "+r["source_id"],
                "- File: "+r["filename"],
                "- Physical PDF page: "+str(r["page_number"]),
                "- Source SHA-256: "+r["sha256"],
                "- Source quality: "+r["quality_status"],
                "- Metadata status: "+r["metadata_verification_status"],
                "- Evidence status: "+r["verification_status"],
                "- Evidence type: "+r["evidence_type"],"",
                "Source excerpt:",r["source_excerpt"]])
            for label,field in [
                ("Extracted finding","extracted_finding"),
                ("Researcher interpretation","researcher_interpretation"),
                ("AI synthesis (not source text)","ai_synthesis")
            ]:
                if r[field]: b+="\n\n"+label+":\n"+r[field]
            b+="\n\n---\n"
            if used+len(b)>cap:
                blocks.append("[TRUNCATED: selected context exceeded character cap]")
                break
            blocks.append(b); used+=len(b)
        return "\n".join(blocks)
    finally: c.close()



def metadata_verify(db: Path, sid: str, title: str, authors: str, year: str,
                    verification_source: str, venue: str | None, doi: str | None) -> None:
    if not title.strip() or not authors.strip() or not re.fullmatch(r"(?:19|20)\d{2}", year.strip()):
        raise ValueError("Verified title, authors, and four-digit publication year are required")
    if not verification_source.strip():
        raise ValueError("verification_source is required")
    c=connect(db)
    try:
        if c.execute("SELECT 1 FROM sources WHERE source_id=?",(sid,)).fetchone() is None:
            raise ValueError("Unknown source")
        values={"title":title.strip(),"authors":authors.strip(),"publication_year":year.strip(),
                "venue":(venue or "").strip(),"doi":(doi or "").strip()}
        for field,value in values.items():
            if not value:
                continue
            c.execute(
                """INSERT INTO bibliographic_metadata(
                metadata_id,source_id,field_name,field_value,verification_status,
                verification_source,verified_at,created_at)
                VALUES(?,?,?,?,?,?,?,?)
                ON CONFLICT(source_id,field_name,verification_status) DO UPDATE SET
                field_value=excluded.field_value,verification_source=excluded.verification_source,
                verified_at=excluded.verified_at""",
                (str(uuid.uuid4()),sid,field,value,"verified",verification_source.strip(),stamp(),stamp())
            )
        c.execute("UPDATE sources SET metadata_verification_status='verified' WHERE source_id=?",(sid,))
        c.commit()
    finally:
        c.close()


def db_check(db: Path) -> dict[str, Any]:
    if not db.is_file():
        raise FileNotFoundError("Database not initialized: " + str(db))
    c=connect(db)
    try:
        integrity=c.execute("PRAGMA integrity_check").fetchone()[0]
        fk=[dict(x) for x in c.execute("PRAGMA foreign_key_check")]
        counts={}
        for table in ("sources","source_locations","pages","bibliographic_metadata","evidence","literature_matrix","drafts","draft_sections"):
            counts[table]=c.execute("SELECT COUNT(*) FROM "+table).fetchone()[0]
        try:
            c.execute("SELECT COUNT(*) FROM pages_fts").fetchone()
            fts=True
        except sqlite3.OperationalError:
            fts=False
        fts_count = c.execute("SELECT COUNT(*) FROM pages_fts").fetchone()[0] if fts else None
        page_count = counts["pages"]
        return {"integrity_check":integrity,"foreign_key_violations":fk,
                "fts5_index_available":fts,"fts_rows":fts_count,"page_rows":page_count,
                "fts_page_count_matches":(fts_count == page_count) if fts else False,
                "counts":counts,
                "status":"pass" if integrity=="ok" and not fk and fts and fts_count == page_count else "fail"}
    finally:
        c.close()


def matrix_add(db: Path, sid: str, values: dict[str,str|None], ids: list[str], status: str) -> str:
    if status not in {"not_assessed","candidate","partially_verified","verified"}:
        raise ValueError("Invalid matrix status")
    c=connect(db)
    try:
        if c.execute("SELECT 1 FROM sources WHERE source_id=?",(sid,)).fetchone() is None:
            raise ValueError("Unknown source")
        for eid in ids:
            row=c.execute("SELECT source_id,verification_status FROM evidence WHERE evidence_id=?",(eid,)).fetchone()
            if row is None or row["source_id"]!=sid:
                raise ValueError("Supporting evidence must belong to this source")
            if status == "verified" and row["verification_status"] != "researcher_verified":
                raise ValueError("A verified matrix row requires researcher_verified supporting evidence")
        if status == "verified" and not ids:
            raise ValueError("A verified matrix row must link supporting evidence")
        old=c.execute("SELECT matrix_entry_id FROM literature_matrix WHERE source_id=?",(sid,)).fetchone()
        mid=old["matrix_entry_id"] if old else str(uuid.uuid4())
        cols=",".join(MATRIX_FIELDS)
        vals=[values.get(x) for x in MATRIX_FIELDS]
        c.execute(
            "INSERT INTO literature_matrix(matrix_entry_id,source_id,"+cols+
            ",supporting_evidence_ids,verification_status,updated_at) VALUES("+
            ",".join("?" for _ in range(14))+") ON CONFLICT(source_id) DO UPDATE SET "+
            ",".join(x+"=COALESCE(excluded."+x+",literature_matrix."+x+")" for x in MATRIX_FIELDS)+
            ",supporting_evidence_ids=excluded.supporting_evidence_ids,verification_status=excluded.verification_status,updated_at=excluded.updated_at",
            [mid,sid]+vals+[jdump(ids),status,stamp()])
        c.commit(); return mid
    finally: c.close()


def matrix_export(db: Path, output: Path) -> int:
    c=connect(db)
    try:
        rows=c.execute("SELECT m.*,s.filename,s.sha256 FROM literature_matrix m JOIN sources s ON s.source_id=m.source_id ORDER BY s.filename").fetchall()
        fields=["filename","source_id","sha256"]+MATRIX_FIELDS+["supporting_evidence_ids","verification_status","updated_at"]
        output.parent.mkdir(parents=True,exist_ok=True)
        with output.open("w",newline="",encoding="utf-8-sig") as f:
            w=csv.DictWriter(f,fieldnames=fields); w.writeheader()
            for r in rows:
                x=dict(r); x["supporting_evidence_ids"]=";".join(json.loads(x["supporting_evidence_ids"]))
                w.writerow({k:x.get(k) for k in fields})
        return len(rows)
    finally: c.close()


def draft_create(db: Path,title: str,chapter: str|None,description: str|None) -> str:
    c=connect(db)
    try:
        did=str(uuid.uuid4()); t=stamp()
        c.execute("INSERT INTO drafts VALUES(?,?,?,?,?,?)",(did,title,chapter,description,t,t))
        c.commit(); return did
    finally: c.close()


def draft_section(db: Path,did: str,heading: str,body: str,ids: list[str],position: int|None) -> str:
    c=connect(db)
    try:
        if c.execute("SELECT 1 FROM drafts WHERE draft_id=?",(did,)).fetchone() is None:
            raise ValueError("Draft not found")
        for eid in ids:
            if c.execute("SELECT 1 FROM evidence WHERE evidence_id=?",(eid,)).fetchone() is None:
                raise ValueError("Unknown evidence: "+eid)
        if position is None:
            position=c.execute("SELECT COALESCE(MAX(position),0)+1 FROM draft_sections WHERE draft_id=?",(did,)).fetchone()[0]
        sid=str(uuid.uuid4())
        c.execute("INSERT INTO draft_sections VALUES(?,?,?,?,?,?,?)",(sid,did,position,heading,body,jdump(ids),stamp()))
        c.execute("UPDATE drafts SET updated_at=? WHERE draft_id=?",(stamp(),did))
        c.commit(); return sid
    finally: c.close()


def draft_text(db: Path,did: str) -> str:
    c=connect(db)
    try:
        d=c.execute("SELECT * FROM drafts WHERE draft_id=?",(did,)).fetchone()
        if d is None: raise ValueError("Draft not found")
        lines=["# "+d["title"],""]
        if d["chapter"]: lines += ["**"+d["chapter"]+"**",""]
        if d["description"]: lines += [d["description"],""]
        for s in c.execute("SELECT * FROM draft_sections WHERE draft_id=? ORDER BY position",(did,)):
            lines += ["## "+s["heading"],"",s["body"],""]
            ids=json.loads(s["evidence_ids"])
            lines += [("Evidence links: "+" ".join("[EVIDENCE:"+x+"]" for x in ids)) if ids else
                      "[REVIEW REQUIRED: no evidence linked]",""]
        return "\n".join(lines).strip()+"\n"
    finally: c.close()


def draft_check(db: Path,did: str) -> dict[str,Any]:
    c=connect(db)
    try:
        d=c.execute("SELECT * FROM drafts WHERE draft_id=?",(did,)).fetchone()
        if d is None: raise ValueError("Draft not found")
        findings=[]; linked=set()
        sections=c.execute("SELECT * FROM draft_sections WHERE draft_id=? ORDER BY position",(did,)).fetchall()
        for s in sections:
            ids=json.loads(s["evidence_ids"])
            if s["body"].strip() and not ids:
                findings.append({"severity":"review_required","section":s["heading"],"issue":"no_evidence_link"})
            for eid in ids:
                r=c.execute("""SELECT e.verification_status,s.filename,s.quality_status,
                s.metadata_verification_status FROM evidence e JOIN sources s ON s.source_id=e.source_id
                WHERE e.evidence_id=?""",(eid,)).fetchone()
                if r is None:
                    findings.append({"severity":"fail","section":s["heading"],"issue":"unknown_evidence_id","id":eid}); continue
                linked.add(eid)
                if r["verification_status"] == "rejected":
                    findings.append({"severity":"fail","section":s["heading"],"issue":"rejected_evidence_linked","filename":r["filename"],"evidence_id":eid})
                else:
                    for cond,issue in [
                        (r["verification_status"] not in ("source_checked","researcher_verified"),"evidence_not_verified"),
                        (r["quality_status"]!="pass","source_quality_not_pass"),
                        (r["metadata_verification_status"]!="verified","metadata_not_verified")
                    ]:
                        if cond:
                            findings.append({"severity":"review_required","section":s["heading"],"issue":issue,"filename":r["filename"],"evidence_id":eid})
        status="fail" if any(x["severity"]=="fail" for x in findings) else ("review_required" if findings else "pass")
        return {"draft_id":did,"title":d["title"],"sections":len(sections),
                "linked_evidence_count":len(linked),"status":status,"findings":findings,
                "limitations":["Checks links and verification states only; does not judge scientific validity or whether evidence supports each claim.","Citation style must be confirmed before final formatting."]}
    finally: c.close()


def word_p(text: str,style: str="Normal",pagebreak: bool=False) -> str:
    """Build one Word paragraph fragment without reserializing the template XML."""
    safe_text = xml_escape(text)
    safe_style = xml_escape(style, {'"': '&quot;'})
    ppr = '<w:pPr><w:pStyle w:val="' + safe_style + '"/></w:pPr>'
    page_break = '<w:r><w:br w:type="page"/></w:r>' if pagebreak else ''
    run = '<w:r><w:t xml:space="preserve">' + safe_text + '</w:t></w:r>'
    return '<w:p>' + ppr + page_break + run + '</w:p>'


def export_docx(db: Path,did: str,template: Path,output: Path) -> dict[str,Any]:
    if not template.is_file(): raise FileNotFoundError("Template not found: "+str(template))
    if template.resolve()==output.resolve(): raise ValueError("Cannot overwrite official template")
    if output.exists(): raise FileExistsError("DOCX output already exists; choose a new versioned output path")
    c=connect(db)
    try:
        d=c.execute("SELECT * FROM drafts WHERE draft_id=?",(did,)).fetchone()
        if d is None: raise ValueError("Draft not found")
        sections=c.execute("SELECT * FROM draft_sections WHERE draft_id=? ORDER BY position",(did,)).fetchall()
        evidence={}
        for s in sections:
            for eid in json.loads(s["evidence_ids"]):
                row=c.execute("""SELECT e.*,s.filename,s.source_id,s.quality_status,s.metadata_verification_status
                FROM evidence e JOIN sources s ON s.source_id=e.source_id WHERE e.evidence_id=?""",(eid,)).fetchone()
                if row:
                    x=dict(row)
                    if x["verification_status"] == "rejected":
                        raise ValueError("Cannot export a draft linked to rejected evidence: " + eid)
                    x["verified_meta"]={r["field_name"]:r["field_value"] for r in c.execute(
                        "SELECT field_name,field_value FROM bibliographic_metadata WHERE source_id=? AND verification_status='verified'",
                        (x["source_id"],))}
                    evidence[eid]=x
    finally: c.close()

    requested_ids = {
        eid for section in sections for eid in json.loads(section["evidence_ids"])
    }
    unknown_ids = sorted(requested_ids - set(evidence))
    if unknown_ids:
        raise ValueError("Cannot export draft with unknown evidence IDs: " + ", ".join(unknown_ids))

    def cite(text: str) -> str:
        def repl(m: re.Match[str]) -> str:
            eid=m.group(1); e=evidence.get(eid)
            if not e: return "[UNKNOWN EVIDENCE: "+eid+"]"
            if e["metadata_verification_status"]!="verified":
                return "[VERIFY CITATION: "+e["filename"]+", PDF p. "+str(e["page_number"])+"]"
            meta=e["verified_meta"]; author=meta.get("authors") or "Author not verified"
            year=meta.get("publication_year") or "n.d."
            return "[CITATION TO FORMAT: "+str(author)+" | "+str(year)+" | PDF p. "+str(e["page_number"])+"]"
        return re.sub(r"\[EVIDENCE:([0-9a-fA-F-]{36})\]",repl,text)

    additions=[word_p(d["title"],"Title",True)]
    if d["chapter"]: additions.append(word_p(d["chapter"],"Subtitle"))
    for s in sections:
        additions.append(word_p(s["heading"],"Heading1"))
        for para in re.split(r"\n\s*\n",s["body"].strip()):
            if para.strip(): additions.append(word_p(cite(para.strip())))
        for eid in json.loads(s["evidence_ids"]):
            e=evidence[eid]
            meta=e["verified_meta"]
            if e["metadata_verification_status"] == "verified":
                author=meta.get("authors") or "Author not verified"
                year=meta.get("publication_year") or "n.d."
                marker="[CITATION TO FORMAT: "+str(author)+" | "+str(year)+" | PDF p. "+str(e["page_number"])+"]"
            else:
                marker="[VERIFY CITATION: "+e["filename"]+", PDF p. "+str(e["page_number"])+"]"
            additions.append(word_p(marker))
            if e["quality_status"] != "pass":
                additions.append(word_p("[SOURCE QUALITY REVIEW: "+e["filename"]+
                                        " | "+e["quality_status"]+"]"))
    additions.append(word_p("Source and Evidence Review","Heading1"))
    for eid,e in evidence.items():
        title=e["verified_meta"].get("title") or e["filename"]
        additions.append(word_p(title+" | "+e["filename"]+" | PDF p. "+str(e["page_number"])+" | "+
                                e["verification_status"]+" | source quality: "+e["quality_status"]))

    output.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(template,"r") as src:
        names=src.namelist()
        if "word/document.xml" not in names: raise ValueError("Invalid DOCX template")
        document_xml=src.read("word/document.xml").decode("utf-8")
        body_close=re.search(r"</w:body\s*>",document_xml)
        if body_close is None:
            raise ValueError("DOCX document body closing tag not found")
        section_tags=list(re.finditer(r"<w:sectPr(?:\s|>)",document_xml[:body_close.start()]))
        insertion=section_tags[-1].start() if section_tags else body_close.start()
        document_xml=document_xml[:insertion]+"".join(additions)+document_xml[insertion:]
        data=document_xml.encode("utf-8")
        with zipfile.ZipFile(output,"w",zipfile.ZIP_DEFLATED) as dst:
            for name in names:
                dst.writestr(name,data if name=="word/document.xml" else src.read(name))
    return {"output":str(output),"template_preserved":True,"evidence_count":len(evidence),
            "citation_style":"not assumed; needs university-style confirmation",
            "visual_formatting_check":"required in Word/LibreOffice"}


def parser() -> argparse.ArgumentParser:
    p=argparse.ArgumentParser(prog="thesis-copilot",description="Local-first literature, evidence and drafting workflow")
    sub=p.add_subparsers(dest="cmd",required=True)
    def common(x: argparse.ArgumentParser) -> None:
        x.add_argument("--root"); x.add_argument("--db",default=str(DB_DEFAULT))
    x=sub.add_parser("doctor"); x.add_argument("--root")
    x=sub.add_parser("audit-extraction"); x.add_argument("--root"); x.add_argument("--report-json",default=str(AUDIT_JSON)); x.add_argument("--report-csv",default=str(QUALITY/"extraction_quality.csv"))
    x=sub.add_parser("db-init"); common(x)
    x=sub.add_parser("db-import"); common(x); x.add_argument("--include-review-required",action="store_true")
    x=sub.add_parser("db-check"); common(x)
    x=sub.add_parser("metadata-verify"); common(x); x.add_argument("source_id")
    x.add_argument("--title",required=True); x.add_argument("--authors",required=True); x.add_argument("--year",required=True)
    x.add_argument("--verification-source",required=True); x.add_argument("--venue"); x.add_argument("--doi")
    x=sub.add_parser("search"); common(x); x.add_argument("query"); x.add_argument("--limit",type=int,default=10); x.add_argument("--include-review-required",action="store_true"); x.add_argument("--source-id")
    x=sub.add_parser("page"); common(x); x.add_argument("source_id"); x.add_argument("page_number",type=int)
    x=sub.add_parser("evidence-add"); common(x); x.add_argument("source_id"); x.add_argument("page_number",type=int)
    x.add_argument("evidence_type",choices=["direct_quote","numerical_finding","methodology","research_result","limitation","supporting_statement","contradictory_finding","research_gap_candidate"])
    x.add_argument("--source-excerpt",required=True); x.add_argument("--finding"); x.add_argument("--interpretation"); x.add_argument("--allow-nonliteral",action="store_true"); x.add_argument("--locator-note")
    x=sub.add_parser("evidence-update"); common(x); x.add_argument("evidence_id"); x.add_argument("--finding"); x.add_argument("--interpretation"); x.add_argument("--status",choices=["unverified","source_checked","researcher_verified","rejected"])
    x=sub.add_parser("evidence-list"); common(x)
    x=sub.add_parser("evidence-delete"); common(x); x.add_argument("evidence_id"); x.add_argument("--confirm",action="store_true")
    x=sub.add_parser("context-pack"); common(x); x.add_argument("--evidence-ids",required=True); x.add_argument("--max-chars",type=int,default=24000); x.add_argument("--output",default="01_Literature/evidence/context_pack.md")
    x=sub.add_parser("matrix-add"); common(x); x.add_argument("source_id")
    for f in MATRIX_FIELDS: x.add_argument("--"+f.replace("_","-"))
    x.add_argument("--evidence-ids",default=""); x.add_argument("--status",default="candidate",choices=["not_assessed","candidate","partially_verified","verified"])
    x=sub.add_parser("matrix-export"); common(x); x.add_argument("--output",default="01_Literature/evidence/literature_matrix.csv")
    x=sub.add_parser("draft-create"); common(x); x.add_argument("--title",required=True); x.add_argument("--chapter"); x.add_argument("--description")
    x=sub.add_parser("draft-add-section"); common(x); x.add_argument("draft_id"); x.add_argument("--heading",required=True)
    g=x.add_mutually_exclusive_group(required=True); g.add_argument("--body"); g.add_argument("--body-file")
    x.add_argument("--evidence-ids",default=""); x.add_argument("--position",type=int)
    x=sub.add_parser("draft-export"); common(x); x.add_argument("draft_id"); x.add_argument("--output",default="03_Proposal/drafts/draft.md")
    x=sub.add_parser("draft-validate"); common(x); x.add_argument("draft_id"); x.add_argument("--output",default=str(QUALITY/"draft_validation.json"))
    x=sub.add_parser("docx-export"); common(x); x.add_argument("draft_id"); x.add_argument("--template",default=str(TEMPLATE)); x.add_argument("--output",default="03_Proposal/drafts/thesis_draft.docx")
    return p


def main(argv: list[str]|None=None) -> int:
    a=parser().parse_args(argv)
    try:
        root=root_path(a.root) if hasattr(a,"root") else ROOT.resolve()
        db=root/a.db if hasattr(a,"db") else root/DB_DEFAULT
        if a.cmd=="doctor":
            probe=sqlite3.connect(":memory:")
            try:
                try:
                    probe.execute("CREATE VIRTUAL TABLE fts_probe USING fts5(text)")
                    fts=True
                except sqlite3.OperationalError:
                    fts=False
            finally:
                probe.close()
            checks={"project_root":str(root),"python":sys.version.split()[0],"sqlite":sqlite3.sqlite_version,
                    "fts5":fts,"profiling_manifest":(root/PROFILE).is_file(),
                    "extraction_manifest":(root/EXTRACTION).is_file(),
                    "metadata_manifest":(root/METADATA).is_file(),
                    "extraction_directory":(root/EXTRACTED).is_dir(),"docx_template":(root/TEMPLATE).is_file()}
            print(json.dumps(checks,indent=2)); return 0 if fts else 1
        if a.cmd=="audit-extraction":
            data=run_audit(root,root/a.report_json,root/a.report_csv)
            print(json.dumps(data["summary"],indent=2)); return 1 if data["summary"]["fail"] else 0
        if a.cmd=="db-init":
            ok=db_init(db); print("FTS5 available" if ok else "FTS5 unavailable"); return 0 if ok else 1
        if a.cmd=="db-import":
            result=do_import(root,db,a.include_review_required); writej(root/QUALITY/"normalization_report.json",result)
            print(json.dumps(result,indent=2)); return 1 if result["errors"] else 0
        if a.cmd=="db-check":
            result=db_check(db); print(json.dumps(result,indent=2)); return 1 if result["status"]=="fail" else 0
        if a.cmd=="metadata-verify":
            metadata_verify(db,a.source_id,a.title,a.authors,a.year,a.verification_source,a.venue,a.doi)
            print("Verified bibliographic metadata recorded for",a.source_id); return 0
        if a.cmd=="search":
            rows=do_search(db,a.query,a.limit,a.include_review_required,a.source_id)
            for i,r in enumerate(rows,1):
                print(str(i)+". "+r["filename"]+" | PDF p. "+str(r["page_number"])+" | "+r["source_id"]+" | "+r["quality_status"])
                print("   "+r["excerpt"])
            if not rows: print("No results")
            return 0
        if a.cmd=="page":
            c=connect(db)
            try:
                r=c.execute("SELECT p.text,s.filename,s.quality_status FROM pages p JOIN sources s ON s.source_id=p.source_id WHERE p.source_id=? AND p.page_number=?",(a.source_id,a.page_number)).fetchone()
                if not r: raise ValueError("Page not found")
                print(r["filename"]+" | PDF p. "+str(a.page_number)+" | "+r["quality_status"]); print(r["text"]); return 0
            finally: c.close()
        if a.cmd=="evidence-add":
            print(add_evidence(db,a.source_id,a.page_number,a.evidence_type,a.source_excerpt,a.finding,a.interpretation,a.allow_nonliteral,a.locator_note)); return 0
        if a.cmd=="evidence-update":
            evidence_update(db,a.evidence_id,a.finding,a.interpretation,a.status); print("Updated"); return 0
        if a.cmd=="evidence-list":
            c=connect(db)
            try:
                for r in c.execute("SELECT e.*,s.filename FROM evidence e JOIN sources s ON s.source_id=e.source_id ORDER BY e.created_at DESC"):
                    print(r["evidence_id"]+" | "+r["filename"]+" | p."+str(r["page_number"])+" | "+r["evidence_type"]+" | "+r["verification_status"])
                    print("  "+norm(r["source_excerpt"])[:180])
                return 0
            finally: c.close()
        if a.cmd=="evidence-delete":
            if not a.confirm: raise ValueError("Deletion requires --confirm")
            c=connect(db)
            try:
                cur=c.execute("DELETE FROM evidence WHERE evidence_id=?",(a.evidence_id,)); c.commit()
                print("Deleted:",cur.rowcount); return 0 if cur.rowcount else 1
            finally: c.close()
        if a.cmd=="context-pack":
            ids=[x.strip() for x in a.evidence_ids.split(",") if x.strip()]
            output=root/a.output; output.parent.mkdir(parents=True,exist_ok=True)
            text=context_pack(db,ids,a.max_chars); output.write_text(text,encoding="utf-8"); print("Wrote",output); return 0
        if a.cmd=="matrix-add":
            vals={f:getattr(a,f) for f in MATRIX_FIELDS}
            ids=[x.strip() for x in a.evidence_ids.split(",") if x.strip()]
            print(matrix_add(db,a.source_id,vals,ids,a.status)); return 0
        if a.cmd=="matrix-export":
            print("Rows exported:",matrix_export(db,root/a.output)); return 0
        if a.cmd=="draft-create":
            print(draft_create(db,a.title,a.chapter,a.description)); return 0
        if a.cmd=="draft-add-section":
            body=Path(a.body_file).read_text(encoding="utf-8") if a.body_file else a.body
            ids=[x.strip() for x in a.evidence_ids.split(",") if x.strip()]
            print(draft_section(db,a.draft_id,a.heading,body,ids,a.position)); return 0
        if a.cmd=="draft-export":
            out=root/a.output; out.parent.mkdir(parents=True,exist_ok=True); out.write_text(draft_text(db,a.draft_id),encoding="utf-8")
            print("Wrote",out); return 0
        if a.cmd=="draft-validate":
            result=draft_check(db,a.draft_id); print(json.dumps(result,indent=2,ensure_ascii=False))
            if a.output: writej(root/a.output,result)
            return 1 if result["status"]=="fail" else 0
        if a.cmd=="docx-export":
            result=export_docx(db,a.draft_id,root/a.template,root/a.output); print(json.dumps(result,indent=2)); return 0
        return 2
    except (OSError,ValueError,KeyError,sqlite3.Error,zipfile.BadZipFile) as e:
        print("ERROR:",str(e),file=sys.stderr); return 2


if __name__=="__main__":
    raise SystemExit(main())
