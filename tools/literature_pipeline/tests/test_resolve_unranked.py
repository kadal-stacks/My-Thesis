from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[2] / "02_Code" / "Journal Curator" / "resolve_unranked.py"
spec = importlib.util.spec_from_file_location("resolve_unranked", SCRIPT)
resolver = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(resolver)


class SelectUnrankedTests(unittest.TestCase):
    def test_selects_only_yearpass_unranked_journal_candidates(self):
        xml = """<?xml version="1.0"?>
<JournalCurationReport>
  <Papers>
    <Paper status="FAIL">
      <Filename>current-unranked.pdf</Filename><FilePath>current-unranked.pdf</FilePath>
      <VenueCategory>JOURNAL</VenueCategory><Year>2024</Year><YearPass>true</YearPass>
      <JournalTitle>Journal of Testing</JournalTitle><ISSNs>1234-5678</ISSNs>
      <ScimagoQuartile>UNRANKED</ScimagoQuartile><SourceSHA256>abc123</SourceSHA256>
    </Paper>
    <Paper status="FAIL">
      <Filename>old-unranked.pdf</Filename><Year>2018</Year><YearPass>false</YearPass>
      <VenueCategory>JOURNAL</VenueCategory><JournalTitle>Old Journal</JournalTitle>
      <ScimagoQuartile>UNRANKED</ScimagoQuartile>
    </Paper>
    <Paper status="PASS">
      <Filename>ranked.pdf</Filename><Year>2025</Year><YearPass>true</YearPass>
      <VenueCategory>JOURNAL</VenueCategory><JournalTitle>Ranked Journal</JournalTitle>
      <ScimagoQuartile>Q2</ScimagoQuartile>
    </Paper>
    <Paper status="FAIL">
      <Filename>thesis.pdf</Filename><Year>2025</Year><YearPass>true</YearPass>
      <VenueCategory>THESIS_OR_REPORT</VenueCategory><JournalTitle>Repository</JournalTitle>
      <ScimagoQuartile>UNRANKED</ScimagoQuartile>
    </Paper>
  </Papers>
</JournalCurationReport>
"""
        with tempfile.TemporaryDirectory() as tmp:
            report = Path(tmp) / "report.xml"
            report.write_text(xml, encoding="utf-8")
            selected = resolver.select_unranked_records(report)

        self.assertEqual(1, len(selected))
        self.assertEqual("current-unranked.pdf", selected[0]["filename"])
        self.assertEqual("abc123", selected[0]["source_sha256"])
        self.assertEqual(["1234-5678"], selected[0]["issns"])


if __name__ == "__main__":
    unittest.main()
