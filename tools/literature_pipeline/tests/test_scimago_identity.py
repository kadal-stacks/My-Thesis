from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.parse import parse_qs, urlparse


CURATOR_DIR = Path(__file__).resolve().parents[3] / "02_Code" / "Journal Curator"
SCRIPT = CURATOR_DIR / "journal_curator_V-1-3.py"
spec = importlib.util.spec_from_file_location("journal_curator_identity_tests", SCRIPT)
curator = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = curator
assert spec.loader is not None
spec.loader.exec_module(curator)


TARGET = "Artificial Intelligence for the Earth Systems"
TARGET_ISSN = "2769-7525"
SEARCH_HTML = f"""
<html><body>
  <div class="result">
    <a href="https://www.scimagojr.com/journalsearch.php?q=16590&amp;tip=sid">The Lancet</a>
    <span>Q1 result snippet</span>
  </div>
  <div class="result">
    <a href="https://www.scimagojr.com/journalsearch.php?q=77777&amp;tip=sid">{TARGET}</a>
  </div>
</body></html>
"""
LANCET_PROFILE = """
<html><h1>The Lancet</h1><h2>Publisher</h2><p>Elsevier Limited</p>
<table><tr><th>ISSN</th><td>0140-6736</td></tr><tr><td>2025</td><td>Q1</td></tr></table></html>
"""
TARGET_PROFILE = f"""
<html><h1>{TARGET}</h1><h2>Publisher</h2><p>American Meteorological Society</p>
<table><tr><th>ISSN</th><td>{TARGET_ISSN}</td></tr><tr><td>2025</td><td>Q2</td></tr></table></html>
"""


class FakeResponse:
    def __init__(self, text: str, status_code: int = 200):
        self.text = text
        self.status_code = status_code


class FakeSearchSession:
    def __init__(self, profile_html: str):
        self.profile_html = profile_html
        self.requested_profiles: list[str] = []

    def post(self, url, data=None, headers=None, timeout=None):
        return FakeResponse(SEARCH_HTML)

    def get(self, url, params=None, timeout=None):
        if params is not None:
            return FakeResponse(SEARCH_HTML)
        source_id = parse_qs(urlparse(url).query).get("q", [""])[0]
        self.requested_profiles.append(source_id)
        return FakeResponse(self.profile_html)


class ScimagoIdentityTests(unittest.TestCase):
    def test_result_parser_selects_the_matching_anchor_not_first_scimago_url(self):
        result = curator.parse_scimago_search_html(SEARCH_HTML, TARGET)
        self.assertEqual(("77777", TARGET), result)
        self.assertNotEqual("16590", result[0])

    def test_unrelated_profile_16590_cannot_supply_target_quartile(self):
        session = FakeSearchSession(LANCET_PROFILE)
        database = curator.ScimagoDatabase()
        database._live_session = session
        with patch.object(curator.time, "sleep", return_value=None):
            result = database.lookup_live_web(
                [TARGET_ISSN], TARGET, publisher="American Meteorological Society",
            )

        self.assertFalse(result["found"])
        self.assertEqual("UNRANKED", result["quartile"])
        self.assertNotEqual("16590", result["sourceid"])
        self.assertIn("77777", session.requested_profiles)
        self.assertTrue(any(
            item.get("profile_title") == "The Lancet"
            and item.get("decision") == "profile_identity_unverified"
            for item in result["candidate_evidence"]
        ))

    def test_publisher_match_alone_cannot_establish_journal_identity(self):
        session = FakeSearchSession(LANCET_PROFILE)
        database = curator.ScimagoDatabase()
        database._live_session = session
        with patch.object(curator.time, "sleep", return_value=None):
            result = database.lookup_live_web(
                [TARGET_ISSN], TARGET, publisher="Elsevier Limited",
            )

        self.assertFalse(result["found"])
        self.assertEqual("UNRANKED", result["quartile"])
        self.assertTrue(any(
            item.get("sourceid") == "16590"
            and item.get("profile_publisher") == "Elsevier Limited"
            and item.get("publisher_consistent") is True
            and item.get("decision") == "profile_identity_unverified"
            for item in result["candidate_evidence"]
        ))

    def test_identity_verified_profile_supplies_its_own_quartile(self):
        session = FakeSearchSession(TARGET_PROFILE)
        database = curator.ScimagoDatabase()
        database._live_session = session
        with patch.object(curator.time, "sleep", return_value=None):
            result = database.lookup_live_web(
                [TARGET_ISSN], TARGET, publisher="American Meteorological Society",
            )
        self.assertTrue(result["found"])
        self.assertEqual("Q2", result["quartile"])
        self.assertEqual(TARGET, result["journal"])
        self.assertEqual("TITLE_MATCH", result["identity_method"])

    def test_page_wide_quartile_hint_is_not_profile_quartile_evidence(self):
        details = curator.parse_scimago_profile_details(
            "<html><h1>Example Journal</h1><div>Q1 search snippet</div></html>"
        )
        self.assertEqual("UNRANKED", details["quartile"])


if __name__ == "__main__":
    unittest.main()
