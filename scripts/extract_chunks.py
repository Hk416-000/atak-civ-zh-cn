#!/usr/bin/env python3
"""Extract translatable strings and safe UI arrays from atak-civ into sharded JSON chunks."""

import argparse
import json
import math
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from qa_audit import SAFE_LITERAL_ARRAYS
from validate_chunk import extract_placeholders

PACK_ROOT = Path(__file__).resolve().parent.parent
NUM_CHUNKS = 12


def parse_raw_strings_with_sections(xml_path: Path):
    raw = xml_path.read_text(encoding="utf-8")
    tree = ET.parse(xml_path)
    root = tree.getroot()

    section_by_name = {}
    current_section = "General"
    comment_re = re.compile(r"<!--\s*(.*?)\s*-->")
    name_re = re.compile(r'<string\s+[^>]*name="([^"]+)"')
    for line in raw.splitlines():
        cm = comment_re.search(line)
        if cm and "<string" not in line:
            sec = cm.group(1).strip()
            if sec and len(sec) < 80:
                current_section = sec
        nm = name_re.search(line)
        if nm:
            section_by_name[nm.group(1)] = current_section

    items = []
    for elem in root.findall("string"):
        name = elem.attrib["name"]
        trans = elem.attrib.get("translatable", "true").lower() != "false"
        text = elem.text if elem.text is not None else ""
        items.append(
            {
                "key": name,
                "en": text,
                "translatable": trans,
                "section": section_by_name.get(name, "General"),
                "placeholders": extract_placeholders(text),
            }
        )
    return items


def main():
    parser = argparse.ArgumentParser(description="Extract ATAK-CIV strings into translation chunks.")
    parser.add_argument(
        "--atak-repo",
        type=Path,
        default=PACK_ROOT.parent / "atak-civ",
        help="Path to local TAK-Product-Center/atak-civ checkout (default: ../atak-civ)",
    )
    parser.add_argument("--chunks", type=int, default=NUM_CHUNKS, help="Number of chunks")
    args = parser.parse_args()

    res_dir = args.atak_repo / "atak/ATAK/app/src/main/res"
    strings_en = res_dir / "values/strings.xml"
    strings_tw = res_dir / "values-zh-rTW/strings.xml"
    arrays_en = res_dir / "values/arrays.xml"

    chunks_dir = PACK_ROOT / "work/chunks"
    trans_dir = PACK_ROOT / "work/translated"
    chunks_dir.mkdir(parents=True, exist_ok=True)
    trans_dir.mkdir(parents=True, exist_ok=True)

    en_items = parse_raw_strings_with_sections(strings_en)
    tw_map = {}
    if strings_tw.exists():
        tw_tree = ET.parse(strings_tw).getroot()
        tw_map = {e.attrib["name"]: (e.text or "") for e in tw_tree.findall("string")}

    translatable = [x for x in en_items if x["translatable"]]
    print(f"Total EN strings: {len(en_items)}, translatable: {len(translatable)}")

    for x in translatable:
        tw = tw_map.get(x["key"], "")
        if tw and tw.strip() != x["en"].strip():
            x["tw_ref"] = tw

    chunk_size = math.ceil(len(translatable) / args.chunks)
    manifest = {"total_translatable": len(translatable), "chunks": []}

    for idx in range(args.chunks):
        start = idx * chunk_size
        end = min(start + chunk_size, len(translatable))
        batch = translatable[start:end]
        cid = f"chunk_{idx + 1:02d}"
        out_records = []
        for item in batch:
            rec = {"key": item["key"], "section": item["section"], "en": item["en"]}
            if item["placeholders"]:
                rec["placeholders"] = item["placeholders"]
            if "tw_ref" in item:
                rec["tw_ref"] = item["tw_ref"]
            out_records.append(rec)

        chunk_rel = f"work/chunks/{cid}.json"
        out_rel = f"work/translated/{cid}.json"
        (PACK_ROOT / chunk_rel).write_text(
            json.dumps(out_records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        manifest["chunks"].append(
            {"id": cid, "count": len(out_records), "start": start, "end": end, "input": chunk_rel, "output": out_rel}
        )
        print(f"  Wrote {cid}: {len(out_records)} items -> {chunk_rel}")

    arr_root = ET.parse(arrays_en).getroot()
    arr_by_name = {
        a.attrib["name"]: [(i.text or "") for i in a.findall("item")]
        for a in arr_root.findall("string-array")
    }
    arrays_out = [{"name": name, "items": arr_by_name[name]} for name in SAFE_LITERAL_ARRAYS]
    arr_in_rel = "work/chunks/arrays.json"
    (PACK_ROOT / arr_in_rel).write_text(
        json.dumps(arrays_out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    manifest["arrays"] = {
        "count": len(arrays_out),
        "input": arr_in_rel,
        "output": "work/translated/arrays.json",
    }

    (PACK_ROOT / "work/manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Wrote {arr_in_rel} ({len(arrays_out)} safe UI arrays) and work/manifest.json")


if __name__ == "__main__":
    main()
