from __future__ import annotations

import csv
import json
import tempfile
import unittest
from pathlib import Path
import importlib.util

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "evidence_candidate_review_sample.py"
SPEC = importlib.util.spec_from_file_location("evidence_candidate_review_sample", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
review = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(review)


def make_row(category: str, source: str, candidate: str, score: float) -> dict:
    return {
        "candidate_id": candidate,
        "source_id": source,
        "evidence_profile_category": category,
        "category_label": category.replace("_", " ").title(),
        "page_number": 2,
        "match_score": score,
        "matched_terms": ["soft sensor", "temperature"],
        "source_excerpt": f"Literal excerpt for {candidate}.",
        "title": f"Paper {source}",
        "filename": f"{source}.pdf",
        "evidence_type": "supporting_statement",
        "verification_status": "unverified",
    }


class CandidateReviewSampleTests(unittest.TestCase):
    def test_sample_is_reproducible_and_source_diverse(self):
        rows = [
            make_row("alpha", "s1", "a1", 1.0),
            make_row("alpha", "s1", "a2", 2.0),
            make_row("alpha", "s2", "a3", 1.5),
            make_row("alpha", "s3", "a4", 1.2),
            make_row("alpha", "s4", "a5", 1.1),
            make_row("alpha", "s5", "a6", 0.8),
            make_row("alpha", "s6", "a7", 0.7),
        ]

        first = review.select_review_sample(rows, per_category=4, seed=17)
        second = review.select_review_sample(list(reversed(rows)), per_category=4, seed=17)

        self.assertEqual(
            [row["candidate_id"] for row in first],
            [row["candidate_id"] for row in second],
        )
        self.assertEqual("a2", first[0]["candidate_id"])
        self.assertEqual(4, len(first))
        self.assertEqual(4, len({row["source_id"] for row in first}))
        self.assertEqual("top_match_score", first[0]["sample_reason"])
        self.assertTrue(all(row["sample_reason"] == "random_source_diverse" for row in first[1:]))

    def test_category_limit_is_applied_independently(self):
        rows = [
            make_row("alpha", "s1", "a1", 1),
            make_row("alpha", "s2", "a2", 1),
            make_row("beta", "s3", "b1", 1),
            make_row("beta", "s4", "b2", 1),
        ]
        selected = review.select_review_sample(rows, per_category=1, seed=1)
        self.assertEqual({"alpha": 1, "beta": 1}, {
            category: sum(row["evidence_profile_category"] == category for row in selected)
            for category in ("alpha", "beta")
        })

    def test_jsonl_deduplicates_identical_ids_and_rejects_conflicts(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "candidates.jsonl"
            row = make_row("alpha", "s1", "a1", 1)
            path.write_text(
                json.dumps(row) + "\n" + json.dumps(row) + "\n",
                encoding="utf-8",
            )
            loaded, duplicate_count = review.load_candidates(path)
            self.assertEqual(1, len(loaded))
            self.assertEqual(1, duplicate_count)

            changed = dict(row, source_excerpt="different excerpt")
            path.write_text(
                json.dumps(row) + "\n" + json.dumps(changed) + "\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "Conflicting duplicate"):
                review.load_candidates(path)

    def test_invalid_json_and_missing_fields_are_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.jsonl"
            path.write_text("{bad json}\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Invalid JSON on line 1"):
                review.load_candidates(path)

            path.write_text(json.dumps({"candidate_id": "x"}) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "missing required fields"):
                review.load_candidates(path)

    def test_review_csv_has_blank_human_labels_and_safe_text(self):
        with tempfile.TemporaryDirectory() as tmp:
            row = make_row("alpha", "s1", "a1", 1)
            row["source_excerpt"] = "=1+1"
            sample = review.select_review_sample([row])
            output = review.write_review_csv(sample, Path(tmp) / "sample.csv")

            with output.open("r", encoding="utf-8-sig", newline="") as handle:
                saved = next(csv.DictReader(handle))

            self.assertEqual("", saved["relevance_label"])
            self.assertEqual("", saved["issue_type"])
            self.assertEqual("", saved["reviewer_note"])
            self.assertEqual("'=1+1", saved["source_excerpt"])
            self.assertEqual("unverified", saved["verification_status"])


if __name__ == "__main__":
    unittest.main()
