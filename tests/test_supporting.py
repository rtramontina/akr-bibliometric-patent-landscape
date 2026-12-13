"""Exercise the supplement reader without storing an actual chapter or record."""
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree as ET
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import extract_supporting as si


def sample():
    tables = [[list(labels)] for labels in si.COLUMNS]
    tables[0].append(["Example", "Sample", "Synthetic"])
    tables[1].extend([["Test domain", "3", "2", "1", "1", "1", "0", "0"],
                      ["Total", "3", "2", "1", "1", "1", "0", "0"]])
    tables[2].append(["Sample", "A", "B", "B", "Review"])
    tables[3].append(["Sample", "Document", "B", "Test domain"])
    tables[4].append(["Test theme", "1 (50%)", "2 (25%)", "0 (0%)", "3", "+1", "4", "10%"])
    return tables


def write_input(path, tables, external=False, figures=(1, 2), omit_rels=False, missing_image=False):
    doc = ET.Element(si.W + "document")
    body = ET.SubElement(doc, si.W + "body")
    rels = ET.Element("Relationships")
    for rows in tables:
        t = ET.SubElement(body, si.W + "tbl")
        for row in rows:
            tr = ET.SubElement(t, si.W + "tr")
            for cell in row:
                tc = ET.SubElement(tr, si.W + "tc")
                ET.SubElement(ET.SubElement(tc, si.W + "p"), si.W + "t").text = cell
    with ZipFile(path, "w") as z:
        for n in figures:
            p = ET.SubElement(body, si.W + "p")
            ET.SubElement(p, si.W + "t").text = f"Supporting Figure S{n}. Test"
            if missing_image:
                continue
            ET.SubElement(p, si.A + "blip", {si.R + "embed": f"rel{n}"})
            target = f"media/test-{3-n}.png"
            ET.SubElement(rels, "Relationship", Id=f"rel{n}", Type="test/image",
                          Target=target, TargetMode="External" if external else "Internal")
            z.writestr("word/" + target, b"\x89PNG\r\n\x1a\n" + bytes([n]))
        z.writestr("word/document.xml", ET.tostring(doc))
        if not omit_rels:
            z.writestr("word/_rels/document.xml.rels", ET.tostring(rels))


class SupplementTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.source = Path(tmp.name) / "input.docx"
        self.out = Path(tmp.name) / "output"

    def test_current_supplement_has_five_tables_and_no_figures(self):
        tables = sample()
        write_input(self.source, tables, figures=())
        result = subprocess.run(
            [sys.executable, "-B", si.__file__, str(self.source), "--out", str(self.out)],
            capture_output=True, text=True, check=True,
        )
        self.assertIn("five tables and a checksum manifest", result.stdout)
        data = json.loads((self.out / "manifest.json").read_text())
        self.assertNotIn("S1–S2 image relationships", data["checks"])
        names = {f"Table_S{n}.csv" for n in range(1, 6)}
        self.assertEqual(set(data["sha256"]), names)
        self.assertEqual({p.name for p in self.out.iterdir()}, names | {"manifest.json"})
        for n, rows in enumerate(tables, 1):
            path = self.out / f"Table_S{n}.csv"
            self.assertEqual(data["sha256"][path.name], hashlib.sha256(path.read_bytes()).hexdigest())
            with path.open(encoding="utf-8", newline="") as fh:
                self.assertEqual(list(csv.reader(fh)), rows)

    def test_table_only_copy_needs_no_relationship_file(self):
        write_input(self.source, sample(), figures=(), omit_rels=True)
        self.assertEqual(si.parse(self.source.read_bytes()), (sample(), {}))

    def test_incomplete_legacy_figures_are_rejected(self):
        for figures, missing in [((1,), False), ((2,), False), ((1,), True), ((1, 2), True)]:
            with self.subTest(figures=figures, missing_image=missing):
                write_input(self.source, sample(), figures=figures, missing_image=missing)
                with self.assertRaisesRegex(ValueError, "supporting figure"):
                    si.extract(self.source, self.out)
                self.assertFalse(self.out.exists())

    def test_tables_relationship_order_and_hashes(self):
        tables = sample()
        write_input(self.source, tables)
        si.extract(self.source, self.out)
        data = json.loads((self.out / "manifest.json").read_text())
        self.assertIn("S1–S2 image relationships", data["checks"])
        self.assertEqual(data["source_sha256"], hashlib.sha256(self.source.read_bytes()).hexdigest())
        self.assertEqual(len(data["sha256"]), 7)
        for name, digest in data["sha256"].items():
            self.assertEqual(hashlib.sha256((self.out / name).read_bytes()).hexdigest(), digest)
        for n, rows in enumerate(tables, 1):
            with (self.out / f"Table_S{n}.csv").open(encoding="utf-8", newline="") as fh:
                self.assertEqual(list(csv.reader(fh)), rows)
        for n in (1, 2):
            self.assertEqual((self.out / f"Figure_S{n}.png").read_bytes()[-1], n)
        with self.assertRaisesRegex(ValueError, "new output directory"):
            si.extract(self.source, self.out)

    def test_counts_must_reconcile_before_writing(self):
        for index, row, col in [(1, 1, 2), (1, 2, 4), (4, 1, 6)]:
            with self.subTest(table=index + 1, column=col):
                tables = sample()
                tables[index][row][col] = "17"
                write_input(self.source, tables)
                with self.assertRaisesRegex(ValueError, f"Table S{index + 1}"):
                    si.extract(self.source, self.out)
                self.assertFalse(self.out.exists())

    def test_different_document_layout_is_rejected(self):
        write_input(self.source, sample()[:-1])
        with self.assertRaisesRegex(ValueError, "five"):
            si.extract(self.source, self.out)
        self.assertFalse(self.out.exists())

    def test_external_images_are_rejected(self):
        write_input(self.source, sample(), external=True)
        with self.assertRaisesRegex(ValueError, "embedded"):
            si.extract(self.source, self.out)
        self.assertFalse(self.out.exists())
