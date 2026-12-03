# Journal Curator v1.3 — Scopus diagnostics and unranked resolution

## 1. What changed

The Scopus Serial Title API is now treated as a **supplemental Scopus/CiteScore metadata source**. CiteScore percentile quartiles and ScimagoJR/SJR quartiles are different metrics. A CiteScore-derived Q1/Q2/Q3/Q4 is retained in separate `ScopusCiteScoreQuartile` fields and never copied into `ScimagoQuartile`.

The Curator XML and Excel reports now include:

- full source PDF SHA-256;
- Scopus API status and HTTP status;
- concise diagnostic message;
- Scopus source ID, journal, publisher and ISSNs;
- CiteScore value, year, best subject percentile and derived CiteScore quartile;
- all parsed CiteScore subject-rank records as JSON.

The parser handles the nested `citeScoreYearInfoList -> citeScoreYearInfo -> citeScoreInformationList -> citeScoreInfo -> citeScoreSubjectRank` shape and normalizes either singleton objects or arrays. It preserves subject categories rather than discarding them after selecting the best percentile.

Scopus title search does not accept the first returned result. Candidate selection uses exact ISSN first, then exact title with publisher agreement, and only then a high-confidence fuzzy-title/publisher match. Close candidate ties remain unresolved.

## 2. Runtime dependencies

Install the Curator-specific dependencies in the Python environment that will execute the Curator and resolver scripts:

```powershell
python -m pip install -r "02_Code/Journal Curator/requirements.txt"
```

The requirements include PyMuPDF, openpyxl and requests. The Scopus API client and live Scimago lookup require `requests`; if it is absent, the client reports `requests_unavailable` rather than silently pretending the API was queried.

## 3. Credentials

Use environment variables. Do not hard-code keys or institution tokens in the script.

```powershell
$env:SCOPUS_API_KEY = "YOUR_API_KEY"
# Only set this when Elsevier/institution has issued a token for this API key:
$env:SCOPUS_INST_TOKEN = "YOUR_INSTITUTION_TOKEN"

# Check presence without displaying either secret:
[PSCustomObject]@{
    ScopusAPIKeySet = -not [string]::IsNullOrWhiteSpace($env:SCOPUS_API_KEY)
    ScopusInstTokenSet = -not [string]::IsNullOrWhiteSpace($env:SCOPUS_INST_TOKEN)
}
```

An API key by itself does not prove that the associated application has the required Scopus Serial Title entitlement. The API client distinguishes missing credentials, HTTP 401, HTTP 403 entitlement failures, HTTP 429 throttling/quota errors, other HTTP errors, malformed JSON, network errors and no-match responses. It records Elsevier's rate-limit headers when present.

Elsevier currently documents the Serial Title API default as 20,000 requests per week and 6 requests per second. Treat the actual limit and entitlement returned for the API key as authoritative. The client paces requests below the published default throttle and retries transient throttling/server errors with bounded backoff. It does not retry quota exhaustion.

Official references:
- [Serial Title API](https://dev.elsevier.com/documentation/SerialTitleAPI.wadl)
- [API key entitlement, quota and throttle guidance](https://dev.elsevier.com/api_key_settings.html)

## 4. Normal full Curator run

Run the intended v1.3 script after reviewing the configuration and ensuring the Scimago CSV/cache is appropriate:

```powershell
python "02_Code/Journal Curator/journal_curator_V-1-3.py" --input-dir "01_Literature/source_PDFs" --report-dir "01_Literature/index" --export-format both
```

The existing cascade remains conservative:
1. manual override, when present;
2. local Scimago CSV by ISSN, exact title and fuzzy title;
3. Scopus Serial Title API for separate Scopus/CiteScore metadata;
4. live Scimago profile lookup for unresolved eligible journals;
5. the existing optional publisher fallback.

The local Scimago CSV is still the first Scimago source. Scopus metadata can help identify the serial but its CiteScore quartile does not satisfy the Scimago quartile requirement.

## 5. Resolve existing YearPass + UNRANKED report rows only

Use the report-only resolver when a Curator report already exists and you want to investigate journals without running the full PDF screening pipeline again.

```powershell
python "02_Code/Journal Curator/resolve_unranked.py" --report "01_Literature/index/journal_curation_report_YYYYMMDD_HHMMSS.xml" --max-items 2
```

Remove `--max-items 2` after the small-batch smoke test.

The resolver selects only records with:

- `YearPass=true`;
- `ScimagoQuartile=UNRANKED`;
- a journal venue (theses, proceedings and repository/preprint records are excluded);
- at least one ISSN or a journal title.

It reads metadata from the XML report and makes Scopus and Scimago web lookups. It does **not** open the PDFs, rerun Crossref/OpenAlex/Semantic Scholar, re-extract figures, change the original report, or update `manual_overrides.csv`.

Output is written under `01_Literature/index/scimago_resolution/`:
- JSON with source metadata, API diagnostics and proposed resolution;
- CSV for review in Excel;
- a separate `*_manual_review_suggestions.csv` containing proposed Scimago quartiles and URLs, each marked `HUMAN_REVIEW_REQUIRED`;
- JSONL checkpoint containing one completed record per candidate.

A `candidate_found_review_required` result is not an automatic approval. Open the supplied Scimago profile, verify that it is the correct journal and inspect the year/category context before entering a human-confirmed manual override. An unresolved result remains UNRANKED.

## 6. Legacy retry warning

The old `--retry-unranked` option remains for compatibility, but it is not a report-only Scimago resolver. It calls `screen_single_pdf()` again for every eligible non-PASS record, which can reopen PDFs, rerun metadata calls and repeat visual extraction when a record becomes PASS. Use `resolve_unranked.py` when the task is only to resolve the existing report's YearPass + UNRANKED journal records.
