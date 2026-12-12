"""Run the public command in isolation and verify all generated artifacts."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "run_synthetic_workflow.py"
EXAMPLES = ROOT / "examples"
SCHOLARLY = "source_id,title,year,doi\n"
PATENTS = "publication_number,simple_family_id,priority_date,evidence_level\n"


class CliTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name)
        self.out = self.work / "results"
        self.scholarly = self.work / "papers.csv"
        self.patents = self.work / "patents.csv"
        self.scholarly.write_text(SCHOLARLY + "S1,Example,2020,10.0000/synthetic\n", encoding="utf-8")
        self.patents.write_text(PATENTS + "P1,F1,2020-02-29,E5_PROCESS\n", encoding="utf-8")

    def invoke(self, error=None):
        result = subprocess.run(
            [sys.executable, "-B", str(SCRIPT), "--scholarly", str(self.scholarly),
             "--patents", str(self.patents), "--out", str(self.out)],
            cwd=self.work, capture_output=True, text=True,
        )
        if error is None:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn("Traceback", result.stderr)
            self.assertIn(error, result.stderr)

    def test_all_seven_example_outputs_match_byte_for_byte(self):
        self.scholarly = EXAMPLES / "synthetic" / "scholarly_records.csv"
        self.patents = EXAMPLES / "synthetic" / "patent_records.csv"
        self.invoke()
        expected = {p.name: p for p in (EXAMPLES / "expected").iterdir() if p.is_file()}
        self.assertEqual(len(expected), 7)
        self.assertEqual({p.name for p in self.out.iterdir()}, set(expected))
        for name, fixture in expected.items():
            with self.subTest(output=name):
                self.assertEqual((self.out / name).read_bytes(), fixture.read_bytes())

    def test_empty_result_tables_keep_their_headers(self):
        self.invoke()
        self.assertEqual((self.out / "keyword_edges.csv").read_bytes(), b"source,target,weight\r\n")
        self.assertEqual((self.out / "scholarly_exclusions.csv").read_bytes(),
                         b"excluded_source_id,kept_index,rule\r\n")

    def test_optional_doi_and_resolver_forms(self):
        self.scholarly.write_text(
            SCHOLARLY + "A,One,2021,\nB,Two,2022,https://doi.org/10.1234/X\n"
            "C,Three,2023,10.1234/x\n", encoding="utf-8",
        )
        self.invoke()
        self.assertIn("C,1,doi", (self.out / "scholarly_exclusions.csv").read_text(encoding="utf-8"))

    def test_invalid_scholarly_inputs(self):
        for content, message in (
            ("", "empty input"),
            (SCHOLARLY, "no data rows"),
            ("source_id,title,year,\n", "blank column header"),
            ("source_id,title,year,title\n", "duplicate column header"),
            ("source_id,year\nS1,2021\n", "missing required columns: title"),
            (SCHOLARLY + "S1,One,2021\n", "line 2: expected 4 fields, got 3"),
            (SCHOLARLY + "S1,One,2021,,extra\n", "line 2: expected 4 fields, got 5"),
            (SCHOLARLY + "S1, ,2021,\n", "line 2: missing title"),
            (SCHOLARLY + "S1,One,0000,\n", "four-digit year"),
            (SCHOLARLY + "S1,One,202A,\n", "four-digit year"),
            (SCHOLARLY + "S1,One,22,\n", "four-digit year"),
            (SCHOLARLY + "S1,One,2021,https://doi.org/\n", "invalid DOI"),
            (SCHOLARLY + "S1,One,2021,10.1234/bad suffix\n", "invalid DOI"),
            (SCHOLARLY + "S1,One,2021,not-a-doi\n", "invalid DOI"),
        ):
            with self.subTest(content=content):
                self.scholarly.write_text(content, encoding="utf-8")
                self.invoke(message)
                self.assertFalse(self.out.exists())

    def test_invalid_patent_inputs(self):
        for content, message in (
            ("", "empty input"),
            (PATENTS, "no data rows"),
            ("publication_number,simple_family_id,priority_date\n", "missing required columns: evidence_level"),
            (PATENTS + "P1,F1,2020-02-29\n", "line 2: expected 4 fields, got 3"),
            (PATENTS + "P1,F1,2021-02-29,E1\n", "invalid priority_date"),
            (PATENTS + "P1,F1,20210101,E1\n", "invalid priority_date"),
            (PATENTS + "P1,F1,2021-01-01,\n", "line 2: missing evidence_level"),
            (PATENTS + "P1,F1,2021-01-01,E6\n", "line 2: Unknown evidence level"),
        ):
            with self.subTest(content=content):
                self.patents.write_text(content, encoding="utf-8")
                self.invoke(message)
                self.assertFalse(self.out.exists())

    def test_same_source_requires_consistent_doi(self):
        for first, second, message in (
            ("", "10.1234/a", "DOI present in only some records"),
            ("10.1234/a", "", "DOI present in only some records"),
            ("10.1234/a", "10.1234/b", "conflicting DOIs"),
        ):
            with self.subTest(first=first, second=second):
                self.scholarly.write_text(
                    SCHOLARLY + f"S1,One,2020,{first}\nS1,Two,2021,{second}\n", encoding="utf-8",
                )
                self.invoke(f"review source_id 'S1': {message}")
                self.assertFalse(self.out.exists())

    def test_duplicate_publications_and_conflicting_family_assignments(self):
        header = PATENTS.rstrip() + ",domain\n"
        for second, message in (
            ("P1,F1,2020-01-01,E5,Other", "duplicate publication_number 'P1'"),
            ("P1,F2,2021-01-01,E5,Other", "duplicate publication_number 'P1'"),
            ("P2,F1,2021-01-01,E5,Biomass", "simple_family_id 'F1': inconsistent domain"),
            ("P2,F1,2021-01-01,E4,Other", "simple_family_id 'F1': inconsistent evidence_level"),
        ):
            with self.subTest(second=second):
                self.patents.write_text(header + "P1,F1,2020-01-01,E5,Other\n" + second + "\n",
                                        encoding="utf-8")
                self.invoke(message)
                self.assertFalse(self.out.exists())

    def test_domain_is_single_label_in_both_files(self):
        for path in (self.scholarly, self.patents):
            with self.subTest(path=path):
                original = path.read_text(encoding="utf-8")
                header, record = original.splitlines()
                path.write_text(f"{header},domain\n{record},A;B\n", encoding="utf-8")
                self.invoke(f"{path}, line 2: review domain")
                self.assertFalse(self.out.exists())
                path.write_text(original, encoding="utf-8")

    def test_consistent_duplicates_keep_existing_deduplication_rules(self):
        self.scholarly.write_text(
            SCHOLARLY + "A,One,2020,\nA,One,2020,\nB,Two,2021,10.1234/x\n"
            "B,Two,2021,https://doi.org/10.1234/X\n", encoding="utf-8",
        )
        self.patents.write_text(PATENTS + "P1,F1,2020-01-01,E5_PROCESS\nP2,F1,2021-01-01,E5\n",
                                encoding="utf-8")
        self.invoke()
        report = (self.out / "scholarly_exclusions.csv").read_text(encoding="utf-8")
        self.assertEqual(report.splitlines()[1:], ["A,0,source_id", "B,1,doi"])

    def test_input_named_like_output_is_preserved(self):
        self.out = self.work
        self.scholarly = self.scholarly.rename(self.work / "scholarly_exclusions.csv")
        original = self.scholarly.read_bytes()
        self.invoke("refusing to overwrite")
        self.assertEqual(self.scholarly.read_bytes(), original)
        self.assertFalse((self.out / "scholarly_annual.csv").exists())

    def test_manifest_link_to_input_is_preserved(self):
        self.out.mkdir()
        (self.out / "manifest.json").hardlink_to(self.patents)
        original = self.patents.read_bytes()
        self.invoke("refusing to overwrite")
        self.assertEqual(self.patents.read_bytes(), original)
        self.assertFalse((self.out / "scholarly_annual.csv").exists())


if __name__ == "__main__":
    unittest.main()
