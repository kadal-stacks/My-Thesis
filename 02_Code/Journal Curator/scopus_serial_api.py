from __future__ import annotations

"""Conservative client/parser for Elsevier Scopus Serial Title API.

CiteScore metrics are kept separate from Scimago/SJR quartiles. This module
never promotes a CiteScore quartile into an SJR quartile.
"""

import difflib
import re
import time
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

try:
    import requests
except ImportError:  # pragma: no cover - exercised only without requests installed
    requests = None  # type: ignore

SERIAL_TITLE_URL = "https://api.elsevier.com/content/serial/title"
QUARTILES = ("Q1", "Q2", "Q3", "Q4")


def _as_list(value: Any) -> List[Dict[str, Any]]:
    if value is None:
        return []
    if isinstance(value, list):
        return [item for item in value if isinstance(item, dict)]
    if isinstance(value, dict):
        return [value]
    return []


def _text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, dict):
        value = value.get("$", value.get("value", ""))
    return re.sub(r"\s+", " ", str(value)).strip()


def normalize_issn(value: str) -> str:
    return re.sub(r"[^0-9X]", "", (value or "").upper())


def normalize_title(value: str) -> str:
    value = (value or "").lower().replace("&", " and ")
    return re.sub(r"[^a-z0-9]+", " ", value).strip()


def percentile_to_quartile(percentile: Optional[float]) -> str:
    if percentile is None:
        return "UNRANKED"
    if percentile >= 75:
        return "Q1"
    if percentile >= 50:
        return "Q2"
    if percentile >= 25:
        return "Q3"
    return "Q4"


def _year(value: Any) -> Optional[int]:
    raw = _text(value)
    try:
        return int(raw)
    except (TypeError, ValueError):
        return None


def _parse_sjr(entry: Dict[str, Any]) -> Tuple[str, Optional[int]]:
    values = _as_list((entry.get("SJRList") or {}).get("SJR"))
    rows = []
    for item in values:
        year = _year(item.get("@year") or item.get("year"))
        score = _text(item.get("$") or item.get("sjr"))
        if score:
            rows.append((year or -1, score))
    if not rows:
        return "", None
    latest = max(rows, key=lambda item: item[0])
    return latest[1], (latest[0] if latest[0] > 0 else None)


def _parse_citescore(entry: Dict[str, Any]) -> Dict[str, Any]:
    container = entry.get("citeScoreYearInfoList") or {}
    year_rows = _as_list(container.get("citeScoreYearInfo")) if isinstance(container, dict) else []
    parsed_years: List[Dict[str, Any]] = []

    for year_row in year_rows:
        year = _year(year_row.get("@year") or year_row.get("year"))
        info_container = year_row.get("citeScoreInformationList") or {}
        info_rows = _as_list(info_container.get("citeScoreInfo")) if isinstance(info_container, dict) else []
        if not info_rows:
            # Some API payload versions expose the information record directly.
            info_rows = [year_row]

        score_value = ""
        subject_ranks: List[Dict[str, Any]] = []
        for info in info_rows:
            doc_type = _text(info.get("docType") or info.get("@docType")).lower()
            score = _text(info.get("citeScore") or info.get("$"))
            if score and (not doc_type or doc_type == "all" or not score_value):
                score_value = score

            rank_container = info.get("citeScoreSubjectRank")
            for subject in _as_list(rank_container):
                raw_percentile = subject.get("percentile")
                if raw_percentile is None:
                    raw_percentile = subject.get("@percentile")
                try:
                    percentile = float(raw_percentile) if raw_percentile not in (None, "") else None
                except (TypeError, ValueError):
                    percentile = None
                rank = _text(subject.get("rank") or subject.get("@rank"))
                category = _text(
                    subject.get("subjectName")
                    or subject.get("subject")
                    or subject.get("subjectCode")
                    or subject.get("@subjectCode")
                )
                subject_ranks.append({
                    "category": category,
                    "rank": rank,
                    "percentile": percentile,
                    "quartile": percentile_to_quartile(percentile),
                })

        if year is not None or score_value or subject_ranks:
            parsed_years.append({
                "year": year,
                "citescore": score_value,
                "subject_ranks": subject_ranks,
            })

    parsed_years.sort(key=lambda item: item["year"] or -1, reverse=True)
    selected = next((item for item in parsed_years if item["subject_ranks"]), None)
    if selected is None:
        selected = parsed_years[0] if parsed_years else None

    if selected:
        percentiles = [
            row["percentile"] for row in selected["subject_ranks"]
            if row["percentile"] is not None
        ]
        best_percentile = max(percentiles) if percentiles else None
        return {
            "citescore": selected["citescore"],
            "citescore_year": selected["year"],
            "citescore_percentile": best_percentile,
            "citescore_quartile": percentile_to_quartile(best_percentile),
            "citescore_subject_ranks": selected["subject_ranks"],
            "citescore_history": parsed_years,
        }

    # The CITESCORE view can expose only a current metric in search responses.
    current_metric = _text(container.get("citeScoreCurrentMetric")) if isinstance(container, dict) else ""
    current_year = _year(container.get("citeScoreCurrentMetricYear")) if isinstance(container, dict) else None
    return {
        "citescore": current_metric,
        "citescore_year": current_year,
        "citescore_percentile": None,
        "citescore_quartile": "UNRANKED",
        "citescore_subject_ranks": [],
        "citescore_history": [],
    }


