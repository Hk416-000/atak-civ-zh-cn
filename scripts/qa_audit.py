#!/usr/bin/env python3
"""Portable AAPT2-grade XML lint, JVM String.format test, and upstream parity audit."""

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

from validate_chunk import (
    PLACEHOLDER_RE,
    PROTECTED_MACHINE_VALUE_KEYS,
    TW_IDIOMS,
    find_non_gb2312_cjk,
)

PACK_ROOT = Path(__file__).resolve().parent.parent

# Exact verified whitelist of safe UI string-arrays in arrays.xml
SAFE_LITERAL_ARRAYS = [
    "alt_display_label",
    "north_refs_label",
    "rb_distance_label",
    "delete_stale_names",
    "location_marker_enteries",
    "polar_distance_units",
    "polar_north_options",
    "polar_radial_units",
    "polar_zoom_method",
    "polar_action",
    "reporting_strategy_names",
    "grid_type_names",
]

# Arrays intentionally excluded because GeoFenceReceiver.java parses them via Enum.valueOf()
UNSAFE_ARRAYS = {"geofence_triggers", "geofence_tracked_types"}

# Core glossary UI labels that must stay 100% consistent across all strings
CORE_CONSISTENCY_TERMS = {
    "OK", "Cancel", "Delete", "Remove", "Save", "Close", "Edit", "Settings",
    "Preferences", "Control Preferences", "Domain Preferences",
    "Overlay Manager", "Mission Package", "Data Package",
    "Bloodhound", "Geofence", "Geo Fence", "Elevation Profile", "Callsign",
    "Range & Bearing", "Point Dropper", "Viewshed", "Resection", "Remarks",
    "Attachments", "Export", "Import", "Search", "Default", "Custom",
    "Friendly", "Hostile", "Neutral", "Unknown", "Waypoint", "Route",
}


def check_android_xml_escaping(label: str, text: str, en_text: str | None = None):
    """Validate Android resource escaping rules and format specifiers."""
    issues = []

    zh_specs = [m.group(0) for m in PLACEHOLDER_RE.finditer(text)]
    if en_text is not None:
        en_specs = [m.group(0) for m in PLACEHOLDER_RE.finditer(en_text)]
        if Counter(en_specs) != Counter(zh_specs):
            issues.append(f"[{label}] format specifier mismatch: en={en_specs} vs zh={zh_specs}")

    # Detect stray unescaped '%' when string has real format specifiers OR invalid %<letter> pattern
    stripped = PLACEHOLDER_RE.sub("", text)
    has_real_fmt = any(s not in ("%%", "%n") for s in zh_specs)
    if has_real_fmt and "%" in stripped:
        issues.append(
            f"[{label}] stray unescaped '%' in formatted string (aapt2/String.format error): {text!r}"
        )
    elif not has_real_fmt and re.search(r"%(?:(\d+)\$)?[A-Za-z]", stripped):
        # Catch invalid format specifiers like %q even in standalone mode
        if en_text is None or not re.search(r"%(?:(\d+)\$)?[A-Za-z]", PLACEHOLDER_RE.sub("", en_text)):
            issues.append(f"[{label}] suspicious invalid format specifier in: {text!r}")

    if not (text.startswith('"') and text.endswith('"')):
        if re.search(r"(?<!\\)'", text) or re.search(r'(?<!\\)"', text):
            issues.append(f"[{label}] unescaped quote in {text!r}")
        if text != text.strip():
            issues.append(f"[{label}] unquoted leading/trailing whitespace in {text!r}")
    else:
        if re.search(r'(?<!\\)"', text[1:-1]):
            issues.append(f"[{label}] unescaped inner double quote in {text!r}")

    if (r"\\'" in text and (en_text is None or r"\\'" not in en_text)) or (
        r'\\"' in text and (en_text is None or r'\\"' not in en_text)
    ):
        issues.append(f"[{label}] double-backslash quote artifact in {text!r}")

    if (text.startswith("@") or text.startswith("?")) and (
        en_text is None or not (en_text.startswith("@") or en_text.startswith("?"))
    ):
        issues.append(f"[{label}] unescaped leading @/? in {text!r}")

    return issues


def run_jvm_verifier(strings_xml: Path) -> tuple[bool, str]:
    java_src = PACK_ROOT / "scripts" / "VerifyFormatStrings.java"
    javac = shutil.which("javac")
    java = shutil.which("java")
    if not javac:
        for cand in sorted(Path(r"C:\Program Files\Java").glob("jdk*/bin/javac.exe")):
            javac = str(cand)
            java = str(cand.with_name("java.exe"))
            break
    if not javac or not java:
        return False, "javac/java not found in PATH"

    with tempfile.TemporaryDirectory() as td:
        c = subprocess.run(
            [javac, "-encoding", "UTF-8", "-d", td, str(java_src)],
            capture_output=True,
            text=True,
        )
        if c.returncode != 0:
            return False, f"javac failed: {c.stderr.strip()}"
        r = subprocess.run(
            [java, "-cp", td, "VerifyFormatStrings", str(strings_xml)],
            capture_output=True,
            text=True,
        )
        output = (r.stdout + "\n" + r.stderr).strip()
        return r.returncode == 0, output


