#!/usr/bin/env python3
"""Optional atomic, reversible patch for the 30 hardcoded English preference strings in res/xml/*.xml."""

import argparse
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from xml.sax.saxutils import escape

PATCH_DIR = Path(__file__).resolve().parent
PACK_ROOT = PATCH_DIR.parent.parent
PATCH_MAP = PATCH_DIR / "patch_map.json"

sys.path.insert(0, str(PACK_ROOT / "scripts"))
from qa_audit import check_android_xml_escaping  # noqa: E402
from validate_chunk import TW_IDIOMS, find_non_gb2312_cjk  # noqa: E402


def build_ext_xml(entries: list[dict], field: str) -> str:
    lines = ['<?xml version="1.0" encoding="utf-8"?>', "<resources>"]
    for e in entries:
        val = escape(e[field]).replace("'", r"\'").replace('"', r"\"")
        lines.append(f'    <string name="{e["key"]}">{val}</string>')
    lines.append("</resources>")
    lines.append("")
    content = "\n".join(lines)
    ET.fromstring(content)
    return content


def self_test() -> int:
    entries = json.loads(PATCH_MAP.read_text(encoding="utf-8"))
    errors = []
    seen = set()
    for e in entries:
        k = e["key"]
        if k in seen:
            errors.append(f"Duplicate key: {k}")
        seen.add(k)
        zh = e["zh"]
        en = e["en"]
        if not zh.strip():
            errors.append(f"[{k}] empty zh translation")
        errors.extend(check_android_xml_escaping(k, zh, en))
        bt = find_non_gb2312_cjk(zh)
        if bt:
            errors.append(f"[{k}] Traditional CJK {bt} in {zh!r}")
        for tw_w, sc_w in TW_IDIOMS:
            if tw_w in zh:
                errors.append(f"[{k}] Taiwan idiom '{tw_w}' (prefer '{sc_w}') in {zh!r}")

    build_ext_xml(entries, "en")
    build_ext_xml(entries, "zh")

    if errors:
        for err in errors:
            print("ERROR:", err, file=sys.stderr)
        return 1
    print(f"Self-test passed: {len(entries)} entries valid in patch_map.json")
    return 0


def main():
    parser = argparse.ArgumentParser(
        description="Atomically apply or revert optional localization for hardcoded res/xml preference strings."
    )
    parser.add_argument("atak_civ_dir", nargs="?", type=Path, help="Path to atak-civ root")
    parser.add_argument("--revert", action="store_true", help="Safely revert applied patch")
    parser.add_argument("--self-test", action="store_true", help="Validate patch_map.json only")
    args = parser.parse_args()

    if args.self_test:
        sys.exit(self_test())

    if not args.atak_civ_dir:
        parser.error("atak_civ_dir is required unless --self-test is specified")

    res_dir = args.atak_civ_dir / "atak/ATAK/app/src/main/res"
    xml_dir = res_dir / "xml"
    if not xml_dir.is_dir():
        print(f"ERROR: Could not find {xml_dir}", file=sys.stderr)
        sys.exit(1)

    entries = json.loads(PATCH_MAP.read_text(encoding="utf-8"))
    expected_en_xml = build_ext_xml(entries, "en")
    expected_zh_xml = build_ext_xml(entries, "zh")
    en_ext = res_dir / "values/strings_zhcn_ext.xml"
    zh_ext = res_dir / "values-zh-rCN/strings_zhcn_ext.xml"

    by_file: dict[str, list[dict]] = {}
    for e in entries:
        by_file.setdefault(e["file"], []).append(e)

    # Pre-flight validation across ALL 15 files and ALL 30 attributes before mutating anything
    preflight_errors = []
    planned_updates: dict[Path, str] = {}

    for fn, file_entries in by_file.items():
        fp = xml_dir / fn
        if not fp.exists():
            preflight_errors.append(f"Missing target XML file: {fp}")
            continue
        text = fp.read_text(encoding="utf-8")
        new_text = text
        for e in file_entries:
            en_attr = f'android:{e["attr"]}="{e["en"]}"'
            ref_attr = f'android:{e["attr"]}="@string/{e["key"]}"'
            en_hits = new_text.count(en_attr)
            ref_hits = new_text.count(ref_attr)
            if args.revert:
                if ref_hits != 1 or en_hits != 0:
                    preflight_errors.append(
                        f"{fn}: expected exactly 1 patched attr {ref_attr} (got ref={ref_hits}, en={en_hits})"
                    )
                else:
                    new_text = new_text.replace(ref_attr, en_attr, 1)
            else:
                if en_hits != 1 or ref_hits != 0:
                    preflight_errors.append(
                        f"{fn}: expected exactly 1 unpatched attr {en_attr} (got en={en_hits}, ref={ref_hits})"
                    )
                else:
                    new_text = new_text.replace(en_attr, ref_attr, 1)
        if not preflight_errors:
            try:
                ET.fromstring(new_text)
            except ET.ParseError as exc:
                preflight_errors.append(f"{fn}: resulting XML invalid: {exc}")
            planned_updates[fp] = new_text

    # Pre-flight ownership check on ext string files
    if args.revert:
        for p, expected in ((en_ext, expected_en_xml), (zh_ext, expected_zh_xml)):
            if not p.exists():
                preflight_errors.append(f"Expected generated file missing on revert: {p}")
            elif p.read_text(encoding="utf-8") != expected:
                preflight_errors.append(
                    f"Refusing to delete {p}: file contents differ from this patch's generated output"
                )
    else:
        for p, expected in ((en_ext, expected_en_xml), (zh_ext, expected_zh_xml)):
            if p.exists() and p.read_text(encoding="utf-8") != expected:
                preflight_errors.append(
                    f"Refusing to overwrite unrelated existing file: {p}"
                )

    if preflight_errors:
        print("ABORTED (no files modified). Pre-flight checks failed:", file=sys.stderr)
        for err in preflight_errors:
            print("  -", err, file=sys.stderr)
        sys.exit(1)

    # Commit phase (all 30 targets verified)
    for fp, new_text in planned_updates.items():
        fp.write_text(new_text, encoding="utf-8")

    if args.revert:
        # Confirm zero remaining @string/zhcn_ext_pref_* references across xml_dir before deleting ext files
        for p in xml_dir.glob("*.xml"):
            if "@string/zhcn_ext_pref_" in p.read_text(encoding="utf-8", errors="replace"):
                print(
                    f"ERROR: Remaining @string/zhcn_ext_pref_ reference in {p}; keeping ext files.",
                    file=sys.stderr,
                )
                sys.exit(1)
        en_ext.unlink()
        zh_ext.unlink()
        print(f"Reverted all {len(entries)} preference attributes and safely removed ext string files.")
    else:
        (res_dir / "values").mkdir(parents=True, exist_ok=True)
        (res_dir / "values-zh-rCN").mkdir(parents=True, exist_ok=True)
        en_ext.write_text(expected_en_xml, encoding="utf-8")
        zh_ext.write_text(expected_zh_xml, encoding="utf-8")
        print(f"Applied all {len(entries)} preference attributes and generated ext string files.")


if __name__ == "__main__":
    main()
