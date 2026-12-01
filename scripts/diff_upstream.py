#!/usr/bin/env python3
"""Compare a newer upstream atak-civ values/strings.xml against values-zh-rCN to extract incremental deltas."""

import argparse
import json
import xml.etree.ElementTree as ET
from pathlib import Path

PACK_ROOT = Path(__file__).resolve().parent.parent


def load_strings(xml_path: Path, only_translatable: bool = False) -> dict[str, str]:
    root = ET.parse(xml_path).getroot()
    out = {}
    for elem in root.findall("string"):
        if only_translatable and elem.attrib.get("translatable", "true").lower() == "false":
            continue
        out[elem.attrib["name"]] = elem.text or ""
    return out


def main():
    parser = argparse.ArgumentParser(
        description="Find added, removed, and changed strings when upgrading to a new atak-civ release."
    )
    parser.add_argument(
        "new_upstream_strings",
        type=Path,
        help="Path to the new upstream atak-civ values/strings.xml",
    )
    parser.add_argument(
        "--zh-strings",
        type=Path,
        default=PACK_ROOT / "values-zh-rCN/strings.xml",
        help="Path to current values-zh-rCN/strings.xml",
    )
    parser.add_argument(
        "--old-upstream-strings",
        type=Path,
        default=None,
        help="Optional previous upstream values/strings.xml to also detect modified English text",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=PACK_ROOT / "work/delta_todo.json",
        help="Output JSON file listing added, changed, and removed entries",
    )
    args = parser.parse_args()

    new_en = load_strings(args.new_upstream_strings, only_translatable=True)
    cur_zh = load_strings(args.zh_strings, only_translatable=False)

    added = [k for k in new_en if k not in cur_zh]
    removed = [k for k in cur_zh if k not in new_en]
    changed = []
    old_en = {}
    if args.old_upstream_strings is not None:
        old_en = load_strings(args.old_upstream_strings, only_translatable=True)
        changed = [
            k for k in new_en if k in old_en and k in cur_zh and new_en[k] != old_en[k]
        ]

    print(f"New upstream translatable strings: {len(new_en)}")
    print(f"Current zh-rCN strings:           {len(cur_zh)}")
    print(f"Added (missing in zh-rCN):        {len(added)}")
    print(f"Removed (obsolete in zh-rCN):     {len(removed)}")
    if args.old_upstream_strings is not None:
        print(f"Changed English source:           {len(changed)}")

    todo = []
    for k in added:
        todo.append({"key": k, "status": "added", "en": new_en[k]})
    for k in changed:
        todo.append(
            {
                "key": k,
                "status": "changed",
                "old_en": old_en[k],
                "en": new_en[k],
                "old_zh": cur_zh[k],
            }
        )
    for k in removed:
        todo.append({"key": k, "status": "removed", "old_zh": cur_zh[k]})

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(todo, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(todo)} delta items to {args.out}")


if __name__ == "__main__":
    main()
