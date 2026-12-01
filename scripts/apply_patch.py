#!/usr/bin/env python3
"""Apply the ATAK-CIV Simplified Chinese (zh-rCN) localization resources to an atak-civ checkout."""

import argparse
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

PACK_ROOT = Path(__file__).resolve().parent.parent
SRC_RES_DIR = PACK_ROOT / "values-zh-rCN"
REQUIRED_FILES = ("strings.xml", "arrays.xml")


def main():
    parser = argparse.ArgumentParser(
        description="Install values-zh-rCN into a local TAK-Product-Center/atak-civ repository."
    )
    parser.add_argument(
        "atak_civ_dir",
        type=Path,
        help="Path to the root of your cloned atak-civ repository",
    )
    args = parser.parse_args()

    # Pre-validate both source files exist and parse cleanly before touching target directory
    payloads: dict[str, bytes] = {}
    for fn in REQUIRED_FILES:
        src = SRC_RES_DIR / fn
        if not src.is_file():
            print(f"ERROR: Missing required source file: {src}", file=sys.stderr)
            sys.exit(1)
        raw = src.read_bytes()
        try:
            ET.fromstring(raw.decode("utf-8"))
        except Exception as exc:
            print(f"ERROR: Invalid XML in {src}: {exc}", file=sys.stderr)
            sys.exit(1)
        payloads[fn] = raw

    res_parent = args.atak_civ_dir / "atak" / "ATAK" / "app" / "src" / "main" / "res"
    if not res_parent.is_dir():
        print(f"ERROR: Could not find ATAK res directory at: {res_parent}", file=sys.stderr)
        sys.exit(1)

    dst_dir = res_parent / "values-zh-rCN"
    dst_dir.mkdir(parents=True, exist_ok=True)

    # Atomic staged write into dst_dir
    staged: list[tuple[Path, Path]] = []
    try:
        for fn, raw in payloads.items():
            with tempfile.NamedTemporaryFile(dir=dst_dir, prefix=f".{fn}.", delete=False) as tf:
                tf.write(raw)
                tmp_path = Path(tf.name)
            staged.append((tmp_path, dst_dir / fn))
        for tmp_path, dst_path in staged:
            existed = dst_path.exists()
            tmp_path.replace(dst_path)
            action = "Updated" if existed else "Installed"
            print(f"{action} {dst_path}")
    except Exception:
        for tmp_path, _ in staged:
            if tmp_path.exists():
                tmp_path.unlink(missing_ok=True)
        raise

    print("Done! Rebuild ATAK-CIV with Gradle / Android Studio to include zh-rCN.")


if __name__ == "__main__":
    main()
