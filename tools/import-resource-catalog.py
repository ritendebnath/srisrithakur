#!/usr/bin/env python3
"""Create the public, source-linked library catalog from the reviewed workbook.

The workbook is deliberately not committed: it can contain operational notes.
This importer keeps only public discovery metadata and the original destination
URL. A record is published as an external link unless an editor has separately
entered an approved ``hosted_url`` in the workbook's "Your Drive URL" column.
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse
from xml.etree import ElementTree as ET
from zipfile import ZipFile

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def column_index(cell_ref: str) -> int:
    """Turn an Excel cell reference such as AA12 into a zero-based index."""
    index = 0
    for char in (char for char in cell_ref if char.isalpha()):
        index = index * 26 + ord(char) - 64
    return index - 1


def shared_strings(archive: ZipFile) -> list[str]:
    root = ET.fromstring(archive.read("xl/sharedStrings.xml"))
    return ["".join(item.itertext()) for item in root.findall("m:si", NS)]


def worksheet_rows(archive: ZipFile, strings: list[str]) -> list[list[str]]:
    root = ET.fromstring(archive.read("xl/worksheets/sheet2.xml"))
    rows: list[list[str]] = []
    for row in root.findall(".//m:sheetData/m:row", NS):
        values = [""] * 16
        for cell in row.findall("m:c", NS):
            value = cell.find("m:v", NS)
            text = "" if value is None or value.text is None else value.text
            if cell.get("t") == "s" and text:
                text = strings[int(text)]
            values[column_index(cell.get("r", "A1"))] = text.strip()
        rows.append(values)
    return rows


def clean_group(value: str) -> str:
    return value.split(". ", 1)[-1] if ". " in value[:4] else value


def record(row: list[str]) -> dict[str, object]:
    (resource_id, group, category, position, title, language, file_type, source_url,
     source_page, _downloads, _rights, action, _drive_folder, _notes, _status,
     hosted_url) = row
    # A hosted URL is intentionally opt-in. The catalog's suggested Drive folder
    # is not evidence of permission and must never become a public file URL.
    hosted_url = hosted_url if hosted_url.startswith(("https://", "http://", "/")) else ""
    source_url = source_url if source_url.startswith(("https://", "http://")) else ""
    return {
        "id": int(resource_id) if resource_id.isdigit() else resource_id,
        "group": clean_group(group),
        "category": category,
        "position": int(position) if position.isdigit() else position,
        "title": title,
        "language": language or "Unspecified",
        "format": file_type or "Link",
        "sourceUrl": source_url,
        "sourcePage": source_page if source_page.startswith(("https://", "http://")) else "",
        "delivery": "hosted" if hosted_url else "source",
        "url": hosted_url or source_url,
        "availability": "Embed" if action == "Embed from YouTube" else "External source",
    }


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit("Usage: import-resource-catalog.py INPUT.xlsx OUTPUT.json")
    input_path, output_path = map(Path, sys.argv[1:])
    with ZipFile(input_path) as archive:
        rows = worksheet_rows(archive, shared_strings(archive))
    if not rows or rows[0][0] != "ID":
        raise SystemExit("Expected the 'All Resources' worksheet with an ID header.")

    resources = [record(row) for row in rows[1:] if row[0]]
    if not resources:
        raise SystemExit("No resources were found in the workbook.")
    output = {
        "schemaVersion": 1,
        "generatedFrom": "Thakur Resource Catalog.xlsx",
        "resourceCount": len(resources),
        "sourceHosts": dict(sorted(Counter(urlparse(item["sourceUrl"]).netloc for item in resources if item["sourceUrl"]).items())),
        "rehostingPolicy": "Files remain on their original source unless a rights-cleared hosted URL is explicitly supplied.",
        "resources": resources,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(output, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"Wrote {len(resources)} source-linked records to {output_path}")


if __name__ == "__main__":
    main()
