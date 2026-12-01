#!/usr/bin/env python3
"""
Bulk Journal Screening, Multi-Source Metadata & Quartile Discovery (Crossref,
OpenAlex, Semantic Scholar, Scopus Serial API, Web Search -> ScimagoJR Q1-Q4),
Excel/XML Reporting, and Hybrid Visual/Figure/Graph Extraction Pipeline.

Pipeline Stages per PDF:
1. Local PDF Extraction: DOI, ISSN, Year, metadata title, first-page largest-font
   title, and cleaned filename title.
2. Academic Metadata Enrichment (before ScimagoJR):
   - Crossref REST API
   - OpenAlex API
   - Semantic Scholar Academic Graph API
3. Journal & Quartile Verification Cascade:
   - Optional Manual Overrides CSV (manual_overrides.csv)
   - Local ScimagoJR CSV database (ISSN exact -> journal exact -> journal fuzzy)
   - Scopus Serial Title API as supplemental Scopus/CiteScore metadata
     (CiteScore quartile is NOT treated as Scimago/SJR quartile)
   - Web Search + Live ScimagoJR profile lookup for unresolved year-eligible journals
4. Incremental Retry (--retry-unranked) & Interactive Review (--interactive-review)
   are optional flags; default run is 100% general-purpose fresh screening.
5. [Core Feature] Hybrid Visual Extraction (native raster + 250 DPI figure/vector
   region capture + caption detection) for curated (PASS) PDFs.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import difflib
import hashlib
import html
import io
import json
import logging
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.parse
import webbrowser
import xml.dom.minidom as minidom
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

try:
    import requests
except ImportError:
    requests = None  # type: ignore

try:
    from scopus_serial_api import resolve_scopus_serial
except ImportError:
    resolve_scopus_serial = None  # type: ignore

try:
    import pymupdf as fitz  # PyMuPDF >= 1.24
except ImportError:
    try:
        import fitz  # type: ignore
    except ImportError:
        fitz = None  # type: ignore

try:
    import openpyxl
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter
except ImportError:
    openpyxl = None  # type: ignore


# ---------------------------------------------------------------------------
# Constants & Defaults
# ---------------------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]
LITERATURE_ROOT = PROJECT_ROOT / "01_Literature"
DEFAULT_INPUT_DIR = LITERATURE_ROOT / "source_PDFs"
DEFAULT_REPORT_DIR = LITERATURE_ROOT / "index"
DEFAULT_FIGURES_DIR = LITERATURE_ROOT / "figures"

SCIMAGO_PAGE_URL = "https://www.scimagojr.com/journalrank.php"
SCIMAGO_CSV_URL = "https://www.scimagojr.com/journalrank.php?out=xls"
SCIMAGO_SEARCH_URL = "https://www.scimagojr.com/journalsearch.php"
CROSSREF_WORKS_URL = "https://api.crossref.org/works"
OPENALEX_WORKS_URL = "https://api.openalex.org/works"
SEMANTIC_SCHOLAR_GRAPH_URL = "https://api.semanticscholar.org/graph/v1/paper"
SCOPUS_SERIAL_URL = "https://api.elsevier.com/content/serial/title"
DDG_HTML_URL = "https://html.duckduckgo.com/html/"

QUARTILE_RANK = {"Q1": 1, "Q2": 2, "Q3": 3, "Q4": 4}
VALID_OVERRIDE_VALUES = {"Q1", "Q2", "Q3", "Q4", "NON_JOURNAL"}

DOI_PATTERN = re.compile(r"\b(10\.\d{4,9}/[-._;()/:A-Za-z0-9]+)\b")
YEAR_PATTERN = re.compile(r"(?<!\d)(19[89]\d|20[0-3]\d)(?!\d)")
ISSN_PATTERN = re.compile(r"\b(\d{4}-\d{3}[\dXx])\b")
CAPTION_PATTERN = re.compile(
    r"^\s*(?:Fig(?:ure)?|FIG(?:URE)?|Gambar|Chart|Graph|Scheme|Diagram)\.?\s*"
    r"(\d+[A-Za-z]?(?:\.\d+)?)\s*[:.\-–—]?\s*(.*)",
    re.IGNORECASE,
)

CROSSREF_USER_AGENT = "JournalCuratorBot/1.4 (Academic Literature Screening Tool)"
BROWSER_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,text/csv,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9,id;q=0.8",
    "Referer": SCIMAGO_PAGE_URL,
    "Connection": "keep-alive",
    "Upgrade-Insecure-Requests": "1",
    "Sec-Fetch-Dest": "document",
    "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-Site": "same-origin",
}

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("journal_curator")


# ---------------------------------------------------------------------------
# Data Models
# ---------------------------------------------------------------------------


@dataclass
class ExtractedVisual:
    source_pdf: str
    page_number: int
    extraction_type: str  # "native_image" | "figure_capture" | "page_capture"
    filename: str
    saved_path: str
    width_px: int
    height_px: int
    caption: str = ""
    sha256: str = ""


@dataclass
class PaperRecord:
    filename: str
    file_path: str
    source_sha256: str = ""
    title: str = ""
    authors: str = ""
    year: Optional[int] = None
    year_source: str = ""
    doi: str = ""
    journal_title: str = ""
    publisher: str = ""
    issns: List[str] = field(default_factory=list)
    metadata_source: str = ""
    venue_category: str = ""
    first_page_snippet: str = ""

    # ScimagoJR / Scopus cross-check fields
    scimago_matched: bool = False
    scimago_match_method: str = "NOT_FOUND"
    scimago_match_score: float = 0.0
    scimago_source_id: str = ""
    scimago_journal: str = ""
    scimago_publisher: str = ""
    scimago_quartile: str = "UNRANKED"
    scimago_sjr_score: str = ""
    scimago_h_index: str = ""
    scimago_categories: str = ""
    scimago_url: str = ""
    publisher_in_scimago: bool = False
    publisher_quartile_summary: str = ""

    # Scopus API diagnostics and CiteScore metrics (never treated as SJR quartile)
    scopus_api_status: str = "not_attempted"
    scopus_api_http_status: str = ""
    scopus_api_diagnostic: str = ""
    scopus_source_id: str = ""
    scopus_journal: str = ""
    scopus_publisher: str = ""
    scopus_issns: List[str] = field(default_factory=list)
    scopus_sjr_score: str = ""
    scopus_sjr_year: str = ""
    scopus_citescore: str = ""
    scopus_citescore_year: str = ""
    scopus_citescore_percentile: str = ""
    scopus_citescore_quartile: str = "UNRANKED"
    scopus_subject_ranks_json: str = "[]"

    # Screening decision
    year_pass: bool = False
    quartile_pass: bool = False
    curated_pass: bool = False
    fail_reasons: List[str] = field(default_factory=list)

    # Visual extraction summary
    visuals_count: int = 0
    figures_folder: str = ""
    visuals: List[ExtractedVisual] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Normalization & Utility Helpers
# ---------------------------------------------------------------------------


def clean_html_text(text: str) -> str:
    if not text:
        return ""
    unescaped = html.unescape(str(text))
    return re.sub(r"\s+", " ", unescaped).strip()


def normalize_text(text: str) -> str:
    if not text:
        return ""
    text = clean_html_text(text).lower().replace("&", " and ")
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def normalize_issn(issn: str) -> str:
    return re.sub(r"[^0-9X]", "", (issn or "").upper())


def sha256_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def clean_doi(raw_doi: str) -> str:
    doi = raw_doi.strip().rstrip(".,;)]}>")
    while doi.endswith(")") and doi.count(")") > doi.count("("):
        doi = doi[:-1]
    return doi


def clean_filename_to_title(stem: str) -> str:
    s = re.sub(r"^\d+[-_\s]+", "", stem)
    s = re.sub(r"^[A-Za-zÀ-ÿ&\s.\-]+?\(\d{4}\)[,_\-\s]+", "", s)
    s = re.sub(r"([a-z])([A-Z])", r"\1 \2", s)
    s = re.sub(r"[_]+", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def sanitize_slug(name: str, max_len: int = 55) -> str:
    slug = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", name)
    slug = re.sub(r"[\s_]+", "_", slug).strip("._ ")
    if len(slug) > max_len:
        slug = slug[:max_len].rstrip("._ ")
    return slug or "paper"


def quartile_meets_threshold(quartile: str, min_quartile: str) -> bool:
    q_rank = QUARTILE_RANK.get((quartile or "").strip().upper())
    min_rank = QUARTILE_RANK.get((min_quartile or "Q4").strip().upper(), 4)
    return q_rank is not None and q_rank <= min_rank


def percentile_to_quartile(percentile: float) -> str:
    """Convert Scopus CiteScore percentile (0-100) to Q1-Q4."""
    if percentile >= 75.0:
        return "Q1"
    if percentile >= 50.0:
        return "Q2"
    if percentile >= 25.0:
        return "Q3"
    return "Q4"


def classify_venue(filename: str, journal_title: str, source_type: str = "") -> str:
    fn_low = filename.lower()
    jt_low = (journal_title or "").lower()
    st_low = (source_type or "").lower()

    if any(k in fn_low for k in ("skripsi", "thesis", "dissertation", "tugas akhir", "laporan")):
        return "THESIS_OR_REPORT"
    if st_low == "conference" or any(
        k in jt_low for k in ("conference", "proceedings", "symposium", "workshop", "congress")
    ):
        return "CONFERENCE_PROCEEDINGS"
    if st_low == "repository" or any(k in jt_low for k in ("arxiv", "preprint", "ssrn", "biorxiv")):
        return "PREPRINT_OR_REPOSITORY"
    if journal_title:
        return "JOURNAL"
    return "UNKNOWN"


def _looks_like_scimago_csv(content: bytes) -> bool:
    if not content or len(content) < 100:
        return False
    head = content[:1024].decode("utf-8-sig", errors="ignore").lower()
    if "<html" in head or "<!doctype html" in head or "just a moment" in head:
        return False
    return "title" in head and ("sjr" in head or "sourceid" in head or "issn" in head)


def _discover_local_scimago_csv(search_dirs: Sequence[Path]) -> Optional[Path]:
    candidates: List[Path] = []
    for directory in search_dirs:
        if not directory or not directory.exists():
            continue
        for pattern in ("scimagojr*.csv", "*scimago*.csv", "sjr*.csv"):
            for path in directory.glob(pattern):
                if path.is_file() and path.stat().st_size > 100:
                    try:
                        if _looks_like_scimago_csv(path.read_bytes()[:2048]):
                            candidates.append(path)
                    except OSError:
                        continue
    if not candidates:
        return None
    candidates.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    return candidates[0]


# ---------------------------------------------------------------------------
# Previous Report Loader & Manual Overrides
# ---------------------------------------------------------------------------


def find_latest_report(report_dir: Path) -> Optional[Path]:
    if not report_dir.exists():
        return None
    xmls = sorted(report_dir.glob("journal_curation_report_*.xml"), key=lambda p: p.stat().st_mtime, reverse=True)
    if xmls:
        return xmls[0]
    xlsxs = sorted(report_dir.glob("journal_curation_report_*.xlsx"), key=lambda p: p.stat().st_mtime, reverse=True)
    if xlsxs:
        return xlsxs[0]
    return None


def load_retry_targets_from_report(report_path: Path) -> Tuple[Set[str], Set[str]]:
    retry_filenames: Set[str] = set()
    already_passed: Set[str] = set()
    suffix = report_path.suffix.lower()

    if suffix == ".xml":
        tree = ET.parse(str(report_path))
        root = tree.getroot()
        for paper_el in root.findall("./Papers/Paper"):
            status = (paper_el.attrib.get("status") or "").upper()
            fn = (paper_el.findtext("Filename") or "").strip()
            year_pass = (paper_el.findtext("YearPass") or "").strip().lower() == "true"
            if not fn:
                continue
            if status == "PASS":
                already_passed.add(fn)
            elif year_pass:
                retry_filenames.add(fn)
    elif suffix == ".xlsx":
        if openpyxl is None:
            raise RuntimeError("openpyxl is required to read .xlsx reports.")
        wb = openpyxl.load_workbook(str(report_path), read_only=True, data_only=True)
        try:
            ws = wb["Screening_Results"] if "Screening_Results" in wb.sheetnames else wb.active
            rows = list(ws.iter_rows(values_only=True))
            if not rows:
                return retry_filenames, already_passed
            header_map = {str(h or "").strip().lower(): i for i, h in enumerate(rows[0])}
            fn_i = header_map.get("filename", 0)
            st_i = header_map.get("status", 1)
            yp_i = header_map.get("year_pass", 7)
            for row in rows[1:]:
                fn = str(row[fn_i] or "").strip() if fn_i < len(row) else ""
                st = str(row[st_i] or "").strip().upper() if st_i < len(row) else ""
                yp = str(row[yp_i] or "").strip().upper() if yp_i < len(row) else ""
                if not fn:
                    continue
                if st == "PASS":
                    already_passed.add(fn)
                elif yp in ("YES", "TRUE", "1"):
                    retry_filenames.add(fn)
        finally:
            wb.close()
    else:
        raise ValueError(f"Unsupported report format for --from-report: {report_path}")

    return retry_filenames, already_passed


def load_manual_overrides(csv_path: Optional[Path]) -> Dict[str, str]:
    overrides: Dict[str, str] = {}
    if not csv_path or not csv_path.exists():
        return overrides
    raw = csv_path.read_text(encoding="utf-8-sig", errors="replace")
    delim = ";" if raw[:512].count(";") > raw[:512].count(",") else ","
    reader = csv.DictReader(io.StringIO(raw), delimiter=delim)
    for row in reader:
        norm_row = {(k or "").strip().lower(): (v or "").strip() for k, v in row.items()}
        fn = norm_row.get("filename", "")
        q = norm_row.get("quartile", "").upper()
        if fn and q in VALID_OVERRIDE_VALUES:
            overrides[fn] = q
    if overrides:
        logger.info("Loaded %d manual override(s) from %s", len(overrides), csv_path)
    return overrides


def save_manual_overrides(csv_path: Path, overrides: Dict[str, str]) -> None:
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Filename", "Quartile"])
        for fn in sorted(overrides.keys()):
            writer.writerow([fn, overrides[fn]])


# ---------------------------------------------------------------------------
# ScimagoJR Database Loader, CSV Matcher, Scopus API & Web Search Fallback
# ---------------------------------------------------------------------------


def parse_scimago_search_html(html_text: str, target_title: str = "") -> Optional[Tuple[str, str]]:
    link_pattern = re.compile(
        r'href=["\']journalsearch\.php\?q=(\d+)&(?:amp;)?tip=sid[^"\']*["\'][^>]*>(.*?)</a>',
        re.IGNORECASE | re.DOTALL,
    )
    matches = link_pattern.findall(html_text)
    if not matches:
        return None

    norm_target = normalize_text(target_title)
    best_sid = ""
    best_title = ""
    best_score = -1.0

    for sid, raw_inner in matches[:8]:
        clean_title = clean_html_text(re.sub(r"<[^>]+>", " ", raw_inner))
        if not clean_title:
            continue
        if not norm_target:
            return sid, clean_title
        score = difflib.SequenceMatcher(None, norm_target, normalize_text(clean_title)).ratio()
        if score > best_score:
            best_score = score
            best_sid = sid
            best_title = clean_title

    if best_sid and (not norm_target or best_score >= 0.72):
        return best_sid, best_title
    return None


def parse_scimago_profile_quartile(html_text: str) -> Tuple[str, str]:
    pub_match = re.search(
        r"<h2[^>]*>\s*Publisher\s*</h2>\s*<p[^>]*>(.*?)</p>",
        html_text,
        re.IGNORECASE | re.DOTALL,
    )
    publisher = clean_html_text(re.sub(r"<[^>]+>", " ", pub_match.group(1))) if pub_match else ""

    table_qs = re.findall(r"<td[^>]*>\s*(Q[1-4])\s*</td>", html_text, re.IGNORECASE)
    if not table_qs:
        q_section = re.search(
            r"Quartiles(.*?)(?:SJR|Citations per document|</iframe>|$)",
            html_text,
            re.IGNORECASE | re.DOTALL,
        )
        if q_section:
            table_qs = re.findall(r"\b(Q[1-4])\b", q_section.group(1))

    if not table_qs:
        return "UNRANKED", publisher

    recent_qs = [q.upper() for q in table_qs[-6:] if q.upper() in QUARTILE_RANK]
    if not recent_qs:
        return "UNRANKED", publisher
    best_q = min(recent_qs, key=lambda q: QUARTILE_RANK[q])
    return best_q, publisher


def query_scopus_serial_api(
    issns: Sequence[str],
    journal_title: str,
    api_key: str,
    session: Optional[Any] = None,
    diagnostics: Optional[Dict[str, Any]] = None,
    publisher: str = "",
) -> Optional[Dict[str, Any]]:
    """
    Query the Elsevier Serial Title API for Scopus source identity and CiteScore
    metrics. CiteScore percentile/quartile is supplemental metadata; it is NOT
    an SJR/Scimago quartile and must never satisfy the Scimago screening gate.
    """
    if resolve_scopus_serial is None:
        if diagnostics is not None:
            diagnostics.update({
                "api_status": "client_unavailable",
                "diagnostic": "scopus_serial_api.py could not be imported",
                "http_status": "",
            })
        return None

    resolved = resolve_scopus_serial(
        issns=issns,
        journal_title=journal_title,
        publisher=publisher,
        api_key=api_key,
        inst_token=os.environ.get("SCOPUS_INST_TOKEN", ""),
        session=session,
    )
    if diagnostics is not None:
        diagnostics.update(resolved)

    source = resolved.get("source")
    if not isinstance(source, dict):
        return None

    return {
        "sourceid": source.get("source_id", ""),
        "journal": source.get("title", ""),
        "publisher": source.get("publisher", ""),
        "issns": source.get("issns", []),
        "citescore": source.get("citescore", ""),
        "citescore_year": source.get("citescore_year"),
        "percentile": source.get("citescore_percentile"),
        "citescore_quartile": source.get("citescore_quartile", "UNRANKED"),
        "subject_ranks": source.get("citescore_subject_ranks", []),
        "sjr": source.get("sjr_score", ""),
        "sjr_year": source.get("sjr_year"),
        "url": source.get("scopus_url", ""),
        "api_status": resolved.get("api_status", ""),
    }


def query_web_search_scimago(
    journal_title: str,
    paper_title: str = "",
    session: Optional[Any] = None,
) -> Optional[Dict[str, str]]:
    """
    Web search fallback (via DuckDuckGo HTML endpoint, no CAPTCHA) BEFORE giving up
    on ScimagoJR. Extracts scimagojr.com source ID or quartile mentions from snippets.
    """
    if requests is None or (not journal_title and not paper_title):
        return None

    http = session or requests
    headers = {"User-Agent": BROWSER_HEADERS["User-Agent"]}

    queries = []
    if journal_title:
        queries.append(f'site:scimagojr.com "{journal_title}"')
        queries.append(f'"{journal_title}" scimago quartile')
    elif paper_title:
        queries.append(f'"{paper_title[:120]}" scimagojr OR journal')

    for q in queries:
        try:
            resp = http.post(DDG_HTML_URL, data={"q": q}, headers=headers, timeout=15)
            if resp.status_code != 200:
                continue
            body = resp.text

            # Look for direct scimagojr.com/journalsearch.php?q=<sid> links in search results
            sid_match = re.search(
                r"scimagojr\.com/journalsearch\.php\?q=(\d+)(?:&amp;|&)tip=sid",
                body,
                re.IGNORECASE,
            )
            q_match = re.search(r"\b(Q[1-4])\b", body)
            if sid_match:
                return {
                    "sourceid": sid_match.group(1),
                    "url": f"{SCIMAGO_SEARCH_URL}?q={sid_match.group(1)}&tip=sid",
                    "quartile_hint": q_match.group(1).upper() if q_match else "",
                }
        except Exception as exc:
            logger.debug("Web search fallback failed for '%s': %s", q, exc)
    return None


class ScimagoDatabase:
    """Loads ScimagoJR CSV ranking data and performs ISSN, Journal, Publisher, Scopus & Live matching."""

    def __init__(self) -> None:
        self.rows: List[Dict[str, str]] = []
        self.by_issn: Dict[str, Dict[str, str]] = {}
        self.by_title: Dict[str, Dict[str, str]] = {}
        self.by_publisher: Dict[str, List[Dict[str, str]]] = {}
        self.title_keys: List[str] = []
        self._live_cache: Dict[str, Optional[Dict[str, Any]]] = {}
        self._live_session: Optional[Any] = None

    @staticmethod
    def _download_scimago_csv(cache_path: Path) -> Optional[Path]:
        if requests is not None:
            logger.info("Downloading latest ScimagoJR dataset from %s ...", SCIMAGO_CSV_URL)
            try:
                sess = requests.Session()
                sess.headers.update(BROWSER_HEADERS)
                sess.get(SCIMAGO_PAGE_URL, timeout=20)
                resp = sess.get(SCIMAGO_CSV_URL, timeout=60)
                if resp.status_code == 200 and _looks_like_scimago_csv(resp.content):
                    cache_path.parent.mkdir(parents=True, exist_ok=True)
                    cache_path.write_bytes(resp.content)
                    logger.info("Saved ScimagoJR dataset cache to: %s", cache_path)
                    return cache_path
                logger.warning("Browser-header download returned HTTP %s.", resp.status_code)
            except Exception as exc:
                logger.warning("requests download failed (%s).", exc)

        curl_bin = shutil.which("curl.exe") or shutil.which("curl")
        if curl_bin:
            logger.info("Trying native curl fallback to download ScimagoJR CSV ...")
            cache_path.parent.mkdir(parents=True, exist_ok=True)
            tmp_target = cache_path.with_suffix(".csv.tmp")
            cmd = [
                curl_bin,
                "-sSL",
                "--max-time", "60",
                "-A", BROWSER_HEADERS["User-Agent"],
                "-e", SCIMAGO_PAGE_URL,
                "-H", f"Accept: {BROWSER_HEADERS['Accept']}",
                "-H", f"Accept-Language: {BROWSER_HEADERS['Accept-Language']}",
                "-o", str(tmp_target),
                SCIMAGO_CSV_URL,
            ]
            try:
                subprocess.run(cmd, check=False, capture_output=True)
                if tmp_target.exists() and _looks_like_scimago_csv(tmp_target.read_bytes()[:2048]):
                    tmp_target.replace(cache_path)
                    logger.info("Downloaded ScimagoJR CSV via curl -> %s", cache_path)
                    return cache_path
                if tmp_target.exists():
                    tmp_target.unlink(missing_ok=True)
            except Exception as exc:
                logger.warning("curl fallback failed (%s).", exc)

        return None

    @classmethod
    def load_or_download(
        cls,
        cache_path: Path,
        custom_csv_path: Optional[Path] = None,
        offline: bool = False,
        refresh_days: int = 30,
    ) -> "ScimagoDatabase":
        db = cls()
        csv_file: Optional[Path] = None

        if custom_csv_path and custom_csv_path.exists():
            csv_file = custom_csv_path
            logger.info("Using user-provided ScimagoJR CSV: %s", csv_file)
        elif cache_path.exists() and _looks_like_scimago_csv(cache_path.read_bytes()[:2048]) and (
            offline or (time.time() - cache_path.stat().st_mtime) < refresh_days * 86400
        ):
            csv_file = cache_path
            logger.info("Using cached ScimagoJR CSV: %s", csv_file)

        if csv_file is None:
            search_dirs = [
                cache_path.parent,
                Path.cwd(),
                Path(__file__).resolve().parent,
                Path.home() / "Downloads",
            ]
            discovered = _discover_local_scimago_csv(search_dirs)
            if discovered is not None:
                csv_file = discovered
                logger.info("Auto-detected local ScimagoJR CSV: %s", csv_file)

        if csv_file is None and not offline:
            csv_file = cls._download_scimago_csv(cache_path)

        if csv_file and csv_file.exists():
            db._parse_csv(csv_file)
        else:
            logger.error(
                "ScimagoJR CSV unavailable. Open %s in Edge/Chrome, save it to Downloads or %s, then re-run.",
                SCIMAGO_CSV_URL,
                cache_path.parent,
            )
        return db

    def _parse_csv(self, csv_path: Path) -> None:
        raw_text = csv_path.read_text(encoding="utf-8-sig", errors="replace")
        sample = raw_text[:4096]
        delimiter = ";" if sample.count(";") >= sample.count(",") else ","
        reader = csv.DictReader(io.StringIO(raw_text), delimiter=delimiter)

        count = 0
        for raw_row in reader:
            row = {(k or "").strip().lower(): (v or "").strip() for k, v in raw_row.items()}
            title = clean_html_text(row.get("title", ""))
            if not title:
                continue

            quartile_raw = (
                row.get("sjr best quartile")
                or row.get("best quartile")
                or row.get("quartile")
                or ""
            ).upper().strip()
            if quartile_raw not in QUARTILE_RANK:
                quartile_raw = "UNRANKED"

            entry = {
                "sourceid": row.get("sourceid", ""),
                "title": title,
                "type": row.get("type", ""),
                "issn": row.get("issn", ""),
                "sjr": row.get("sjr", ""),
                "quartile": quartile_raw,
                "h_index": row.get("h index", "") or row.get("h-index", ""),
                "publisher": clean_html_text(row.get("publisher", "")),
                "categories": row.get("categories", ""),
            }

            self.rows.append(entry)
            count += 1

            for token in re.split(r"[,;\s]+", entry["issn"]):
                norm_i = normalize_issn(token)
                if len(norm_i) == 8 and norm_i not in self.by_issn:
                    self.by_issn[norm_i] = entry

            norm_t = normalize_text(title)
            if norm_t and norm_t not in self.by_title:
                self.by_title[norm_t] = entry

            norm_p = normalize_text(entry["publisher"])
            if norm_p:
                self.by_publisher.setdefault(norm_p, []).append(entry)

        self.title_keys = list(self.by_title.keys())
        logger.info(
            "Loaded ScimagoJR database: %d titles, %d ISSNs, %d publishers.",
            count,
            len(self.by_issn),
            len(self.by_publisher),
        )

    def _publisher_summary(self, publisher: str) -> Tuple[bool, str, Optional[str]]:
        norm_p = normalize_text(publisher)
        if not norm_p:
            return False, "", None

        matched_entries: List[Dict[str, str]] = []
        if norm_p in self.by_publisher:
            matched_entries = self.by_publisher[norm_p]
        else:
            tokens = [t for t in norm_p.split() if len(t) >= 3]
            if tokens:
                for p_key, entries in self.by_publisher.items():
                    if norm_p in p_key or p_key in norm_p:
                        matched_entries.extend(entries)
                        if len(matched_entries) >= 500:
                            break

        if not matched_entries:
            return False, "", None

        q_counts = {"Q1": 0, "Q2": 0, "Q3": 0, "Q4": 0}
        for item in matched_entries:
            q = item["quartile"]
            if q in q_counts:
                q_counts[q] += 1

        present_qs = [q for q in ("Q1", "Q2", "Q3", "Q4") if q_counts[q] > 0]
        best_q = present_qs[0] if present_qs else None
        summary = ", ".join(f"{q}:{q_counts[q]}" for q in ("Q1", "Q2", "Q3", "Q4") if q_counts[q] > 0)
        summary_str = f"{len(matched_entries)} titles ({summary or 'unranked'})"
        return True, summary_str, best_q

    def lookup_live_web(
        self,
        issns: Sequence[str],
        journal_title: str,
        paper_title: str = "",
    ) -> Optional[Dict[str, Any]]:
        """
        Live lookup via:
        1) Web Search (DuckDuckGo -> site:scimagojr.com) to get exact Scimago profile ID
        2) Direct scimagojr.com/journalsearch.php query
        """
        if requests is None:
            return None

        cache_key = f"{','.join(normalize_issn(i) for i in issns)}|{normalize_text(journal_title)}"
        if cache_key in self._live_cache:
            return self._live_cache[cache_key]

        if self._live_session is None:
            self._live_session = requests.Session()
            self._live_session.headers.update(BROWSER_HEADERS)

        # Step A: Try Web Search first to avoid ScimagoJR's strict search returning "No results"
        web_hit = query_web_search_scimago(journal_title, paper_title=paper_title, session=self._live_session)
        if web_hit and web_hit.get("sourceid"):
            sid = web_hit["sourceid"]
            profile_url = web_hit["url"]
            try:
                prof_resp = self._live_session.get(profile_url, timeout=18)
                if prof_resp.status_code == 200:
                    q_val, pub_val = parse_scimago_profile_quartile(prof_resp.text)
                    if q_val == "UNRANKED" and web_hit.get("quartile_hint"):
                        q_val = web_hit["quartile_hint"]
                    if q_val in QUARTILE_RANK:
                        found = {
                            "sourceid": sid,
                            "journal": journal_title,
                            "publisher": pub_val,
                            "quartile": q_val,
                            "url": profile_url,
                        }
                        self._live_cache[cache_key] = found
                        return found
            except Exception as exc:
                logger.debug("Web-discovered Scimago profile fetch failed (%s): %s", profile_url, exc)

        # Step B: Direct ScimagoJR search fallback
        queries: List[Tuple[str, str]] = []
        for raw_issn in issns:
            norm_i = normalize_issn(raw_issn)
            if len(norm_i) == 8:
                queries.append((norm_i, ""))
        if journal_title:
            queries.append((journal_title, journal_title))

        found: Optional[Dict[str, Any]] = None
        for q_str, expected_title in queries:
            try:
                resp = self._live_session.get(SCIMAGO_SEARCH_URL, params={"q": q_str}, timeout=18)
                if resp.status_code != 200:
                    continue
                parsed = parse_scimago_search_html(resp.text, target_title=expected_title)
                if not parsed:
                    continue
                sid, matched_title = parsed
                profile_url = f"{SCIMAGO_SEARCH_URL}?q={sid}&tip=sid"
                time.sleep(0.35)
                prof_resp = self._live_session.get(profile_url, timeout=18)
                if prof_resp.status_code != 200:
                    continue
                q_val, pub_val = parse_scimago_profile_quartile(prof_resp.text)
                found = {
                    "sourceid": sid,
                    "journal": matched_title,
                    "publisher": pub_val,
                    "quartile": q_val,
                    "url": profile_url,
                }
                break
            except Exception as exc:
                logger.debug("Live ScimagoJR lookup failed for '%s': %s", q_str, exc)

        self._live_cache[cache_key] = found
        return found

    def match(
        self,
        issns: Sequence[str],
        journal_title: str,
        publisher: str,
        paper_title: str = "",
        allow_publisher_fallback: bool = False,
        fuzzy_threshold: float = 0.88,
        enable_live_fallback: bool = False,
        scopus_api_key: str = "",
        http_session: Optional[Any] = None,
    ) -> Dict[str, Any]:
        """
        Matching cascade:
        1. ScimagoJR CSV (ISSN -> Exact Journal -> Fuzzy Journal)
        2. Scopus Serial Title API for separate Scopus/CiteScore diagnostics
        3. Web Search + Live ScimagoJR profile lookup
        4. Optional legacy Publisher-level fallback

        Only ScimagoJR-backed results populate scimago_quartile. CiteScore
        percentile/quartile is retained in separate scopus_* fields.
        """
        pub_found, pub_summary, pub_best_q = self._publisher_summary(publisher)
        result: Dict[str, Any] = {
            "matched": False,
            "method": "NOT_FOUND",
            "score": 0.0,
            "sourceid": "",
            "journal": "",
            "publisher": "",
            "quartile": "UNRANKED",
            "sjr": "",
            "h_index": "",
            "categories": "",
            "url": "",
            "publisher_in_scimago": pub_found,
            "publisher_quartile_summary": pub_summary,
            "scopus_api_status": "not_attempted",
            "scopus_api_http_status": "",
            "scopus_api_diagnostic": "",
            "scopus_source_id": "",
            "scopus_journal": "",
            "scopus_publisher": "",
            "scopus_issns": [],
            "scopus_sjr_score": "",
            "scopus_sjr_year": "",
            "scopus_citescore": "",
            "scopus_citescore_year": "",
            "scopus_citescore_percentile": "",
            "scopus_citescore_quartile": "UNRANKED",
            "scopus_subject_ranks": [],
        }

        def _populate(entry: Dict[str, str], method: str, score: float) -> Dict[str, Any]:
            sid = entry.get("sourceid", "")
            result.update(
                {
                    "matched": True,
                    "method": method,
                    "score": round(score, 3),
                    "sourceid": sid,
                    "journal": entry.get("title", ""),
                    "publisher": entry.get("publisher", ""),
                    "quartile": entry.get("quartile", "UNRANKED"),
                    "sjr": entry.get("sjr", ""),
                    "h_index": entry.get("h_index", ""),
                    "categories": entry.get("categories", ""),
                    "url": (
                        f"{SCIMAGO_SEARCH_URL}?q={sid}&tip=sid"
                        if sid
                        else f"{SCIMAGO_SEARCH_URL}?q={urllib.parse.quote(entry.get('title', ''))}"
                    ),
                }
            )
            return result

        # 1. Exact ISSN match in ScimagoJR CSV
        for raw_issn in issns:
            norm_i = normalize_issn(raw_issn)
            if norm_i in self.by_issn:
                return _populate(self.by_issn[norm_i], "ISSN_EXACT", 1.0)

        # 2. Exact normalized Journal Title match in ScimagoJR CSV
        title_variants = [normalize_text(journal_title)]
        if ":" in (journal_title or ""):
            title_variants.append(normalize_text(journal_title.split(":")[0]))
        for norm_j in title_variants:
            if norm_j and norm_j in self.by_title:
                return _populate(self.by_title[norm_j], "JOURNAL_EXACT", 1.0)

        # 3. Fuzzy Journal Title match in ScimagoJR CSV
        norm_j = title_variants[0]
        if norm_j and self.title_keys:
            candidates = difflib.get_close_matches(
                norm_j, self.title_keys, n=5, cutoff=max(0.76, fuzzy_threshold - 0.06)
            )
            best_entry: Optional[Dict[str, str]] = None
            best_score = 0.0
            norm_p = normalize_text(publisher)

            for cand_key in candidates:
                entry = self.by_title[cand_key]
                ratio = difflib.SequenceMatcher(None, norm_j, cand_key).ratio()
                entry_p = normalize_text(entry.get("publisher", ""))
                pub_bonus = 0.05 if (norm_p and entry_p and (norm_p in entry_p or entry_p in norm_p)) else 0.0
                total_score = min(1.0, ratio + pub_bonus)
                if total_score > best_score:
                    best_score = total_score
                    best_entry = entry

            if best_entry and best_score >= fuzzy_threshold:
                return _populate(best_entry, "JOURNAL_FUZZY", best_score)

        # 4. Scopus Serial Title API is an independent source check only.
        # Its CiteScore percentile/quartile must not be copied into ScimagoQuartile.
        if scopus_api_key and (issns or journal_title):
            scopus_diagnostics: Dict[str, Any] = {}
            scopus_hit = query_scopus_serial_api(
                issns, journal_title, scopus_api_key,
                session=http_session, diagnostics=scopus_diagnostics, publisher=publisher,
            )
            result["scopus_api_status"] = scopus_diagnostics.get("api_status", "unknown")
            result["scopus_api_http_status"] = scopus_diagnostics.get("http_status") or ""
            result["scopus_api_diagnostic"] = scopus_diagnostics.get("diagnostic", "")
            if scopus_hit:
                result.update({
                    "scopus_source_id": scopus_hit.get("sourceid", ""),
                    "scopus_journal": scopus_hit.get("journal", ""),
                    "scopus_publisher": scopus_hit.get("publisher", ""),
                    "scopus_issns": scopus_hit.get("issns", []),
                    "scopus_sjr_score": scopus_hit.get("sjr", ""),
                    "scopus_sjr_year": scopus_hit.get("sjr_year") or "",
                    "scopus_citescore": scopus_hit.get("citescore", ""),
                    "scopus_citescore_year": scopus_hit.get("citescore_year") or "",
                    "scopus_citescore_percentile": scopus_hit.get("percentile"),
                    "scopus_citescore_quartile": scopus_hit.get("citescore_quartile", "UNRANKED"),
                    "scopus_subject_ranks": scopus_hit.get("subject_ranks", []),
                })


        elif not scopus_api_key:
            result["scopus_api_status"] = "credentials_missing"

        # 5. Web Search (DuckDuckGo) + Live ScimagoJR Web Lookup Fallback.
        # When Scopus identifies a serial, reuse its exact title/ISSNs as search hints.
        if enable_live_fallback and (issns or journal_title or paper_title):
            live_issns = list(dict.fromkeys(list(issns) + list(result.get("scopus_issns") or [])))
            live_title = result.get("scopus_journal") or journal_title
            live_hit = self.lookup_live_web(live_issns, live_title, paper_title=paper_title)
            if live_hit:
                result.update(
                    {
                        "matched": True,
                        "method": "WEB_SCIMAGO_LIVE",
                        "score": 0.94,
                        "sourceid": live_hit["sourceid"],
                        "journal": live_hit["journal"],
                        "publisher": live_hit["publisher"] or publisher,
                        "quartile": live_hit["quartile"],
                        "url": live_hit["url"],
                    }
                )
                return result

        # 6. Optional Publisher fallback
        if allow_publisher_fallback and pub_found and pub_best_q:
            result.update(
                {
                    "matched": True,
                    "method": "PUBLISHER_FALLBACK",
                    "score": 0.5,
                    "publisher": publisher,
                    "quartile": pub_best_q,
                    "url": f"{SCIMAGO_SEARCH_URL}?q={urllib.parse.quote(publisher)}",
                }
            )
            return result

        return result


# ---------------------------------------------------------------------------
# Metadata Extraction (Local PDF + Crossref + OpenAlex + Semantic Scholar)
# ---------------------------------------------------------------------------


def _extract_first_page_visual_title(page: "fitz.Page") -> str:
    try:
        page_dict = page.get_text("dict")
    except Exception:
        return ""

    page_h = page.rect.height or 800.0
    spans: List[Tuple[float, float, str]] = []
    for block in page_dict.get("blocks", []):
        if block.get("type") != 0:
            continue
        bbox = block.get("bbox") or (0, 0, 0, 0)
        if bbox[1] > page_h * 0.55:
            continue
        for line in block.get("lines", []):
            line_text_parts: List[str] = []
            max_size = 0.0
            for sp in line.get("spans", []):
                txt = (sp.get("text") or "").strip()
                if txt:
                    line_text_parts.append(txt)
                    max_size = max(max_size, float(sp.get("size") or 0.0))
            line_text = " ".join(line_text_parts).strip()
            if len(line_text) >= 4 and max_size >= 11.0:
                spans.append((max_size, float(bbox[1]), line_text))

    if not spans:
        return ""
    top_size = max(s[0] for s in spans)
    title_lines = [txt for sz, _, txt in spans if sz >= top_size * 0.88]
    candidate = re.sub(r"\s+", " ", " ".join(title_lines)).strip()
    return candidate[:260] if len(candidate) >= 12 else ""


def extract_pdf_local_hints(pdf_path: Path, deep_scan: bool = False) -> Dict[str, Any]:
    hints: Dict[str, Any] = {
        "doi": "",
        "issns": [],
        "year": None,
        "year_source": "",
        "title": "",
        "visual_title": "",
        "filename_title": clean_filename_to_title(pdf_path.stem),
        "publisher": "",
        "first_page_text": "",
    }

    if fitz is None:
        raise RuntimeError("PyMuPDF is required. Install it via: pip install PyMuPDF")

    doc = fitz.open(str(pdf_path))
    try:
        meta = doc.metadata or {}
        pdf_title = clean_html_text(meta.get("title") or "")
        if pdf_title and len(pdf_title) > 10 and not pdf_title.lower().startswith(("microsoft word", "untitled", "arxiv:")):
            hints["title"] = pdf_title

        if len(doc) > 0:
            hints["visual_title"] = _extract_first_page_visual_title(doc[0])

        page_indices = list(range(min(4 if deep_scan else 2, len(doc))))
        if deep_scan and len(doc) > 4:
            page_indices.append(len(doc) - 1)

        pages_text = [doc[i].get_text("text") or "" for i in page_indices]
        combined_text = "\n".join(pages_text)
        hints["first_page_text"] = pages_text[0] if pages_text else ""

        meta_blob = " ".join(str(v) for v in meta.values() if v)
        doi_match = DOI_PATTERN.search(meta_blob) or DOI_PATTERN.search(combined_text)
        if doi_match:
            hints["doi"] = clean_doi(doi_match.group(1))

        hints["issns"] = list(dict.fromkeys(ISSN_PATTERN.findall(combined_text)))

        if not hints["title"]:
            hints["title"] = hints["visual_title"] or hints["filename_title"]

        current_year = dt.datetime.now().year

        fn_years = [int(y) for y in YEAR_PATTERN.findall(pdf_path.name) if 1980 <= int(y) <= current_year]
        if fn_years:
            hints["year"] = max(fn_years)
            hints["year_source"] = "filename"

        if hints["year"] is None and hints["first_page_text"]:
            pub_line_match = re.search(
                r"(?:©|copyright|published|received|accepted|available online|vol\.)[^\n]{0,50}\b(19[89]\d|20[0-3]\d)\b",
                hints["first_page_text"],
                re.IGNORECASE,
            )
            if pub_line_match:
                yr = int(pub_line_match.group(1))
                if 1980 <= yr <= current_year:
                    hints["year"] = yr
                    hints["year_source"] = "pdf_text_published"

        if hints["year"] is None:
            val = str(meta.get("creationDate") or "")
            m = re.search(r"D:(\d{4})", val)
            if m:
                yr = int(m.group(1))
                if 1980 <= yr <= current_year:
                    hints["year"] = yr
                    hints["year_source"] = "pdf_meta:creationDate"

        known_publishers = [
            "Elsevier", "Springer", "IEEE", "MDPI", "Wiley", "Taylor & Francis",
            "Nature", "IOP Publishing", "Sage", "Oxford University Press",
            "Cambridge University Press", "American Meteorological Society",
            "Frontiers", "Copernicus", "AGU", "ASCE", "ACM", "PLOS",
        ]
        for pub in known_publishers:
            if re.search(rf"\b{re.escape(pub)}\b", combined_text, re.IGNORECASE):
                hints["publisher"] = pub
                break
    finally:
        doc.close()

    return hints


def _extract_crossref_year(item: Dict[str, Any]) -> Optional[int]:
    for key in ("published-print", "published-online", "issued", "created"):
        parts = (item.get(key) or {}).get("date-parts")
        if parts and isinstance(parts, list) and parts[0] and isinstance(parts[0][0], int):
            return int(parts[0][0])
    return None


def _title_match_score(query_title: str, candidate_title: str) -> float:
    q_norm = normalize_text(query_title)
    c_norm = normalize_text(candidate_title)
    if not q_norm or not c_norm:
        return 0.0
    seq_ratio = difflib.SequenceMatcher(None, q_norm, c_norm).ratio()
    q_tokens = set(q_norm.split())
    c_tokens = set(c_norm.split())
    if len(q_tokens) >= 4:
        containment = len(q_tokens & c_tokens) / len(q_tokens)
        if containment >= 0.85 and c_norm.startswith(q_norm[:25]):
            return max(seq_ratio, 0.88)
    return seq_ratio


def query_crossref(
    doi: str,
    title_hints: Sequence[str],
    email: str = "",
    session: Optional[Any] = None,
) -> Optional[Dict[str, Any]]:
    if requests is None:
        return None

    headers = {"User-Agent": f"{CROSSREF_USER_AGENT} (mailto:{email})" if email else CROSSREF_USER_AGENT}
    http = session or requests

    if doi:
        url = f"{CROSSREF_WORKS_URL}/{urllib.parse.quote(doi, safe='')}"
        try:
            resp = http.get(url, headers=headers, timeout=15)
            if resp.status_code == 200:
                msg = resp.json().get("message")
                if isinstance(msg, dict):
                    return msg
        except Exception as exc:
            logger.debug("Crossref DOI lookup failed for %s: %s", doi, exc)

    seen_queries: Set[str] = set()
    for raw_hint in title_hints:
        hint = clean_html_text(raw_hint)
        norm_h = normalize_text(hint)
        if len(hint) < 12 or norm_h in seen_queries:
            continue
        seen_queries.add(norm_h)

        params: Dict[str, Any] = {"query.title": hint[:220], "rows": 3}
        if email:
            params["mailto"] = email
        try:
            resp = http.get(CROSSREF_WORKS_URL, params=params, headers=headers, timeout=15)
            if resp.status_code == 200:
                items = (resp.json().get("message") or {}).get("items") or []
                best_item: Optional[Dict[str, Any]] = None
                best_score = 0.0
                for cand in items:
                    cand_title = " ".join(cand.get("title") or [])
                    score = _title_match_score(hint, cand_title)
                    if score > best_score:
                        best_score = score
                        best_item = cand
                if best_item and best_score >= 0.74:
                    return best_item
        except Exception as exc:
            logger.debug("Crossref title lookup failed for '%s': %s", hint[:50], exc)

    return None


def query_openalex(
    doi: str,
    title_hints: Sequence[str],
    email: str = "",
    session: Optional[Any] = None,
) -> Optional[Dict[str, Any]]:
    if requests is None:
        return None

    headers = {"User-Agent": f"{CROSSREF_USER_AGENT} (mailto:{email})" if email else CROSSREF_USER_AGENT}
    http = session or requests

    if doi:
        url = f"{OPENALEX_WORKS_URL}/https://doi.org/{urllib.parse.quote(doi, safe='')}"
        params = {"mailto": email} if email else {}
        try:
            resp = http.get(url, params=params, headers=headers, timeout=15)
            if resp.status_code == 200:
                return resp.json()
        except Exception as exc:
            logger.debug("OpenAlex DOI lookup failed for %s: %s", doi, exc)

    seen: Set[str] = set()
    for raw_hint in title_hints:
        hint = clean_html_text(raw_hint)
        norm_h = normalize_text(hint)
        if len(hint) < 12 or norm_h in seen:
            continue
        seen.add(norm_h)

        params = {"search": hint[:200], "per-page": 3}
        if email:
            params["mailto"] = email
        try:
            resp = http.get(OPENALEX_WORKS_URL, params=params, headers=headers, timeout=15)
            if resp.status_code == 200:
                results = resp.json().get("results") or []
                best_item: Optional[Dict[str, Any]] = None
                best_score = 0.0
                for cand in results:
                    cand_title = str(cand.get("title") or "")
                    score = _title_match_score(hint, cand_title)
                    if score > best_score:
                        best_score = score
                        best_item = cand
                if best_item and best_score >= 0.74:
                    return best_item
        except Exception as exc:
            logger.debug("OpenAlex title lookup failed for '%s': %s", hint[:50], exc)

    return None


def query_semantic_scholar(
    doi: str,
    title_hints: Sequence[str],
    session: Optional[Any] = None,
) -> Optional[Dict[str, Any]]:
    """
    Query Semantic Scholar Academic Graph API (free, no key needed for light use)
    to resolve paper -> exact journal/venue name, ISSN, DOI, and year.
    """
    if requests is None:
        return None

    http = session or requests
    headers = {"User-Agent": CROSSREF_USER_AGENT}
    fields = "title,year,venue,publicationVenue,externalIds"

    if doi:
        url = f"{SEMANTIC_SCHOLAR_GRAPH_URL}/DOI:{urllib.parse.quote(doi, safe='')}"
        try:
            resp = http.get(url, params={"fields": fields}, headers=headers, timeout=15)
            if resp.status_code == 200:
                return resp.json()
        except Exception as exc:
            logger.debug("Semantic Scholar DOI lookup failed for %s: %s", doi, exc)

    seen: Set[str] = set()
    for raw_hint in title_hints:
        hint = clean_html_text(raw_hint)
        norm_h = normalize_text(hint)
        if len(hint) < 12 or norm_h in seen:
            continue
        seen.add(norm_h)

        try:
            resp = http.get(
                f"{SEMANTIC_SCHOLAR_GRAPH_URL}/search",
                params={"query": hint[:200], "limit": 3, "fields": fields},
                headers=headers,
                timeout=15,
            )
            if resp.status_code == 200:
                items = resp.json().get("data") or []
                best_item: Optional[Dict[str, Any]] = None
                best_score = 0.0
                for cand in items:
                    cand_title = str(cand.get("title") or "")
                    score = _title_match_score(hint, cand_title)
                    if score > best_score:
                        best_score = score
                        best_item = cand
                if best_item and best_score >= 0.74:
                    return best_item
        except Exception as exc:
            logger.debug("Semantic Scholar title lookup failed for '%s': %s", hint[:50], exc)

    return None


def apply_manual_decision(
    record: PaperRecord,
    decision: str,
    min_quartile: str,
    method_label: str = "MANUAL_OVERRIDE",
) -> None:
    decision = decision.strip().upper()
    record.scimago_matched = True
    record.scimago_match_method = method_label
    record.scimago_match_score = 1.0
    record.scimago_quartile = decision
    if not record.scimago_journal:
        record.scimago_journal = record.journal_title
    if not record.scimago_publisher:
        record.scimago_publisher = record.publisher

    if decision == "NON_JOURNAL":
        record.quartile_pass = True
    else:
        record.quartile_pass = quartile_meets_threshold(decision, min_quartile)

    record.fail_reasons = [r for r in record.fail_reasons if not r.startswith("Quartile ")]
    if not record.quartile_pass:
        record.fail_reasons.append(f"Quartile '{decision}' below min '{min_quartile}'")
    record.curated_pass = record.year_pass and record.quartile_pass


def prompt_interactive_review(
    record: PaperRecord,
    min_quartile: str,
    overrides: Dict[str, str],
    overrides_path: Path,
) -> None:
    search_query = record.journal_title or (record.issns[0] if record.issns else "") or record.title[:80]
    scimago_url = f"{SCIMAGO_SEARCH_URL}?q={urllib.parse.quote(search_query)}"
    scholar_url = f"https://scholar.google.com/scholar?q={urllib.parse.quote(record.title[:120] or record.filename)}"
    snippet = re.sub(r"\s+", " ", record.first_page_snippet or "")[:280]

    print("\n" + "=" * 78)
    print(f"MANUAL REVIEW NEEDED: {record.filename}")
    print("-" * 78)
    print(f"  Title    : {record.title or '-'}")
    print(f"  Year     : {record.year} ({record.year_source or '-'})")
    print(f"  Journal  : {record.journal_title or '-'}")
    print(f"  Publisher: {record.publisher or '-'}")
    print(f"  ISSN/DOI : {', '.join(record.issns) or '-'} | {record.doi or '-'}")
    print(f"  Venue    : {record.venue_category}")
    if snippet:
        print(f"  Page 1   : {snippet}...")
    print(f"  Scimago  : {scimago_url}")
    print(f"  Scholar  : {scholar_url}")
    print("-" * 78)
    print("  [Q1/Q2/Q3/Q4] Set quartile & PASS (extract visuals)")
    print("  [N]           Approve as Non-Journal (Conference/Skripsi -> extract visuals, no Q)")
    print("  [O]           Open ScimagoJR + Google Scholar in browser")
    print("  [S / Enter]   Skip (keep FAIL)")

    while True:
        try:
            choice = input("  Pilih [Q1/Q2/Q3/Q4/N/O/S]: ").strip().upper()
        except EOFError:
            choice = "S"

        if choice == "O":
            print("  -> Opening ScimagoJR & Google Scholar in browser ...")
            try:
                webbrowser.open(scimago_url)
                webbrowser.open(scholar_url)
            except Exception as exc:
                print(f"  -> Could not open browser: {exc}")
            continue
        if choice in ("", "S"):
            print("  -> Skipped (remains FAIL).")
            return
        if choice == "N":
            apply_manual_decision(record, "NON_JOURNAL", min_quartile, method_label="MANUAL_NON_JOURNAL")
            overrides[record.filename] = "NON_JOURNAL"
            save_manual_overrides(overrides_path, overrides)
            print(f"  -> Approved as NON_JOURNAL & saved to {overrides_path.name}.")
            return
        if choice in QUARTILE_RANK:
            apply_manual_decision(record, choice, min_quartile, method_label="MANUAL_VERIFIED")
            overrides[record.filename] = choice
            save_manual_overrides(overrides_path, overrides)
            print(f"  -> Set to {choice} (PASS={record.curated_pass}) & saved to {overrides_path.name}.")
            return
        print("  Input tidak valid. Ketik Q1, Q2, Q3, Q4, N, O, atau S.")


def screen_single_pdf(
    pdf_path: Path,
    scimago_db: ScimagoDatabase,
    min_year: int,
    max_year: int,
    min_quartile: str,
    offline: bool = False,
    email: str = "",
    scopus_api_key: str = "",
    allow_publisher_fallback: bool = False,
    deep_mode: bool = False,
    manual_overrides: Optional[Dict[str, str]] = None,
    http_session: Optional[Any] = None,
) -> PaperRecord:
    record = PaperRecord(filename=pdf_path.name, file_path=pdf_path.name)
    record.source_sha256 = sha256_file(pdf_path)
    hints = extract_pdf_local_hints(pdf_path, deep_scan=deep_mode)

    record.doi = hints["doi"]
    record.title = hints["title"]
    record.year = hints["year"]
    record.year_source = hints["year_source"]
    record.publisher = hints["publisher"]
    record.issns = list(hints["issns"])
    record.first_page_snippet = hints["first_page_text"][:400]
    record.metadata_source = "local_pdf"
    oa_source_type = ""

    title_candidates = [hints["visual_title"], hints["title"], hints["filename_title"]]

    # 1. Crossref REST API
    if not offline:
        cr_item = query_crossref(
            doi=record.doi,
            title_hints=title_candidates,
            email=email,
            session=http_session,
        )
        if cr_item:
            record.metadata_source = "crossref"
            cr_titles = cr_item.get("title") or []
            if cr_titles:
                record.title = clean_html_text(str(cr_titles[0]))
            cr_doi = cr_item.get("DOI")
            if cr_doi:
                record.doi = str(cr_doi).strip()
            cr_containers = cr_item.get("container-title") or []
            if cr_containers:
                record.journal_title = clean_html_text(str(cr_containers[0]))
            cr_publisher = cr_item.get("publisher")
            if cr_publisher:
                record.publisher = clean_html_text(str(cr_publisher))
            cr_issns = cr_item.get("ISSN") or []
            if cr_issns:
                record.issns = list(dict.fromkeys([*cr_issns, *record.issns]))
            cr_year = _extract_crossref_year(cr_item)
            if cr_year:
                record.year = cr_year
                record.year_source = "crossref"
            cr_authors = cr_item.get("author") or []
            if cr_authors:
                formatted_authors = [
                    f"{a.get('family', '')} {a.get('given', '')}".strip()
                    for a in cr_authors[:5]
                    if a.get("family") or a.get("given")
                ]
                if len(cr_authors) > 5:
                    formatted_authors.append("et al.")
                record.authors = "; ".join(formatted_authors)

        # 2. OpenAlex API fallback
        if not record.journal_title or not record.issns or deep_mode:
            oa_item = query_openalex(
                doi=record.doi,
                title_hints=title_candidates,
                email=email,
                session=http_session,
            )
            if oa_item:
                record.metadata_source = (
                    "openalex" if record.metadata_source == "local_pdf" else f"{record.metadata_source}+openalex"
                )
                oa_title = clean_html_text(str(oa_item.get("title") or ""))
                if oa_title and not record.title:
                    record.title = oa_title
                oa_doi = str(oa_item.get("doi") or "").replace("https://doi.org/", "").strip()
                if oa_doi and not record.doi:
                    record.doi = oa_doi
                oa_year = oa_item.get("publication_year")
                if isinstance(oa_year, int) and (record.year is None or record.year_source.startswith("pdf_meta")):
                    record.year = oa_year
                    record.year_source = "openalex"

                src = ((oa_item.get("primary_location") or {}).get("source")) or {}
                if isinstance(src, dict):
                    oa_source_type = str(src.get("type") or "")
                    if not record.journal_title and src.get("display_name"):
                        record.journal_title = clean_html_text(str(src["display_name"]))
                    if not record.publisher and src.get("host_organization_name"):
                        record.publisher = clean_html_text(str(src["host_organization_name"]))
                    oa_issns: List[str] = []
                    if src.get("issn_l"):
                        oa_issns.append(str(src["issn_l"]))
                    if isinstance(src.get("issn"), list):
                        oa_issns.extend(str(x) for x in src["issn"] if x)
                    if oa_issns:
                        record.issns = list(dict.fromkeys([*record.issns, *oa_issns]))

        # 3. Semantic Scholar API fallback (when journal or ISSN is still missing)
        if not record.journal_title or not record.issns:
            s2_item = query_semantic_scholar(
                doi=record.doi,
                title_hints=title_candidates,
                session=http_session,
            )
            if s2_item:
                record.metadata_source = (
                    "semanticscholar"
                    if record.metadata_source == "local_pdf"
                    else f"{record.metadata_source}+s2"
                )
                s2_title = clean_html_text(str(s2_item.get("title") or ""))
                if s2_title and not record.title:
                    record.title = s2_title
                s2_year = s2_item.get("year")
                if isinstance(s2_year, int) and (record.year is None or record.year_source.startswith("pdf_meta")):
                    record.year = s2_year
                    record.year_source = "semanticscholar"
                ext_ids = s2_item.get("externalIds") or {}
                if ext_ids.get("DOI") and not record.doi:
                    record.doi = str(ext_ids["DOI"]).strip()
                pub_venue = s2_item.get("publicationVenue") or {}
                if isinstance(pub_venue, dict):
                    if not oa_source_type and pub_venue.get("type"):
                        oa_source_type = str(pub_venue["type"])
                    if not record.journal_title and pub_venue.get("name"):
                        record.journal_title = clean_html_text(str(pub_venue["name"]))
                    if pub_venue.get("issn"):
                        record.issns = list(dict.fromkeys([*record.issns, str(pub_venue["issn"])]))
                if not record.journal_title and s2_item.get("venue"):
                    record.journal_title = clean_html_text(str(s2_item["venue"]))

    record.venue_category = classify_venue(record.filename, record.journal_title, oa_source_type)

    # Evaluate Year criterion first (year-only, inclusive [min_year, max_year])
    if record.year is not None and min_year <= record.year <= max_year:
        record.year_pass = True
    else:
        record.year_pass = False
        if record.year is None:
            record.fail_reasons.append("Year not detected")
        else:
            record.fail_reasons.append(f"Year {record.year} outside [{min_year}-{max_year}]")

    if manual_overrides and record.filename in manual_overrides:
        apply_manual_decision(record, manual_overrides[record.filename], min_quartile, method_label="MANUAL_OVERRIDE")
        return record

    # Match against ScimagoJR CSV -> Scopus API -> Web Search + Live ScimagoJR
    sjr = scimago_db.match(
        issns=record.issns,
        journal_title=record.journal_title,
        publisher=record.publisher,
        paper_title=record.title,
        allow_publisher_fallback=allow_publisher_fallback,
        fuzzy_threshold=0.84 if deep_mode else 0.88,
        enable_live_fallback=(not offline) and record.year_pass,
        scopus_api_key=scopus_api_key if not offline else "",
        http_session=http_session,
    )
    record.scimago_matched = sjr["matched"]
    record.scimago_match_method = sjr["method"]
    record.scimago_match_score = sjr["score"]
    record.scimago_source_id = sjr["sourceid"]
    record.scimago_journal = sjr["journal"]
    record.scimago_publisher = sjr["publisher"]
    record.scimago_quartile = sjr["quartile"]
    record.scimago_sjr_score = sjr["sjr"]
    record.scimago_h_index = sjr["h_index"]
    record.scimago_categories = sjr["categories"]
    record.scimago_url = sjr["url"]
    record.publisher_in_scimago = sjr["publisher_in_scimago"]
    record.publisher_quartile_summary = sjr["publisher_quartile_summary"]
    record.scopus_api_status = sjr.get("scopus_api_status", "not_attempted")
    record.scopus_api_http_status = str(sjr.get("scopus_api_http_status") or "")
    record.scopus_api_diagnostic = str(sjr.get("scopus_api_diagnostic") or "")
    record.scopus_source_id = str(sjr.get("scopus_source_id") or "")
    record.scopus_journal = str(sjr.get("scopus_journal") or "")
    record.scopus_publisher = str(sjr.get("scopus_publisher") or "")
    record.scopus_issns = list(sjr.get("scopus_issns") or [])
    record.scopus_sjr_score = str(sjr.get("scopus_sjr_score") or "")
    record.scopus_sjr_year = str(sjr.get("scopus_sjr_year") or "")
    record.scopus_citescore = str(sjr.get("scopus_citescore") or "")
    record.scopus_citescore_year = str(sjr.get("scopus_citescore_year") or "")
    percentile_value = sjr.get("scopus_citescore_percentile")
    record.scopus_citescore_percentile = "" if percentile_value is None else str(percentile_value)
    record.scopus_citescore_quartile = str(sjr.get("scopus_citescore_quartile") or "UNRANKED")
    record.scopus_subject_ranks_json = json.dumps(
        sjr.get("scopus_subject_ranks") or [], ensure_ascii=False, sort_keys=True,
    )

    if quartile_meets_threshold(record.scimago_quartile, min_quartile):
        record.quartile_pass = True
    else:
        record.quartile_pass = False
        record.fail_reasons.append(
            f"Quartile '{record.scimago_quartile}' below min '{min_quartile}' "
            f"(match={record.scimago_match_method}, venue={record.venue_category})"
        )

    record.curated_pass = record.year_pass and record.quartile_pass
    return record


# ---------------------------------------------------------------------------
# Visual / Figure / Graph Extraction Engine (Native + Smart Screen Capture)
# ---------------------------------------------------------------------------


def _merge_rects(rects: List["fitz.Rect"], margin: float = 12.0) -> List["fitz.Rect"]:
    if not rects:
        return []
    merged = [fitz.Rect(r) for r in rects]
    changed = True
    while changed:
        changed = False
        next_merged: List[fitz.Rect] = []
        while merged:
            current = merged.pop(0)
            expanded = fitz.Rect(
                current.x0 - margin,
                current.y0 - margin,
                current.x1 + margin,
                current.y1 + margin,
            )
            i = 0
            while i < len(merged):
                if expanded.intersects(merged[i]):
                    current = current | merged.pop(i)
                    expanded = fitz.Rect(
                        current.x0 - margin,
                        current.y0 - margin,
                        current.x1 + margin,
                        current.y1 + margin,
                    )
                    changed = True
                else:
                    i += 1
            next_merged.append(current)
        merged = next_merged
    return merged


def _detect_captions(page: "fitz.Page") -> List[Tuple["fitz.Rect", str]]:
    captions: List[Tuple[fitz.Rect, str]] = []
    for block in page.get_text("blocks"):
        if len(block) < 5:
            continue
        x0, y0, x1, y1, text = block[0], block[1], block[2], block[3], str(block[4]).strip()
        if not text:
            continue
        clean_line = re.sub(r"\s+", " ", text)
        if CAPTION_PATTERN.match(clean_line):
            captions.append((fitz.Rect(x0, y0, x1, y1), clean_line[:240]))
    return captions


def _detect_visual_regions(page: "fitz.Page") -> List["fitz.Rect"]:
    page_rect = page.rect
    page_area = max(page_rect.width * page_rect.height, 1.0)
    raw_rects: List[fitz.Rect] = []

    for info in page.get_image_info(xrefs=True):
        bbox = info.get("bbox")
        if bbox:
            r = fitz.Rect(bbox) & page_rect
            if r.width >= 60 and r.height >= 50:
                raw_rects.append(r)

    drawing_rects: List[fitz.Rect] = []
    if hasattr(page, "cluster_drawings"):
        try:
            drawing_rects = list(page.cluster_drawings(x_tolerance=8, y_tolerance=8))
        except Exception:
            drawing_rects = []
    else:
        for d in page.get_drawings():
            r = d.get("rect")
            if r and r.width >= 15 and r.height >= 15:
                drawing_rects.append(fitz.Rect(r))

    for r in drawing_rects:
        r = fitz.Rect(r) & page_rect
        area_ratio = (r.width * r.height) / page_area
        if r.width >= 90 and r.height >= 65 and area_ratio <= 0.90:
            raw_rects.append(r)

    merged = _merge_rects(raw_rects, margin=14.0)

    filtered: List[fitz.Rect] = []
    for r in merged:
        aspect = r.width / max(r.height, 1.0)
        if r.width >= 100 and r.height >= 70 and 0.12 <= aspect <= 8.5:
            filtered.append(r)
    return filtered


def extract_visuals_from_pdf(
    pdf_path: Path,
    figures_root: Path,
    visual_mode: str = "both",
    dpi: int = 250,
    min_width: int = 150,
    min_height: int = 120,
    save_figure_pages: bool = False,
) -> Tuple[Path, List[ExtractedVisual]]:
    if fitz is None:
        raise RuntimeError("PyMuPDF is required for visual extraction.")

    paper_slug = sanitize_slug(pdf_path.stem)
    paper_out_dir = figures_root / paper_slug
    paper_out_dir.mkdir(parents=True, exist_ok=True)

    extracted: List[ExtractedVisual] = []
    seen_hashes: Set[str] = set()

    doc = fitz.open(str(pdf_path))
    try:
        for page_idx in range(len(doc)):
            page = doc[page_idx]
            page_num = page_idx + 1
            captions = _detect_captions(page)
            page_has_visual = False

            if visual_mode in ("native", "both"):
                img_idx = 0
                for img_info in page.get_images(full=True):
                    xref = img_info[0]
                    try:
                        base_img = doc.extract_image(xref)
                    except Exception:
                        continue
                    if not base_img or not base_img.get("image"):
                        continue

                    w = int(base_img.get("width", 0))
                    h = int(base_img.get("height", 0))
                    if w < min_width or h < min_height:
                        continue
                    aspect = w / max(h, 1)
                    if aspect > 10.0 or aspect < 0.1:
                        continue

                    img_bytes: bytes = base_img["image"]
                    digest = hashlib.sha256(img_bytes).hexdigest()
                    if digest in seen_hashes:
                        continue
                    seen_hashes.add(digest)

                    ext = base_img.get("ext", "png").lower()
                    img_idx += 1
                    out_name = f"{paper_slug}_p{page_num:02d}_native_{img_idx:02d}.{ext}"
                    out_path = paper_out_dir / out_name
                    out_path.write_bytes(img_bytes)

                    caption_text = captions[0][1] if len(captions) == 1 else ""
                    extracted.append(
                        ExtractedVisual(
                            source_pdf=pdf_path.name,
                            page_number=page_num,
                            extraction_type="native_image",
                            filename=out_name,
                            saved_path=Path(os.path.relpath(out_path.resolve(), figures_root.resolve())).as_posix(),
                            width_px=w,
                            height_px=h,
                            caption=caption_text,
                            sha256=digest[:16],
                        )
                    )
                    page_has_visual = True

            if visual_mode in ("capture", "both"):
                regions = _detect_visual_regions(page)
                page_rect = page.rect

                for reg_idx, reg in enumerate(regions, start=1):
                    best_caption_text = ""
                    best_caption_rect: Optional[fitz.Rect] = None
                    best_dist = 95.0
                    for cap_rect, cap_text in captions:
                        horiz_overlap = min(reg.x1, cap_rect.x1) - max(reg.x0, cap_rect.x0)
                        if horiz_overlap < -40:
                            continue
                        dist = min(abs(cap_rect.y0 - reg.y1), abs(reg.y0 - cap_rect.y1))
                        if dist < best_dist:
                            best_dist = dist
                            best_caption_text = cap_text
                            best_caption_rect = cap_rect

                    clip = fitz.Rect(reg)
                    if best_caption_rect is not None:
                        clip = clip | best_caption_rect

                    pad = 8.0
                    clip = fitz.Rect(
                        max(page_rect.x0, clip.x0 - pad),
                        max(page_rect.y0, clip.y0 - pad),
                        min(page_rect.x1, clip.x1 + pad),
                        min(page_rect.y1, clip.y1 + pad),
                    )

                    pix = page.get_pixmap(clip=clip, dpi=dpi, alpha=False)
                    try:
                        if pix.width < min_width or pix.height < min_height:
                            continue
                        png_bytes = pix.tobytes("png")
                        digest = hashlib.sha256(png_bytes).hexdigest()
                        if digest in seen_hashes:
                            continue
                        seen_hashes.add(digest)

                        out_name = f"{paper_slug}_p{page_num:02d}_capture_{reg_idx:02d}.png"
                        out_path = paper_out_dir / out_name
                        out_path.write_bytes(png_bytes)

                        extracted.append(
                            ExtractedVisual(
                                source_pdf=pdf_path.name,
                                page_number=page_num,
                                extraction_type="figure_capture",
                                filename=out_name,
                                saved_path=Path(os.path.relpath(out_path.resolve(), figures_root.resolve())).as_posix(),
                                width_px=pix.width,
                                height_px=pix.height,
                                caption=best_caption_text,
                                sha256=digest[:16],
                            )
                        )
                        page_has_visual = True
                    finally:
                        pix = None

            if save_figure_pages and (page_has_visual or captions):
                pix = page.get_pixmap(dpi=max(150, dpi - 50), alpha=False)
                try:
                    out_name = f"{paper_slug}_p{page_num:02d}_fullpage.png"
                    out_path = paper_out_dir / out_name
                    pix.save(str(out_path))
                    extracted.append(
                        ExtractedVisual(
                            source_pdf=pdf_path.name,
                            page_number=page_num,
                            extraction_type="page_capture",
                            filename=out_name,
                            saved_path=Path(os.path.relpath(out_path.resolve(), figures_root.resolve())).as_posix(),
                            width_px=pix.width,
                            height_px=pix.height,
                            caption="; ".join(c[1][:80] for c in captions[:2]),
                        )
                    )
                finally:
                    pix = None
    finally:
        doc.close()

    if not extracted:
        try:
            paper_out_dir.rmdir()
        except OSError:
            pass

    return paper_out_dir, extracted


# ---------------------------------------------------------------------------
# Report Exporters (Excel .xlsx & XML .xml)
# ---------------------------------------------------------------------------


def export_excel_report(
    records: Sequence[PaperRecord],
    output_path: Path,
    min_year: int,
    max_year: int,
    min_quartile: str,
    run_mode: str = "FULL_SCREENING",
) -> Path:
    if openpyxl is None:
        raise RuntimeError("openpyxl is required for Excel export. Install via: pip install openpyxl")

    wb = openpyxl.Workbook()

    header_fill = PatternFill("solid", fgColor="1F3864")
    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    pass_fill = PatternFill("solid", fgColor="E2EFDA")
    pass_font = Font(name="Calibri", size=10, bold=True, color="274E13")
    fail_fill = PatternFill("solid", fgColor="FCE4D6")
    fail_font = Font(name="Calibri", size=10, bold=True, color="9C0006")
    link_font = Font(name="Calibri", size=10, color="0563C1", underline="single")
    body_font = Font(name="Calibri", size=10)
    bold_font = Font(name="Calibri", size=10, bold=True)
    thin_border = Border(
        left=Side(style="thin", color="D9D9D9"),
        right=Side(style="thin", color="D9D9D9"),
        top=Side(style="thin", color="D9D9D9"),
        bottom=Side(style="thin", color="D9D9D9"),
    )

    ws_sum = wb.active
    ws_sum.title = "Summary"

    total = len(records)
    passed = sum(1 for r in records if r.curated_pass)
    failed = total - passed
    total_visuals = sum(r.visuals_count for r in records)
    q_counts = {
        q: sum(1 for r in records if r.scimago_quartile == q)
        for q in ("Q1", "Q2", "Q3", "Q4", "NON_JOURNAL", "UNRANKED")
    }

    summary_rows = [
        ("Journal Bulk Screening & Visual Curation Summary", ""),
        ("Run Mode", run_mode),
        ("Generated At", dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        ("Publication Year Filter", f"{min_year} - {max_year} (year-only)"),
        ("Minimum ScimagoJR Quartile", min_quartile),
        ("", ""),
        ("Metric", "Count"),
        ("Total PDFs Processed (This Run)", total),
        ("Curated (PASS)", passed),
        ("Excluded (FAIL)", failed),
        ("Total Visuals Extracted (This Run)", total_visuals),
        ("", ""),
        ("Quartile Distribution", "Count"),
        ("Q1", q_counts["Q1"]),
        ("Q2", q_counts["Q2"]),
        ("Q3", q_counts["Q3"]),
        ("Q4", q_counts["Q4"]),
        ("Non-Journal (Approved)", q_counts["NON_JOURNAL"]),
        ("Unranked / Not Found", q_counts["UNRANKED"]),
    ]

    for row_idx, (label, val) in enumerate(summary_rows, start=1):
        c1 = ws_sum.cell(row=row_idx, column=1, value=label)
        c2 = ws_sum.cell(row=row_idx, column=2, value=val)
        if row_idx == 1:
            c1.font = Font(name="Calibri", size=14, bold=True, color="1F3864")
        elif row_idx in (7, 13):
            c1.fill = header_fill
            c2.fill = header_fill
            c1.font = header_font
            c2.font = header_font
        elif label:
            c1.font = bold_font if row_idx in (8, 9, 10, 11) else body_font
            c2.font = body_font
            c1.border = thin_border
            c2.border = thin_border

    ws_sum.column_dimensions["A"].width = 36
    ws_sum.column_dimensions["B"].width = 30

    ws_res = wb.create_sheet("Screening_Results")
    headers = [
        "Filename",
        "Status",
        "Venue_Category",
        "Fail_Reasons",
        "Title",
        "Authors",
        "Year",
        "Year_Pass",
        "Journal_Title",
        "Publisher",
        "ISSN",
        "DOI",
        "SJR_Quartile",
        "Quartile_Pass",
        "SJR_Score",
        "H_Index",
        "Match_Method",
        "Scimago_Journal",
        "Scimago_Publisher",
        "Publisher_SJR_Coverage",
        "Scimago_URL",
        "Visuals_Extracted",
        "Figures_Folder",
        "Source_SHA256",
        "Scopus_API_Status",
        "Scopus_API_HTTP_Status",
        "Scopus_API_Diagnostic",
        "Scopus_Source_ID",
        "Scopus_Journal",
        "Scopus_Publisher",
        "Scopus_SJR_Score",
        "Scopus_SJR_Year",
        "Scopus_CiteScore",
        "Scopus_CiteScore_Year",
        "Scopus_CiteScore_Percentile",
        "Scopus_CiteScore_Quartile",
        "Scopus_Subject_Ranks_JSON",
    ]
    ws_res.append(headers)
    for col_idx in range(1, len(headers) + 1):
        cell = ws_res.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    for r_idx, rec in enumerate(records, start=2):
        row_values = [
            rec.filename,
            "PASS" if rec.curated_pass else "FAIL",
            rec.venue_category,
            "; ".join(rec.fail_reasons),
            rec.title,
            rec.authors,
            rec.year if rec.year is not None else "",
            "YES" if rec.year_pass else "NO",
            rec.journal_title,
            rec.publisher,
            ", ".join(rec.issns),
            rec.doi,
            rec.scimago_quartile,
            "YES" if rec.quartile_pass else "NO",
            rec.scimago_sjr_score,
            rec.scimago_h_index,
            rec.scimago_match_method,
            rec.scimago_journal,
            rec.scimago_publisher,
            rec.publisher_quartile_summary,
            rec.scimago_url,
            rec.visuals_count,
            rec.figures_folder,
            rec.source_sha256,
            rec.scopus_api_status,
            rec.scopus_api_http_status,
            rec.scopus_api_diagnostic,
            rec.scopus_source_id,
            rec.scopus_journal,
            rec.scopus_publisher,
            rec.scopus_sjr_score,
            rec.scopus_sjr_year,
            rec.scopus_citescore,
            rec.scopus_citescore_year,
            rec.scopus_citescore_percentile,
            rec.scopus_citescore_quartile,
            rec.scopus_subject_ranks_json,
        ]
        ws_res.append(row_values)

        for c_idx in range(1, len(headers) + 1):
            cell = ws_res.cell(row=r_idx, column=c_idx)
            cell.font = body_font
            cell.border = thin_border
            cell.alignment = Alignment(vertical="top", wrap_text=True)

        status_cell = ws_res.cell(row=r_idx, column=2)
        status_cell.alignment = Alignment(horizontal="center", vertical="top")
        if rec.curated_pass:
            status_cell.fill = pass_fill
            status_cell.font = pass_font
        else:
            status_cell.fill = fail_fill
            status_cell.font = fail_font

        url_cell = ws_res.cell(row=r_idx, column=21)
        if rec.scimago_url:
            url_cell.hyperlink = rec.scimago_url
            url_cell.font = link_font

    ws_res.freeze_panes = "C2"
    ws_res.auto_filter.ref = f"A1:{get_column_letter(len(headers))}{max(len(records) + 1, 2)}"

    col_widths = [32, 10, 22, 32, 42, 26, 8, 11, 28, 22, 18, 24, 15, 13, 11, 10, 18, 28, 22, 26, 32, 16, 36, 64, 18, 18, 44, 18, 18, 14, 28, 22, 14, 14, 18, 20, 44]
    for idx, width in enumerate(col_widths, start=1):
        ws_res.column_dimensions[get_column_letter(idx)].width = width

    ws_vis = wb.create_sheet("Extracted_Visuals")
    vis_headers = [
        "Source_PDF",
        "Page",
        "Extraction_Type",
        "Image_Filename",
        "Width_px",
        "Height_px",
        "Detected_Caption",
        "Saved_Path",
    ]
    ws_vis.append(vis_headers)
    for col_idx in range(1, len(vis_headers) + 1):
        cell = ws_vis.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")

    v_row = 2
    for rec in records:
        for vis in rec.visuals:
            ws_vis.append(
                [
                    vis.source_pdf,
                    vis.page_number,
                    vis.extraction_type,
                    vis.filename,
                    vis.width_px,
                    vis.height_px,
                    vis.caption,
                    vis.saved_path,
                ]
            )
            for c_idx in range(1, len(vis_headers) + 1):
                cell = ws_vis.cell(row=v_row, column=c_idx)
                cell.font = body_font
                cell.border = thin_border
                cell.alignment = Alignment(vertical="top", wrap_text=True)
            v_row += 1

    ws_vis.freeze_panes = "A2"
    ws_vis.auto_filter.ref = f"A1:H{max(v_row - 1, 2)}"
    for idx, width in enumerate([32, 8, 16, 38, 11, 11, 48, 48], start=1):
        ws_vis.column_dimensions[get_column_letter(idx)].width = width

    output_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(str(output_path))
    return output_path


def export_xml_report(
    records: Sequence[PaperRecord],
    output_path: Path,
    min_year: int,
    max_year: int,
    min_quartile: str,
    run_mode: str = "FULL_SCREENING",
) -> Path:
    root = ET.Element("JournalCurationReport")

    meta_el = ET.SubElement(root, "Metadata")
    ET.SubElement(meta_el, "RunMode").text = run_mode
    ET.SubElement(meta_el, "GeneratedAt").text = dt.datetime.now().isoformat(timespec="seconds")
    ET.SubElement(meta_el, "YearRange").text = f"{min_year}-{max_year}"
    ET.SubElement(meta_el, "MinQuartile").text = min_quartile

    summary_el = ET.SubElement(root, "Summary")
    ET.SubElement(summary_el, "TotalProcessed").text = str(len(records))
    ET.SubElement(summary_el, "TotalPassed").text = str(sum(1 for r in records if r.curated_pass))
    ET.SubElement(summary_el, "TotalFailed").text = str(sum(1 for r in records if not r.curated_pass))
    ET.SubElement(summary_el, "TotalVisualsExtracted").text = str(sum(r.visuals_count for r in records))

    papers_el = ET.SubElement(root, "Papers")
    for rec in records:
        paper_el = ET.SubElement(
            papers_el,
            "Paper",
            status="PASS" if rec.curated_pass else "FAIL",
        )
        scalar_fields = {
            "Filename": rec.filename,
            "FilePath": rec.file_path,
            "SourceSHA256": rec.source_sha256,
            "VenueCategory": rec.venue_category,
            "Title": rec.title,
            "Authors": rec.authors,
            "Year": str(rec.year) if rec.year is not None else "",
            "YearSource": rec.year_source,
            "YearPass": str(rec.year_pass).lower(),
            "DOI": rec.doi,
            "JournalTitle": rec.journal_title,
            "Publisher": rec.publisher,
            "ISSNs": ", ".join(rec.issns),
            "MetadataSource": rec.metadata_source,
            "ScimagoMatched": str(rec.scimago_matched).lower(),
            "ScimagoMatchMethod": rec.scimago_match_method,
            "ScimagoJournal": rec.scimago_journal,
            "ScimagoPublisher": rec.scimago_publisher,
            "ScimagoQuartile": rec.scimago_quartile,
            "QuartilePass": str(rec.quartile_pass).lower(),
            "ScimagoSJR": rec.scimago_sjr_score,
            "ScimagoHIndex": rec.scimago_h_index,
            "ScimagoURL": rec.scimago_url,
            "PublisherInScimago": str(rec.publisher_in_scimago).lower(),
            "PublisherQuartileSummary": rec.publisher_quartile_summary,
            "ScopusAPIStatus": rec.scopus_api_status,
            "ScopusAPIHTTPStatus": rec.scopus_api_http_status,
            "ScopusAPIDiagnostic": rec.scopus_api_diagnostic,
            "ScopusSourceID": rec.scopus_source_id,
            "ScopusJournal": rec.scopus_journal,
            "ScopusPublisher": rec.scopus_publisher,
            "ScopusISSNs": ", ".join(rec.scopus_issns),
            "ScopusSJRScore": rec.scopus_sjr_score,
            "ScopusSJRYear": rec.scopus_sjr_year,
            "ScopusCiteScore": rec.scopus_citescore,
            "ScopusCiteScoreYear": rec.scopus_citescore_year,
            "ScopusCiteScorePercentile": rec.scopus_citescore_percentile,
            "ScopusCiteScoreQuartile": rec.scopus_citescore_quartile,
            "ScopusSubjectRanksJSON": rec.scopus_subject_ranks_json,
            "FailReasons": "; ".join(rec.fail_reasons),
            "VisualsCount": str(rec.visuals_count),
            "FiguresFolder": rec.figures_folder,
        }
        for tag, val in scalar_fields.items():
            ET.SubElement(paper_el, tag).text = val

        vis_list_el = ET.SubElement(paper_el, "ExtractedVisuals")
        for vis in rec.visuals:
            vis_el = ET.SubElement(vis_list_el, "Visual", type=vis.extraction_type)
            ET.SubElement(vis_el, "Page").text = str(vis.page_number)
            ET.SubElement(vis_el, "Filename").text = vis.filename
            ET.SubElement(vis_el, "WidthPx").text = str(vis.width_px)
            ET.SubElement(vis_el, "HeightPx").text = str(vis.height_px)
            ET.SubElement(vis_el, "Caption").text = vis.caption
            ET.SubElement(vis_el, "SavedPath").text = vis.saved_path

    raw_bytes = ET.tostring(root, encoding="utf-8")
    pretty_xml = minidom.parseString(raw_bytes).toprettyxml(indent="  ", encoding="utf-8")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(pretty_xml)
    return output_path


# ---------------------------------------------------------------------------
# CLI & Main Orchestrator
# ---------------------------------------------------------------------------


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Bulk PDF Journal Curation (Crossref/OpenAlex/S2/Scopus -> ScimagoJR Q1-Q4) & Visual Extractor"
    )
    parser.add_argument(
        "--input-dir",
        type=Path,
        default=Path(DEFAULT_INPUT_DIR),
        help=f"Local directory containing journal PDFs (default: {DEFAULT_INPUT_DIR})",
    )
    parser.add_argument(
        "--report-dir",
        type=Path,
        default=Path(DEFAULT_REPORT_DIR),
        help=f"Directory to save Excel/XML reports and ScimagoJR cache (default: {DEFAULT_REPORT_DIR})",
    )
    parser.add_argument(
        "--figures-dir",
        type=Path,
        default=Path(DEFAULT_FIGURES_DIR),
        help=f"Directory to save extracted visuals/figures/graphs (default: {DEFAULT_FIGURES_DIR})",
    )
    parser.add_argument(
        "--max-age",
        type=int,
        default=5,
        help="Maximum publication age in years, year-only (default: 5 -> current_year - 5).",
    )
    parser.add_argument(
        "--min-year",
        type=int,
        default=None,
        help="Explicit minimum publication year override (e.g. 2022). Overrides --max-age.",
    )
    parser.add_argument(
        "--min-quartile",
        choices=["Q1", "Q2", "Q3", "Q4"],
        default="Q4",
        help="Minimum ScimagoJR quartile required to pass (default: Q4).",
    )
    parser.add_argument(
        "--scimago-csv",
        type=Path,
        default=None,
        help="Optional path to a manually downloaded ScimagoJR CSV file.",
    )
    parser.add_argument(
        "--scopus-api-key",
        type=str,
        default=os.environ.get("SCOPUS_API_KEY", ""),
        help="Optional Elsevier API Key (prefer SCOPUS_API_KEY env var); SCOPUS_INST_TOKEN is read from the environment when available.",
    )
    parser.add_argument(
        "--retry-unranked",
        action="store_true",
        help=(
            "Legacy full re-screen mode: reads the previous report and reprocesses every non-PASS YearPass record. "
            "This reopens PDFs and may repeat metadata/visual work; use resolve_unranked.py for report-only Scimago resolution."
        ),
    )
    parser.add_argument(
        "--interactive-review",
        action="store_true",
        help=(
            "Prompt interactively in terminal for any Year=PASS paper still UNRANKED after "
            "all automated lookups. Auto-saves decisions to manual_overrides.csv."
        ),
    )
    parser.add_argument(
        "--from-report",
        type=Path,
        default=None,
        help="Specific previous .xml or .xlsx report to read in --retry-unranked mode.",
    )
    parser.add_argument(
        "--manual-overrides",
        type=Path,
        default=None,
        help="Path to manual overrides CSV (default: <report-dir>/manual_overrides.csv).",
    )
    parser.add_argument(
        "--allow-publisher-fallback",
        action="store_true",
        help="If journal ISSN/title is not found, allow fallback to Publisher's best quartile.",
    )
    parser.add_argument(
        "--export-format",
        choices=["both", "excel", "xml"],
        default="both",
        help="Report output format: excel, xml, or both (default: both).",
    )
    parser.add_argument(
        "--visual-mode",
        choices=["both", "native", "capture"],
        default="both",
        help="Visual extraction mode for curated PDFs: native, capture, or both (default: both).",
    )
    parser.add_argument(
        "--dpi",
        type=int,
        default=250,
        help="Resolution (DPI) for figure/chart screen captures (default: 250).",
    )
    parser.add_argument(
        "--min-img-width",
        type=int,
        default=150,
        help="Minimum visual width in pixels to keep (default: 150).",
    )
    parser.add_argument(
        "--min-img-height",
        type=int,
        default=120,
        help="Minimum visual height in pixels to keep (default: 120).",
    )
    parser.add_argument(
        "--save-figure-pages",
        action="store_true",
        help="Also save full-page PNG screenshots of pages containing figures.",
    )
    parser.add_argument(
        "--extract-all",
        action="store_true",
        help="Extract visuals from ALL processed PDFs in this run.",
    )
    parser.add_argument(
        "--email",
        type=str,
        default="",
        help="Optional email address for Crossref/OpenAlex polite pool.",
    )
    parser.add_argument(
        "--offline",
        action="store_true",
        help="Disable internet calls (uses local PDF hints + local/cached ScimagoJR CSV only).",
    )
    parser.add_argument(
        "--recursive",
        action="store_true",
        help="Also scan subdirectories inside --input-dir for PDFs.",
    )
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_arg_parser().parse_args(argv)

    if not args.input_dir.exists():
        logger.error("Input directory not found: %s", args.input_dir)
        return 1

    current_year = dt.datetime.now().year
    min_year = args.min_year if args.min_year is not None else (current_year - args.max_age)
    max_year = current_year

    all_pdfs = sorted(
        args.input_dir.rglob("*.pdf") if args.recursive else args.input_dir.glob("*.pdf")
    )
    if not all_pdfs:
        logger.warning("No PDF files found in %s", args.input_dir)
        return 0

    run_mode = "FULL_SCREENING"
    pdf_files = all_pdfs

    if args.retry_unranked:
        run_mode = "RETRY_UNRANKED_ONLY"
        prev_report = args.from_report or find_latest_report(args.report_dir)
        if not prev_report or not prev_report.exists():
            logger.error(
                "No previous report found in %s. Run full screening first or pass --from-report <file>.",
                args.report_dir,
            )
            return 1
        logger.info("Incremental Retry Mode | Reading previous report: %s", prev_report)
        retry_names, already_passed = load_retry_targets_from_report(prev_report)
        pdf_files = [p for p in all_pdfs if p.name in retry_names]
        logger.info(
            "Skipping %d already-PASS paper(s) & old-year papers. Re-screening %d unranked candidate(s) only.",
            len(already_passed),
            len(pdf_files),
        )
        if not pdf_files:
            logger.info("No Year=PASS & Q=UNRANKED papers left to retry. Nothing to do!")
            return 0
    else:
        logger.info(
            "Found %d PDF(s) | Year filter: %d-%d | Min Quartile: %s | Visual mode: %s",
            len(pdf_files),
            min_year,
            max_year,
            args.min_quartile,
            args.visual_mode,
        )

    scimago_cache = args.report_dir / "scimagojr_cache.csv"
    scimago_db = ScimagoDatabase.load_or_download(
        cache_path=scimago_cache,
        custom_csv_path=args.scimago_csv,
        offline=args.offline,
    )
    if not scimago_db.rows:
        logger.warning("Aborting because ScimagoJR database is empty.")
        return 2

    overrides_path = args.manual_overrides or (args.report_dir / "manual_overrides.csv")
    manual_overrides = load_manual_overrides(overrides_path)

    http_session = requests.Session() if requests is not None else None
    records: List[PaperRecord] = []

    for idx, pdf_path in enumerate(pdf_files, start=1):
        logger.info("[%d/%d] Screening: %s", idx, len(pdf_files), pdf_path.name)
        try:
            rec = screen_single_pdf(
                pdf_path=pdf_path,
                scimago_db=scimago_db,
                min_year=min_year,
                max_year=max_year,
                min_quartile=args.min_quartile,
                offline=args.offline,
                email=args.email,
                scopus_api_key=args.scopus_api_key,
                allow_publisher_fallback=args.allow_publisher_fallback,
                deep_mode=args.retry_unranked,
                manual_overrides=manual_overrides,
                http_session=http_session,
            )
        except Exception as exc:
            logger.error("Error screening %s: %s", pdf_path.name, exc)
            rec = PaperRecord(
                filename=pdf_path.name,
                file_path=pdf_path.name,
                fail_reasons=[f"Processing error: {exc}"],
            )

        rec.file_path = Path(os.path.relpath(pdf_path.resolve(), args.input_dir.resolve())).as_posix()
        status_label = "PASS" if rec.curated_pass else "FAIL"
        logger.info(
            "   -> %s | Year=%s (%s) | Q=%s (%s) | Venue=%s | Journal='%s'",
            status_label,
            rec.year,
            rec.year_source or "-",
            rec.scimago_quartile,
            rec.scimago_match_method,
            rec.venue_category,
            rec.journal_title or rec.scimago_journal or "-",
        )

        if args.interactive_review and rec.year_pass and not rec.curated_pass:
            prompt_interactive_review(
                record=rec,
                min_quartile=args.min_quartile,
                overrides=manual_overrides,
                overrides_path=overrides_path,
            )

        if rec.curated_pass or args.extract_all:
            try:
                out_folder, visuals = extract_visuals_from_pdf(
                    pdf_path=pdf_path,
                    figures_root=args.figures_dir,
                    visual_mode=args.visual_mode,
                    dpi=args.dpi,
                    min_width=args.min_img_width,
                    min_height=args.min_img_height,
                    save_figure_pages=args.save_figure_pages,
                )
                rec.visuals = visuals
                rec.visuals_count = len(visuals)
                rec.figures_folder = Path(os.path.relpath(out_folder.resolve(), args.figures_dir.resolve())).as_posix() if visuals else ""
                logger.info("   -> Extracted %d visual(s) -> %s", rec.visuals_count, rec.figures_folder or "none")
            except Exception as exc:
                logger.error("   -> Visual extraction failed for %s: %s", pdf_path.name, exc)

        records.append(rec)

        if not args.offline:
            time.sleep(0.15)

    timestamp = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    prefix = "journal_retry_report" if args.retry_unranked else "journal_curation_report"

    if args.export_format in ("excel", "both"):
        xlsx_path = args.report_dir / f"{prefix}_{timestamp}.xlsx"
        export_excel_report(records, xlsx_path, min_year, max_year, args.min_quartile, run_mode=run_mode)
        logger.info("Excel report saved: %s", xlsx_path)

    if args.export_format in ("xml", "both"):
        xml_path = args.report_dir / f"{prefix}_{timestamp}.xml"
        export_xml_report(records, xml_path, min_year, max_year, args.min_quartile, run_mode=run_mode)
        logger.info("XML report saved: %s", xml_path)

    passed_count = sum(1 for r in records if r.curated_pass)
    total_vis = sum(r.visuals_count for r in records)
    logger.info(
        "Done (%s)! PASS: %d/%d | Visuals extracted: %d",
        run_mode,
        passed_count,
        len(records),
        total_vis,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())