def main():
    parser = argparse.ArgumentParser(description="Audit values-zh-rCN XML resources.")
    parser.add_argument(
        "--res-dir",
        type=Path,
        default=PACK_ROOT / "values-zh-rCN",
        help="Path to values-zh-rCN directory to audit (default: ./values-zh-rCN)",
    )
    parser.add_argument(
        "--atak-repo",
        type=Path,
        default=None,
        help="Optional path to upstream atak-civ checkout for 1:1 parity checks",
    )
    parser.add_argument(
        "--run-jvm",
        action="store_true",
        help="Also compile and run scripts/VerifyFormatStrings.java against strings.xml",
    )
    args = parser.parse_args()

    zh_str = args.res_dir / "strings.xml"
    zh_arr = args.res_dir / "arrays.xml"

    errors = []
    warnings = []

    if not zh_str.exists():
        errors.append(f"Required file missing: {zh_str}")
    if not zh_arr.exists():
        errors.append(f"Required file missing: {zh_arr}")
    if errors:
        for e in errors:
            print("  ERROR:", e)
        sys.exit(1)

    zh_root = ET.parse(zh_str).getroot()
    zh_all = [(e.attrib["name"], e.text or "") for e in zh_root.findall("string")]

    key_counts = Counter(k for k, _ in zh_all)
    dups = [k for k, c in key_counts.items() if c > 1]
    if dups:
        errors.append(f"Duplicate keys in strings.xml: {dups[:10]}")

    en_map = None
    if args.atak_repo is not None:
        en_str = args.atak_repo / "atak/ATAK/app/src/main/res/values/strings.xml"
        en_root = ET.parse(en_str).getroot()
        en_trans = [
            (e.attrib["name"], e.text or "")
            for e in en_root.findall("string")
            if e.attrib.get("translatable", "true").lower() != "false"
        ]
        en_map = dict(en_trans)
        if len(en_trans) != len(zh_all):
            errors.append(f"Count mismatch: en_trans={len(en_trans)} vs zh={len(zh_all)}")
        if [k for k, _ in en_trans] != [k for k, _ in zh_all]:
            errors.append("Key list or order does not match upstream values/strings.xml")

    trad_hits = []
    tw_hits = []
    en_to_zh_variants = defaultdict(set)

    for k, zh in zh_all:
        en = en_map.get(k) if en_map is not None else None
        errors.extend(check_android_xml_escaping(k, zh, en))

        if k in PROTECTED_MACHINE_VALUE_KEYS and en is not None and zh != en:
            errors.append(
                f"[{k}] protected machine-value key must equal upstream EN ({en!r}), got {zh!r}"
            )

        bad_trad = find_non_gb2312_cjk(zh)
        if bad_trad:
            trad_hits.append((k, bad_trad, zh))

        for tw_w, sc_w in TW_IDIOMS:
            if tw_w in zh:
                tw_hits.append((k, tw_w, sc_w, zh))

        if en is not None and en.strip() in CORE_CONSISTENCY_TERMS:
            en_to_zh_variants[en.strip()].add(zh.strip())

    if trad_hits:
        errors.append(f"{len(trad_hits)} Traditional/non-GB2312 hits: {trad_hits[:10]}")
    if tw_hits:
        warnings.append(f"{len(tw_hits)} Taiwan idiom hits: {tw_hits[:10]}")

    for en_term, variants in sorted(en_to_zh_variants.items()):
        if len(variants) > 1:
            warnings.append(f"Core term '{en_term}' has multiple translations: {sorted(variants)}")

    # Strict arrays.xml audit
    zh_arr_root = ET.parse(zh_arr).getroot()
    zh_arr_elems = zh_arr_root.findall("string-array")
    zh_arr_names = [a.attrib["name"] for a in zh_arr_elems]

    arr_dups = [n for n, c in Counter(zh_arr_names).items() if c > 1]
    if arr_dups:
        errors.append(f"Duplicate arrays in arrays.xml: {arr_dups}")
    if zh_arr_names != SAFE_LITERAL_ARRAYS:
        errors.append(
            f"arrays.xml list mismatch: expected {SAFE_LITERAL_ARRAYS}, got {zh_arr_names}"
        )

    en_arr_map = None
    if args.atak_repo is not None:
        en_arr = args.atak_repo / "atak/ATAK/app/src/main/res/values/arrays.xml"
        en_arr_map = {
            a.attrib["name"]: [i.text or "" for i in a.findall("item")]
            for a in ET.parse(en_arr).getroot().findall("string-array")
        }

    for a in zh_arr_elems:
        name = a.attrib["name"]
        items = [i.text or "" for i in a.findall("item")]
        if name in UNSAFE_ARRAYS:
            errors.append(f"arrays.xml contains unsafe enum-parsed array '{name}'")
        for idx, item in enumerate(items):
            en_item = en_arr_map[name][idx] if (en_arr_map and name in en_arr_map and idx < len(en_arr_map[name])) else None
            errors.extend(check_android_xml_escaping(f"arrays:{name}[{idx}]", item, en_item))
            bt = find_non_gb2312_cjk(item)
            if bt:
                errors.append(f"arrays.xml [{name}[{idx}]] Traditional CJK {bt} in {item!r}")
            for tw_w, sc_w in TW_IDIOMS:
                if tw_w in item:
                    warnings.append(f"arrays.xml [{name}[{idx}]] Taiwan idiom '{tw_w}' (prefer '{sc_w}'): {item!r}")
        if en_arr_map is not None:
            if name not in en_arr_map:
                errors.append(f"arrays.xml unknown array: {name}")
            elif len(items) != len(en_arr_map[name]):
                errors.append(
                    f"arrays.xml length mismatch for {name}: zh={len(items)} vs en={len(en_arr_map[name])}"
                )

    print(f"Audited {zh_str}: {len(zh_all)} strings")
    print(f"Audited {zh_arr}: {len(zh_arr_elems)} arrays")

    if args.run_jvm:
        ok, out = run_jvm_verifier(zh_str)
        print(f"JVM check: {out}")
        if not ok:
            errors.append(f"JVM format verification failed: {out}")

    print(f"Errors: {len(errors)}, Warnings: {len(warnings)}")
    for e in errors:
        print("  ERROR:", e)
    for w in warnings:
        print("  WARN: ", w)

    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