def parse_serial_title_entry(entry: Dict[str, Any]) -> Dict[str, Any]:
    """Parse one Serial Title API entry, preserving all subject ranks."""
    issns = []
    for key in ("prism:issn", "prism:eIssn"):
        raw = entry.get(key)
        if isinstance(raw, list):
            issns.extend(_text(value) for value in raw if _text(value))
        elif _text(raw):
            issns.append(_text(raw))

    subjects = []
    for item in _as_list(entry.get("subject-area")):
        subjects.append({
            "code": _text(item.get("@code") or item.get("code")),
            "abbreviation": _text(item.get("@abbrev") or item.get("abbrev")),
            "name": _text(item.get("$") or item.get("name")),
        })

    sjr_score, sjr_year = _parse_sjr(entry)
    citescore = _parse_citescore(entry)
    source_id = _text(entry.get("source-id") or entry.get("sourceid"))
    return {
        "source_id": source_id,
        "title": _text(entry.get("dc:title") or entry.get("title")),
        "publisher": _text(entry.get("dc:publisher") or entry.get("publisher")),
        "aggregation_type": _text(entry.get("prism:aggregationType") or entry.get("aggregationType")),
        "issns": sorted(set(issns)),
        "subjects": subjects,
        "sjr_score": sjr_score,
        "sjr_year": sjr_year,
        **citescore,
        "scopus_url": f"https://www.scopus.com/sourceid/{source_id}" if source_id else "",
    }


def parse_serial_title_response(payload: Dict[str, Any]) -> List[Dict[str, Any]]:
    root = payload.get("serial-metadata-response") or {}
    if not isinstance(root, dict):
        return []
    return [parse_serial_title_entry(entry) for entry in _as_list(root.get("entry"))]


def _publisher_matches(expected: str, actual: str) -> bool:
    left, right = normalize_title(expected), normalize_title(actual)
    return bool(left and right and (left == right or left in right or right in left))


def choose_serial_candidate(
    entries: Sequence[Dict[str, Any]],
    issns: Sequence[str],
    journal_title: str,
    publisher: str = "",
    fuzzy_threshold: float = 0.94,
) -> Optional[Dict[str, Any]]:
    """Choose a plausible serial; never accept the first title-search result."""
    requested_issns = {normalize_issn(item) for item in issns if normalize_issn(item)}
    requested_title = normalize_title(journal_title)
    scored: List[Tuple[float, str, Dict[str, Any]]] = []

    for entry in entries:
        entry_issns = {normalize_issn(item) for item in entry.get("issns", [])}
        entry_title = normalize_title(entry.get("title", ""))
        pub_match = _publisher_matches(publisher, entry.get("publisher", ""))
        if requested_issns and requested_issns.intersection(entry_issns):
            scored.append((1.0, "ISSN_EXACT", entry))
            continue
        if not requested_title or not entry_title:
            continue
        title_score = difflib.SequenceMatcher(None, requested_title, entry_title).ratio()
        if title_score == 1.0 and (not publisher or pub_match):
            scored.append((0.98 if pub_match else 0.96, "TITLE_EXACT", entry))
        elif title_score >= fuzzy_threshold and pub_match:
            scored.append((min(0.95, title_score + 0.01), "TITLE_FUZZY_PUBLISHER_CONFIRMED", entry))

    if not scored:
        return None
    scored.sort(key=lambda item: item[0], reverse=True)
    if len(scored) > 1 and scored[0][0] - scored[1][0] < 0.015:
        # Do not silently choose between near-tied candidates.
        return None
    score, method, entry = scored[0]
    result = dict(entry)
    result["match_score"] = round(score, 3)
    result["match_method"] = method
    return result


def _header(headers: Any, name: str) -> str:
    try:
        return str(headers.get(name, "") or "")
    except Exception:
        return ""


def _http_status_name(status_code: int, headers: Any) -> str:
    if status_code == 401:
        return "invalid_credentials"
    if status_code == 403:
        return "entitlement_denied"
    if status_code == 404:
        return "not_found"
    if status_code == 429:
        return "quota_exceeded" if _header(headers, "X-ELS-Status").upper() == "QUOTA_EXCEEDED" else "throttled"
    if status_code >= 500:
        return "server_error"
    return "http_error"


