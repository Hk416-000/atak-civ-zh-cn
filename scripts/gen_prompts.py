#!/usr/bin/env python3
"""Generate per-chunk instruction prompts for Codex (gpt-6.2-astra, high)."""

import json
from pathlib import Path

PACK_ROOT = Path(__file__).resolve().parent.parent
PROMPTS_DIR = PACK_ROOT / "work" / "prompts"


def main():
    PROMPTS_DIR.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((PACK_ROOT / "work/manifest.json").read_text(encoding="utf-8"))

    for i, ch in enumerate(manifest["chunks"]):
        cid = ch["id"]
        in_rel = f"work/chunks/{cid}.json"
        out_rel = f"work/translated/{cid}.json"
        extra_arrays = ""
        if i == len(manifest["chunks"]) - 1:
            extra_arrays = """
### 附加任务（同时完成）：
- 同时翻译 `work/chunks/arrays.json`（仅 12 个安全 UI 下拉选项数组）并输出到 `work/translated/arrays.json`。
- 输出格式与输入保持一致：JSON 数组，每个对象包含 `"name"` 和 `"items"`（长度必须与输入完全一致，且遵守 `GLOSSARY.md` 术语规范，不保留任何繁体字或台湾用词）。
"""

        prompt = f"""你是专业的 Android / GIS 测绘与战术态势感知（ATAK-CIV 5.5.1.10）简体中文本地化工程师。

### 任务目标
将 `{in_rel}` 中的全部 **{ch['count']} 条**字符串高质量地翻译为中国大陆规范简体中文（`zh-rCN`），并将结果保存为 UTF-8 JSON 文件 `{out_rel}`。

### 必读规范
1. 先完整阅读 `GLOSSARY.md`，严格遵守其中所有术语、保留英文缩写及大陆简体用词规范。
2. 输入文件 `{in_rel}` 中每条包含 `key`、`section`（模块分组）、`en`（权威英文原文），部分条目附有 `placeholders`（必须严格保留的格式化占位符）和 `tw_ref`（官方繁体中文仅供参考）。
   - **严禁直接机械简繁转换或照搬 `tw_ref`**：必须以 `en` 为准、参考 `tw_ref` 理解语境，按中国大陆测绘/应急/战术及 Android UI 习惯地道翻译。
   - **严禁遗留繁体字或台湾用词**。
   - **保护机读键值**：`validate_chunk.py` 中列出的 `PROTECTED_MACHINE_VALUE_KEYS` 必须保持上游英文原值。
3. **格式与占位符铁律**：
   - 所有 `%s`、`%d`、`%f`、`%1$s`、`%2$d`、`%.2f`、`%%` 等占位符的数量、索引、类型必须与 `en` **100% 严格一致**。
   - 保留 `en` 中的转义换行符（`\\n`）与首尾用于保留空格的双引号包裹。
   - 严禁编造或修改 `key`，不得漏掉或增加条目。
4. **输出格式**：
   - `{out_rel}` 必须是标准 UTF-8 编码的 JSON 对象：`{{"<key>": "<简体中文译文>", ...}}`（保持输入顺序，`ensure_ascii=False, indent=2`）。
{extra_arrays}
### 完成后必须执行自检
```bash
python scripts/validate_chunk.py {in_rel} {out_rel}
```
要求 **0 errors**，并复核清理所有可修正的 `WARN`。
"""
        (PROMPTS_DIR / f"{cid}.md").write_text(prompt, encoding="utf-8")
    print(f"Generated {len(manifest['chunks'])} prompts in {PROMPTS_DIR}")


if __name__ == "__main__":
    main()
