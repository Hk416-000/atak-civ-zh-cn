#!/usr/bin/env python3
"""Assemble validated translated chunks into Android-compliant values-zh-rCN XML files."""

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from xml.sax.saxutils import escape

from qa_audit import SAFE_LITERAL_ARRAYS
from validate_chunk import validate_chunk

PACK_ROOT = Path(__file__).resolve().parent.parent


def android_escape_text(text: str) -> str:
    """Escape text cleanly for Android string XML resources."""
    s = escape(text, {"<": "&lt;", ">": "&gt;"})

    if s.startswith('"') and s.endswith('"') and len(s) >= 2:
        inner = s[1:-1]
        inner = re.sub(r'(?<!\\)"', r'\"', inner)
        inner = re.sub(r"(?<!\\)'", r"\'", inner)
        return f'"{inner}"'

    s = re.sub(r"(?<!\\)'", r"\'", s)
    s = re.sub(r'(?<!\\)"', r'\"', s)
    if s.startswith("@") or s.startswith("?"):
        s = "\\" + s
    return s


def build_strings_xml(strings_en: Path, merged: dict) -> str:
    en_root = ET.parse(strings_en).getroot()
    lines = ['<?xml version="1.0" encoding="utf-8"?>', "<resources>"]
    written = 0
    for elem in en_root.findall("string"):
        if elem.attrib.get("translatable", "true").lower() == "false":
            continue
        name = elem.attrib["name"]
        zh = merged[name]
        escaped = android_escape_text(zh)
        lines.append(f'    <string name="{name}">{escaped}</string>')
        written += 1
    lines.append("</resources>")
    lines.append("")
    content = "\n".join(lines)
    parsed = ET.fromstring(content)
    if len(parsed.findall("string")) != written:
        raise RuntimeError(f"XML string count mismatch: {len(parsed.findall('string'))} != {written}")
    return content


def build_arrays_xml(arrays_en: Path, arrays_data: list) -> str:
    en_arr_map = {
        a.attrib["name"]: [i.text or "" for i in a.findall("item")]
        for a in ET.parse(arrays_en).getroot().findall("string-array")
    }
    names = [a["name"] for a in arrays_data]
    if names != SAFE_LITERAL_ARRAYS:
        raise RuntimeError(f"arrays.json mismatch: expected {SAFE_LITERAL_ARRAYS}, got {names}")

    lines = [
        '<?xml version="1.0" encoding="utf-8"?>',
        "<resources>",
        "    <!-- Safe UI-facing string-arrays verified against ATAK 5.5.1.10 Java source.",
        "         geofence_triggers and geofence_tracked_types are intentionally omitted",
        "         because GeoFenceReceiver parses their selected items via Enum.valueOf(). -->",
    ]
    for arr in arrays_data:
        name = arr["name"]
        items = arr["items"]
        if len(items) != len(en_arr_map[name]):
            raise RuntimeError(
                f"Array '{name}' item count mismatch: {len(items)} != {len(en_arr_map[name])}"
            )
        lines.append(f'    <string-array name="{name}">')
        for item in items:
            lines.append(f"        <item>{android_escape_text(item)}</item>")
        lines.append("    </string-array>")
    lines.append("</resources>")
    lines.append("")
    content = "\n".join(lines)
    ET.fromstring(content)
    return content


def resolve_manifest_path(raw_path: str) -> Path:
    p = Path(raw_path)
    return p if p.is_absolute() else (PACK_ROOT / p)


def main():
    parser = argparse.ArgumentParser(description="Build values-zh-rCN XML files from translated chunks.")
    parser.add_argument(
        "--atak-repo",
        type=Path,
        default=PACK_ROOT.parent / "atak-civ",
        help="Path to local TAK-Product-Center/atak-civ checkout (default: ../atak-civ)",
    )
    parser.add_argument(
        "--install",
        action="store_true",
        help="Also install built XML files into <atak-repo>/atak/ATAK/app/src/main/res/values-zh-rCN",
    )
    args = parser.parse_args()

    strings_en = args.atak_repo / "atak/ATAK/app/src/main/res/values/strings.xml"
    arrays_en = args.atak_repo / "atak/ATAK/app/src/main/res/values/arrays.xml"
    manifest = json.loads((PACK_ROOT / "work/manifest.json").read_text(encoding="utf-8"))

    merged = {}
    total_errors = 0
    total_warnings = 0

    for ch in manifest["chunks"]:
        in_p = resolve_manifest_path(ch["input"])
        out_p = resolve_manifest_path(ch["output"])
        errs, warns = validate_chunk(in_p, out_p)
        total_errors += len(errs)
        total_warnings += len(warns)
        print(f"[{ch['id']}] errors={len(errs)}, warnings={len(warns)}")
        for e in errs[:10]:
            print("  ERROR:", e)
        if not errs:
            merged.update(json.loads(out_p.read_text(encoding="utf-8")))

    if total_errors > 0:
        print(f"FAILED: {total_errors} total validation errors across chunks.")
        sys.exit(1)

    arr_out_p = resolve_manifest_path(manifest["arrays"]["output"])
    if not arr_out_p.exists():
        print(f"FAILED: Required translated arrays file missing: {arr_out_p}")
        sys.exit(1)

    strings_xml = build_strings_xml(strings_en, merged)
    arrays_data = json.loads(arr_out_p.read_text(encoding="utf-8"))
    arrays_xml = build_arrays_xml(arrays_en, arrays_data)

    target_dirs = [PACK_ROOT / "values-zh-rCN"]
    if args.install:
        target_dirs.append(args.atak_repo / "atak/ATAK/app/src/main/res/values-zh-rCN")

    for d in target_dirs:
        d.mkdir(parents=True, exist_ok=True)
        (d / "strings.xml").write_text(strings_xml, encoding="utf-8")
        (d / "arrays.xml").write_text(arrays_xml, encoding="utf-8")
        print(f"Wrote {d / 'strings.xml'} ({len(merged)} strings) and {d / 'arrays.xml'} ({len(arrays_data)} arrays)")

    print(f"SUCCESS: Built XML cleanly. Total warnings: {total_warnings}")


if __name__ == "__main__":
    main()
