#!/usr/bin/env python3
"""Extract the landscape chapter’s five supporting tables from a local DOCX."""

import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET
from zipfile import BadZipFile, ZipFile

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
COLUMNS = [
    ("Dataset and counting unit", "Count and scope", "Interpretation boundary"),
    ("Primary technological domain", "Relevant", "Reviewed", "Outside", "E2", "E3", "E4", "E5"),
    ("Lens family ID", "Earlier sample role", "Manual sample review", "Frozen taxonomy role", "Disposition"),
    ("Lens family ID", "Representative publication", "Frozen centrality role", "Primary technological domain"),
    ("Theme", "1974", "1990", "2004", "1974", "+2026", "Full", "Share"),
]


def paragraph(node):
    return "".join(t.text or "" for t in node.iter(W + "t")).strip()


def table(node):
    return [
        ["\n".join(paragraph(p) for p in c.findall(W + "p")) for c in row.findall(W + "tc")]
        for row in node.findall(W + "tr")
    ]


def validate(tables):
    if len(tables) != len(COLUMNS):
        raise ValueError("Expected five supporting tables for the landscape chapter.")
    for i, (rows, labels) in enumerate(zip(tables, COLUMNS), 1):
        if len(rows) < 2 or any(len(row) != len(labels) for row in rows):
            raise ValueError(f"Table S{i} has missing rows or inconsistent columns.")
        if not all(value.startswith(label) for value, label in zip(rows[0], labels)):
            raise ValueError(f"Table S{i} headers do not match the chapter supplement.")

    # Families have a single primary domain, so all S2 columns are additive.
    s2 = tables[1][1:]
    if len(s2) < 2 or s2[-1][0] != "Total":
        raise ValueError("Table S2 has no total row.")
    values = [[int(x) for x in row[1:]] for row in s2]
    for n, (relevant, reviewed, outside, *grades) in enumerate(values, 2):
        if (min(relevant, reviewed, outside, *grades) < 0 or
                reviewed + outside != relevant or sum(grades) != reviewed):
            raise ValueError(f"Table S2 row {n} has inconsistent review counts.")
    if [sum(col) for col in zip(*values[:-1])] != values[-1]:
        raise ValueError("Table S2 column totals do not reconcile.")

    # S5 themes overlap. Only time periods within one row can be added.
    for n, row in enumerate(tables[4][1:], 2):
        a, b, c, complete, partial, full = (int(x.split()[0].replace(",", "")) for x in row[1:7])
        if min(a, b, c, complete, partial, full) < 0 or a + b + c != complete or complete + partial != full:
            raise ValueError(f"Table S5 row {n} has inconsistent period counts.")


def parse(data):
    with ZipFile(io.BytesIO(data)) as z:
        def read(name):
            if z.getinfo(name).file_size > 32 * 1024 * 1024:
                raise ValueError("Unexpectedly large supplement component.")
            return z.read(name)

        body = ET.fromstring(read("word/document.xml")).find(W + "body")
        if body is None:
            raise ValueError("No Word document body.")
        tables = [table(t) for t in body.findall(W + "tbl")]
        validate(tables)
        # The current supplement has tables only. Older copies include a pair
        # of PNGs. A partially populated legacy document must still fail.
        rels = {}
        rel_path = "word/_rels/document.xml.rels"
        if rel_path in z.namelist():
            rels = {r.get("Id"): r.get("Target") for r in ET.fromstring(read(rel_path))
                    if r.get("Type", "").endswith("/image") and r.get("TargetMode") != "External"}
        images = {}
        pending = None
        for p in body.findall(W + "p"):
            heading = re.match(r"Supporting Figure (S\d+)\.", paragraph(p))
            if heading:
                if pending or heading[1] in images or heading[1] not in {"S1", "S2"}:
                    raise ValueError("Unexpected or incomplete supporting figure sequence.")
                pending = heading[1]
            for pic in p.iter(A + "blip"):
                target = rels.get(pic.get(R + "embed")) or ""
                if not pending or pending in images or not re.fullmatch(r"media/[\w.-]+\.png", target):
                    raise ValueError("Expected one embedded PNG per supporting figure heading.")
                image = read("word/" + target)
                if not image.startswith(b"\x89PNG\r\n\x1a\n"):
                    raise ValueError("The embedded image is not a PNG.")
                images[pending] = image
                pending = None
        if pending or (images and set(images) != {"S1", "S2"}):
            raise ValueError("Missing supporting figure.")
    return tables, images


def extract(source, out):
    if out.exists():
        raise ValueError("Choose a new output directory to preserve previous results.")
    data = source.read_bytes()
    tables, images = parse(data)
    files = {f"Figure_{key}.png": content for key, content in images.items()}
    for n, rows in enumerate(tables, 1):
        buffer = io.StringIO(newline="")
        csv.writer(buffer).writerows(rows)
        files[f"Table_S{n}.csv"] = buffer.getvalue().encode("utf-8")
    manifest = {
        "source_sha256": hashlib.sha256(data).hexdigest(),
        "python": sys.version.split()[0],
        "checks": ["S1–S5 headers", "S2 row and column totals", "S5 period totals"],
        "sha256": {key: hashlib.sha256(content).hexdigest() for key, content in files.items()},
    }
    if images:
        manifest["checks"].append("S1–S2 image relationships")
    out.mkdir(parents=True, exist_ok=False)
    for name, payload in files.items():
        (out / name).write_bytes(payload)
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return len(images)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("supplement", type=Path, help="Authorized local copy of the supporting DOCX")
    parser.add_argument("--out", type=Path, default=Path("results/supporting"))
    args = parser.parse_args()
    try:
        image_count = extract(args.supplement, args.out)
    except (OSError, ValueError, IndexError, BadZipFile, KeyError, ET.ParseError) as exc:
        parser.error(str(exc))
    figures = ", two figures" if image_count else ""
    print(f"Extracted five tables{figures} and a checksum manifest to {args.out}. Keep these files local.")


if __name__ == "__main__":
    main()
