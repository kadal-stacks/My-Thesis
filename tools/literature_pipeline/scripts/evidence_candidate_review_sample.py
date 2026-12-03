from __future__ import annotations

"""Create a deterministic, source-diverse human-review sample from candidate JSONL."""

import argparse
import csv
import json
import math
import random
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Tuple


CSV_FIELDS = [
    "sample_number",
    "evidence_profile_category",
    "category_label",
    "sample_reason",
    "relevance_label",
    "issue_type",
    "reviewer_note",
    "title",
    "filename",
    "page_number",
    "match_score",
    "matched_terms",
    "source_excerpt",
    "candidate_id",
    "source_id",
    "evidence_type",
    "verification_status",
]

REVIEW_LABELS = {"relevant", "partial", "irrelevant"}


def load_candidates(path: Path) -> Tuple[List[Dict[str, Any]], int]:
    """Read candidate JSONL, reject malformed/conflicting rows, and deduplicate IDs."""
    candidates: List[Dict[str, Any]] = []
    seen: Dict[str, Dict[str, Any]] = {}
    duplicates = 0

    with path.open("r", encoding="utf-8-sig") as handle:
        for line_number, raw_line in enumerate(handle, start=1):
            if not raw_line.strip():
                continue
            try:
                row = json.loads(raw_line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON on line {line_number}: {exc.msg}") from exc
            if not isinstance(row, dict):
                raise ValueError(f"Line {line_number} must contain a JSON object")

            required = (
                "candidate_id",
                "source_id",
                "evidence_profile_category",
                "source_excerpt",
                "page_number",
            )
            missing = [
                key for key in required
                if row.get(key) is None or str(row.get(key)).strip() == ""
            ]
            if missing:
                raise ValueError(
                    f"Line {line_number} is missing required fields: {', '.join(missing)}"
                )

            candidate_id = str(row["candidate_id"])
            if candidate_id in seen:
                if seen[candidate_id] != row:
                    raise ValueError(
                        f"Conflicting duplicate candidate_id on line {line_number}: {candidate_id}"
                    )
                duplicates += 1
                continue

            try:
                int(row["page_number"])
            except (TypeError, ValueError) as exc:
                raise ValueError(
                    f"Invalid page_number on line {line_number}: {row['page_number']!r}"
                ) from exc

            seen[candidate_id] = row
            candidates.append(row)

    return candidates, duplicates


def _score(row: Dict[str, Any]) -> float:
    try:
        value = float(row.get("match_score", 0.0))
    except (TypeError, ValueError):
        return 0.0
    return value if math.isfinite(value) else 0.0


def select_review_sample(
    candidates: List[Dict[str, Any]],
    per_category: int = 5,
    seed: int = 20261202,
) -> List[Dict[str, Any]]:
    """Pick one strongest match plus random candidates from distinct sources per category."""
    if per_category < 1:
        raise ValueError("per_category must be at least 1")

    grouped: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for row in candidates:
        grouped[str(row["evidence_profile_category"])].append(row)

    selected: List[Dict[str, Any]] = []
    rng = random.Random(seed)

    for category in sorted(grouped):
        rows = grouped[category]
        ranked = sorted(
            rows,
            key=lambda row: (
                -_score(row),
                int(row["page_number"]),
                str(row["candidate_id"]),
            ),
        )
        top = dict(ranked[0])
        top["sample_reason"] = "top_match_score"
        selected.append(top)
        chosen_ids = {str(top["candidate_id"])}
        chosen_sources = {str(top["source_id"])}

        source_groups: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        for row in rows:
            source_id = str(row["source_id"])
            if source_id not in chosen_sources and str(row["candidate_id"]) not in chosen_ids:
                source_groups[source_id].append(row)

        source_ids = sorted(source_groups)
        rng.shuffle(source_ids)
        remaining = per_category - 1

        for source_id in source_ids[:remaining]:
            options = sorted(
                source_groups[source_id],
                key=lambda row: str(row["candidate_id"]),
            )
            choice = dict(options[rng.randrange(len(options))])
            choice["sample_reason"] = "random_source_diverse"
            selected.append(choice)
            chosen_ids.add(str(choice["candidate_id"]))

    return selected


def _csv_safe(value: Any) -> Any:
    """Prevent formula interpretation by spreadsheet software for untrusted text cells."""
    if not isinstance(value, str):
        return value
    stripped = value.lstrip()
    if stripped.startswith(("=", "+", "-", "@", "\t", "\r")):
        return "'" + value
    return value


def write_review_csv(rows: List[Dict[str, Any]], output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS, extrasaction="ignore")
        writer.writeheader()
        for index, row in enumerate(rows, start=1):
            matched_terms = row.get("matched_terms", [])
            if isinstance(matched_terms, list):
                matched_terms = " | ".join(str(term) for term in matched_terms)
            elif matched_terms is None:
                matched_terms = ""

            record = {
                "sample_number": index,
                "evidence_profile_category": row.get("evidence_profile_category", ""),
                "category_label": row.get("category_label", row.get("evidence_profile_category", "")),
                "sample_reason": row.get("sample_reason", ""),
                "relevance_label": "",
                "issue_type": "",
                "reviewer_note": "",
                "title": row.get("title", ""),
                "filename": row.get("filename", ""),
                "page_number": row.get("page_number", ""),
                "match_score": row.get("match_score", ""),
                "matched_terms": matched_terms,
                "source_excerpt": row.get("source_excerpt", ""),
                "candidate_id": row.get("candidate_id", ""),
                "source_id": row.get("source_id", ""),
                "evidence_type": row.get("evidence_type", ""),
                "verification_status": row.get("verification_status", "unverified"),
            }
            writer.writerow({key: _csv_safe(value) for key, value in record.items()})

    return output_path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Create a deterministic, source-diverse human-review CSV from evidence candidates."
    )
    parser.add_argument("--input", required=True, type=Path, help="Candidate JSONL from evidence_candidate_extractor.py")
    parser.add_argument("--output", type=Path, help="Review CSV path (default: <input-stem>_review_sample.csv)")
    parser.add_argument("--per-category", type=int, default=5, help="Maximum candidates per category (default: 5)")
    parser.add_argument("--seed", type=int, default=20261202, help="Deterministic sample seed")
    return parser


def main(argv: List[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        candidates, duplicate_count = load_candidates(args.input)
        sample = select_review_sample(candidates, args.per_category, args.seed)
        output_path = args.output or args.input.with_name(args.input.stem + "_review_sample.csv")
        write_review_csv(sample, output_path)

        category_counts: Dict[str, int] = defaultdict(int)
        for row in sample:
            category_counts[str(row["evidence_profile_category"])] += 1

        print(json.dumps({
            "input": str(args.input),
            "unique_candidate_count": len(candidates),
            "duplicate_records_ignored": duplicate_count,
            "sample_count": len(sample),
            "per_category_limit": args.per_category,
            "seed": args.seed,
            "sample_counts_by_category": dict(sorted(category_counts.items())),
            "review_csv": str(output_path.resolve()),
            "review_labels": sorted(REVIEW_LABELS),
        }, ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
