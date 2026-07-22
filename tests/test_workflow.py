import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from enzyme_landscape.evidence import validate_evidence_level
from enzyme_landscape.family_normalization import family_representatives
from enzyme_landscape.networks import cooccurrence_edges
from enzyme_landscape.records import deduplicate_scholarly


class WorkflowTests(unittest.TestCase):
    def test_doi_precedes_title_deduplication(self):
        records = [
            {"source_id": "A", "doi": "https://doi.org/10.1/X", "title": "One", "year": "2020"},
            {"source_id": "B", "doi": "10.1/x", "title": "Different", "year": "2021"},
        ]
        kept, report = deduplicate_scholarly(records)
        self.assertEqual(len(kept), 1)
        self.assertEqual(report[0]["rule"], "doi")

    def test_family_representative_is_earliest_priority(self):
        records = [
            {"simple_family_id": "F1", "publication_number": "B", "priority_date": "2021-01-01"},
            {"simple_family_id": "F1", "publication_number": "A", "priority_date": "2020-01-01"},
        ]
        result = family_representatives(records)
        self.assertEqual(result[0]["publication_number"], "A")
        self.assertEqual(result[0]["family_document_count"], "2")

    def test_cooccurrence_deduplicates_terms_within_record(self):
        result = cooccurrence_edges([{"keywords": "redox; enzyme; redox"}], "keywords")
        self.assertEqual(result, [{"source": "enzyme", "target": "redox", "weight": 1}])

    def test_evidence_level_validation(self):
        self.assertEqual(validate_evidence_level("E5_PROCESS"), "E5")
        with self.assertRaises(ValueError):
            validate_evidence_level("E6")


if __name__ == "__main__":
    unittest.main()