def resolve_scopus_serial(
    issns: Sequence[str],
    journal_title: str,
    publisher: str,
    api_key: str,
    inst_token: str = "",
    session: Any = None,
    timeout: int = 15,
    retries: int = 2,
    sleeper=time.sleep,
) -> Dict[str, Any]:
    """Resolve a serial title with explicit API diagnostics and conservative matching."""
    result: Dict[str, Any] = {
        "api_status": "not_attempted",
        "http_status": None,
        "diagnostic": "",
        "request_count": 0,
        "rate_limit_limit": "",
        "rate_limit_remaining": "",
        "rate_limit_reset": "",
        "source": None,
    }
    if not api_key:
        result.update(api_status="credentials_missing", diagnostic="SCOPUS_API_KEY is not set")
        return result
    if requests is None and session is None:
        result.update(api_status="requests_unavailable", diagnostic="Install requests to use the Scopus API")
        return result

    http = session or requests.Session()
    headers = {"X-ELS-APIKey": api_key, "Accept": "application/json"}
    if inst_token:
        headers["X-ELS-Insttoken"] = inst_token

    endpoints: List[Tuple[str, Dict[str, str]]] = []
    for raw_issn in issns:
        normalized = normalize_issn(raw_issn)
        if len(normalized) == 8:
            endpoints.append((f"{SERIAL_TITLE_URL}/issn/{normalized}", {"view": "CITESCORE"}))
    if journal_title:
        endpoints.append((SERIAL_TITLE_URL, {"title": journal_title, "view": "CITESCORE", "count": "25"}))

    if not endpoints:
        result.update(api_status="insufficient_identifiers", diagnostic="No valid ISSN or journal title")
        return result

    last_status = "no_match"
    errors: List[str] = []
    last_request_at: Optional[float] = None
    minimum_request_interval = 1.0 / 6.0  # Published default Serial Title throttle: 6 requests/second.
    for url, params in endpoints:
        response_payload = None
        for attempt in range(max(0, retries) + 1):
            try:
                if last_request_at is not None:
                    elapsed = time.monotonic() - last_request_at
                    if elapsed < minimum_request_interval:
                        sleeper(minimum_request_interval - elapsed)
                last_request_at = time.monotonic()
                response = http.get(url, params=params, headers=headers, timeout=timeout)
                result["request_count"] += 1
                result["http_status"] = response.status_code
                response_headers = getattr(response, "headers", {})
                result["rate_limit_limit"] = _header(response_headers, "X-RateLimit-Limit")
                result["rate_limit_remaining"] = _header(response_headers, "X-RateLimit-Remaining")
                result["rate_limit_reset"] = _header(response_headers, "X-RateLimit-Reset")
                if response.status_code == 200:
                    try:
                        response_payload = response.json()
                    except Exception as exc:
                        last_status = "malformed_response"
                        errors.append(f"HTTP 200 but JSON parsing failed: {exc}")
                    break

                last_status = _http_status_name(response.status_code, response_headers)
                errors.append(f"HTTP {response.status_code}: {last_status}")
                if response.status_code in (401, 403):
                    result.update(api_status=last_status, diagnostic="; ".join(errors))
                    return result
                if response.status_code == 429 and last_status == "quota_exceeded":
                    result.update(api_status=last_status, diagnostic="; ".join(errors))
                    return result
                if response.status_code >= 500 and attempt < retries:
                    sleeper(min(2 ** attempt, 8))
                    continue
                if response.status_code == 429 and attempt < retries:
                    retry_after = _header(response_headers, "Retry-After")
                    try:
                        delay = max(1.0, min(float(retry_after), 15.0)) if retry_after else min(2 ** attempt, 8)
                    except ValueError:
                        delay = min(2 ** attempt, 8)
                    sleeper(delay)
                    continue
                break
            except Exception as exc:
                last_status = "network_error"
                errors.append(f"Request failed: {type(exc).__name__}: {exc}")
                if attempt < retries:
                    sleeper(min(2 ** attempt, 8))
                    continue
                break

        if response_payload is None:
            continue
        try:
            parsed_entries = parse_serial_title_response(response_payload)
        except Exception as exc:
            last_status = "malformed_response"
            errors.append(f"Response schema parse failed: {type(exc).__name__}: {exc}")
            continue
        candidate = choose_serial_candidate(parsed_entries, issns, journal_title, publisher)
        if candidate:
            result.update(
                api_status="matched",
                diagnostic="; ".join(errors),
                source=candidate,
            )
            return result
        last_status = "no_match"
        errors.append(f"HTTP 200 returned {len(parsed_entries)} candidate serial(s), none met identity threshold")

    result.update(api_status=last_status, diagnostic="; ".join(errors))
    return result
