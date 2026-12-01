#!/usr/bin/env python3
"""Strict validator for translated ATAK-CIV zh-rCN JSON chunks."""

import json
import re
import sys
from collections import Counter
from pathlib import Path

# Full Java Formatter spec pattern including relative indexing (%<s) and date/time (%tY)
PLACEHOLDER_RE = re.compile(
    r"%(?:(\d+)\$)?(<)?([-#+ 0,(]*)(\d*)(?:\.(\d+))?([tT][A-Za-z]|[bBhHsScCdoxXeEfgGaA%n])"
)

# Keys whose persisted/identifier values are compared against English strings in ATAK Java/XML
# and must stay as upstream English strings in a pure-resource localization pack.
PROTECTED_MACHINE_VALUE_KEYS = {
    "voip_assignment_disabled",
    "voip_assignment_manual_entry",
    "voip_assignment_ip",
    "voip_assignment_ip_callsign",
    "preferences_text102",
    "selected_actionbar_icon_color",
    "selected_actionbar_background_color",
    "default_actionbar_colors",
}

# Rare valid Mainland Simplified chars not in GB2312
SC_GB2312_ALLOWLIST = set("啰嗯哒喔呃")

# Taiwan/HK idioms written in Simplified chars that should usually be Mainland idioms
TW_IDIOMS = [
    ("图示", "图标"),
    ("伺服器", "服务器"),
    ("档案", "文件"),
    ("资料夹", "文件夹"),
    ("资讯", "信息"),
    ("软体", "软件"),
    ("硬体", "硬件"),
    ("预设", "默认"),
    ("视讯", "视频"),
    ("音讯", "音频"),
    ("讯息", "消息"),
    ("网路", "网络"),
    ("汇入", "导入"),
    ("汇出", "导出"),
    ("萤幕", "屏幕"),
    ("记忆体", "内存"),
    ("蓝芽", "蓝牙"),
    ("选单", "菜单"),
    ("外挂", "插件"),
    ("对话方块", "对话框"),
    ("重新命名", "重命名"),
    ("行动装置", "移动设备"),
    ("侦测", "检测"),
    ("连结", "连接/链接"),
]


def extract_placeholders(text: str):
    return [m.group(0) for m in PLACEHOLDER_RE.finditer(text)]


def find_non_gb2312_cjk(text: str):
    bad = []
    for c in text:
        if "\u4e00" <= c <= "\u9fff" and c not in SC_GB2312_ALLOWLIST:
            try:
                c.encode("gb2312")
            except UnicodeEncodeError:
                bad.append(c)
    return sorted(set(bad))


def validate_chunk(in_path: Path, out_path: Path):
    src_items = json.loads(in_path.read_text(encoding="utf-8"))
    if not out_path.exists():
        return [f"Missing output file: {out_path}"], []

    try:
        dst_map = json.loads(out_path.read_text(encoding="utf-8"))
    except Exception as e:
        return [f"Invalid JSON in {out_path}: {e}"], []

    if not isinstance(dst_map, dict):
        return ["Output must be a JSON object mapping key -> zh-rCN string"], []

    errors = []
    warnings = []

    src_keys = [x["key"] for x in src_items]
    src_set = set(src_keys)
    dst_set = set(dst_map.keys())

    missing = src_set - dst_set
    extra = dst_set - src_set
    if missing:
        errors.append(f"Missing {len(missing)} keys, e.g.: {sorted(missing)[:10]}")
    if extra:
        errors.append(f"Extra {len(extra)} unknown keys, e.g.: {sorted(extra)[:10]}")

    for item in src_items:
        k = item["key"]
        en = item["en"]
        if k not in dst_map:
            continue
        zh = dst_map[k]
        if not isinstance(zh, str):
            errors.append(f"[{k}] value is not a string: {type(zh)}")
            continue

        if en.strip() and not zh.strip():
            errors.append(f"[{k}] empty translation for non-empty source: {en!r}")
            continue

        if k in PROTECTED_MACHINE_VALUE_KEYS:
            if zh != en:
                errors.append(
                    f"[{k}] protected machine-value key must stay identical to upstream EN ({en!r}), got {zh!r}"
                )
            continue

        en_ph = Counter(extract_placeholders(en))
        zh_ph = Counter(extract_placeholders(zh))
        if en_ph != zh_ph:
            errors.append(
                f"[{k}] placeholder mismatch: en={dict(en_ph)} vs zh={dict(zh_ph)} | en={en!r} | zh={zh!r}"
            )

        if en.startswith('"') and en.endswith('"') and len(en) >= 2:
            inner = en[1:-1]
            if inner != inner.strip() and not (
                zh.startswith('"') and zh.endswith('"') and len(zh) >= 2
            ):
                warnings.append(
                    f"[{k}] source wrapped in quotes for spaces ({en!r}), translation is ({zh!r})"
                )

        if ("<" in zh or ">" in zh) and not ("<" in en or ">" in en):
            errors.append(f"[{k}] unexpected raw angle bracket in translation: {zh!r}")

        bad_trad = find_non_gb2312_cjk(zh)
        if bad_trad:
            errors.append(
                f"[{k}] contains Traditional/non-GB2312 CJK char(s) {bad_trad}: {zh!r}"
            )

        for tw_w, sc_w in TW_IDIOMS:
            if tw_w in zh:
                warnings.append(f"[{k}] Taiwan idiom '{tw_w}' (prefer '{sc_w}'): {zh!r}")

        if (
            not re.search(r"[\u4e00-\u9fff]", zh)
            and len(re.findall(r"[A-Za-z]{2,}", en)) >= 3
            and not re.match(r"^https?://", en.strip())
        ):
            warnings.append(f"[{k}] possibly untranslated English: en={en!r} -> zh={zh!r}")

    return errors, warnings


def main():
    if len(sys.argv) < 3:
        print("Usage: validate_chunk.py <input_chunk.json> <translated_chunk.json>")
        sys.exit(2)
    in_p = Path(sys.argv[1])
    out_p = Path(sys.argv[2])
    errors, warnings = validate_chunk(in_p, out_p)
    print(f"Validated {out_p.name}: {len(errors)} errors, {len(warnings)} warnings")
    for e in errors[:40]:
        print("  ERROR:", e)
    if len(errors) > 40:
        print(f"  ... and {len(errors) - 40} more errors")
    for w in warnings[:20]:
        print("  WARN: ", w)
    if len(warnings) > 20:
        print(f"  ... and {len(warnings) - 20} more warnings")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
