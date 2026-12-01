from __future__ import annotations

import sys
import unittest
from pathlib import Path

CURATOR_DIR = Path(__file__).resolve().parents[3] / "02_Code" / "Journal Curator"
sys.path.insert(0, str(CURATOR_DIR))

import scopus_serial_api as scopus


def sample_entry(
    title: str = "Journal of Environmental Systems",
    publisher: str = "Example Academic Press",
    issn: str = "1234-5678",
) -> dict:
    return {
        "dc:title": title,
        "dc:publisher": publisher,
        "source-id": "21100999999",
        "prism:aggregationType": "journal",
        "prism:issn": issn,
        "prism:eIssn": "8765-4321",
        "SJRList": {"SJR": [{"@year": "2023", "$": "0.812"}]},
        "citeScoreYearInfoList": {
            "citeScoreYearInfo": [
                {
                    "@year": "2023",
                    "citeScoreInformationList": {
                        "citeScoreInfo": [{
                            "docType": "all",
                            "citeScore": "6.4",
                            "citeScoreSubjectRank": [
                                {"subjectCode": "2105", "subjectName": "Environmental Science", "rank": "80/250", "percentile": "68"},
                                {"subjectCode": "2308", "subjectName": "Management", "rank": "20/100", "percentile": "80"},
                            ],
                        }]
                    },
                },
                {
                    "@year": "2022",
                    "citeScoreInformationList": {
                        "citeScoreInfo": [{
                            "docType": "all",
                            "citeScore": "5.9",
                            "citeScoreSubjectRank": [
                                {"subjectCode": "2105", "subjectName": "Environmental Science", "rank": "90/250", "percentile": "64"}
                            ],
                        }]
                    },
                },
            ]
        },
    }


class SerialTitleParserTests(unittest.TestCase):
    def test_parses_nested_citescore_information_list(self):
        parsed = scopus.parse_serial_title_entry(sample_entry())
        self.assertEqual("21100999999", parsed["source_id"])
        self.assertEqual("0.812", parsed["sjr_score"])
        self.assertEqual(2023, parsed["sjr_year"])
        self.assertEqual("6.4", parsed["citescore"])
        self.assertEqual(2023, parsed["citescore_year"])
        self.assertEqual(80.0, parsed["citescore_percentile"])
        self.assertEqual("Q1", parsed["citescore_quartile"])
        self.assertEqual(2, len(parsed["citescore_subject_ranks"]))
        self.assertEqual("Environmental Science", parsed["citescore_subject_ranks"][0]["category"])

    def test_supports_single_object_response_nodes(self):
        entry = sample_entry()
        entry["citeScoreYearInfoList"]["citeScoreYearInfo"] = entry["citeScoreYearInfoList"]["citeScoreYearInfo"][0]
        entry["citeScoreYearInfoList"]["citeScoreYearInfo"]["citeScoreInformationList"]["citeScoreInfo"] = (
            entry["citeScoreYearInfoList"]["citeScoreYearInfo"]["citeScoreInformationList"]["citeScoreInfo"][0]
        )
        parsed = scopus.parse_serial_title_entry(entry)
        self.assertEqual(2023, parsed["citescore_year"])
        self.assertEqual(2, len(parsed["citescore_subject_ranks"]))

    def test_search_result_without_yearly_percentiles_remains_unranked(self):
        entry = sample_entry()
        entry["citeScoreYearInfoList"] = {
            "citeScoreCurrentMetric": "4.25",
            "citeScoreCurrentMetricYear": "2024",
        }
        parsed = scopus.parse_serial_title_entry(entry)
        self.assertEqual("4.25", parsed["citescore"])
        self.assertEqual(2024, parsed["citescore_year"])
        self.assertIsNone(parsed["citescore_percentile"])
        self.assertEqual("UNRANKED", parsed["citescore_quartile"])

    def test_title_search_does_not_accept_first_unrelated_candidate(self):
        unrelated = scopus.parse_serial_title_entry(
            sample_entry(title="Journal of Cell Biology", issn="1111-1111")
        )
        target = scopus.parse_serial_title_entry(
            sample_entry(title="Journal of Environmental Systems", issn="1234-5678")
        )
        result = scopus.choose_serial_candidate(
            [unrelated, target], ["1234-5678"], "Journal of Environmental Systems",
            "Example Academic Press",
        )
        self.assertEqual("21100999999", result["source_id"])
        self.assertEqual("ISSN_EXACT", result["match_method"])

    def test_near_tied_candidates_are_not_silently_selected(self):
        one = sample_entry(title="Journal of Environmental Systems", issn="1234-5678")
        two = sample_entry(title="Journal of Environmental Systems", issn="9999-9999")
        result = scopus.choose_serial_candidate(
            [one, two], [], "Journal of Environmental Systems", "Example Academic Press",
        )
        self.assertIsNone(result)


class FakeResponse:
    def __init__(self, status_code: int, payload: dict | None = None, headers: dict | None = None):
        self.status_code = status_code
        self._payload = payload or {}
        self.headers = headers or {}

    def json(self):
        return self._payload


class FakeSession:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def get(self, url, params=None, headers=None, timeout=None):
        self.calls.append((url, params, headers, timeout))
        return self.responses.pop(0)


class SerialTitleClientTests(unittest.TestCase):
    def test_reports_entitlement_error_and_preserves_insttoken_header(self):
        session = FakeSession([FakeResponse(403, headers={"X-ELS-Status": "NO_ENTITLEMENT"})])
        result = scopus.resolve_scopus_serial(
            ["1234-5678"], "Journal of Environmental Systems", "Example Academic Press",
            api_key="test-key", inst_token="test-inst-token", session=session, retries=0,
        )
        self.assertEqual("entitlement_denied", result["api_status"])
        self.assertEqual(403, result["http_status"])
        self.assertEqual("test-inst-token", session.calls[0][2]["X-ELS-Insttoken"])

    def test_reports_invalid_credentials_separately(self):
        session = FakeSession([FakeResponse(401)])
        result = scopus.resolve_scopus_serial(
            ["1234-5678"], "Journal of Environmental Systems", "",
            api_key="test-key", session=session, retries=0,
        )
        self.assertEqual("invalid_credentials", result["api_status"])

    def test_records_successful_exact_issn_match(self):
        payload = {"serial-metadata-response": {"entry": [sample_entry()]}}
        session = FakeSession([FakeResponse(200, payload)])
        result = scopus.resolve_scopus_serial(
            ["1234-5678"], "Journal of Environmental Systems", "Example Academic Press",
            api_key="test-key", session=session, retries=0,
        )
        self.assertEqual("matched", result["api_status"])
        self.assertEqual("ISSN_EXACT", result["source"]["match_method"])
        self.assertEqual("Q1", result["source"]["citescore_quartile"])

    def test_missing_api_key_is_diagnostic_not_silent_failure(self):
        result = scopus.resolve_scopus_serial([], "Journal", "", api_key="")
        self.assertEqual("credentials_missing", result["api_status"])


if __name__ == "__main__":
    unittest.main()
