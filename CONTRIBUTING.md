# 贡献指南（Contributing）

感谢你参与 **ATAK-CIV 简体中文（`zh-rCN`）** 开源本地化项目！为了保持译文专业度与 Android 构建零报错，提交 PR 前请遵循以下规范。

## 1. 术语与语言规范

- 修改或新增译文前，请先阅读 [GLOSSARY.md](GLOSSARY.md)。
- 坚持**中国大陆测绘、应急与 Android 界面用词习惯**（例如：图标、服务器、文件、文件夹、信息、默认、视频、音频、消息、网络、导入/导出、重命名、确定），禁止直接照搬港台译法。
- 保留国际通用缩写（`MGRS`、`UTM`、`CoT`、`DTED`、`KML/KMZ`、`HAE/MSL/AGL`、`TAK`、`9-Line`、`CAS`、`CFF` 等）。

## 2. 修改流程

1. 本仓库以 [values-zh-rCN/strings.xml](values-zh-rCN/strings.xml) 和 [values-zh-rCN/arrays.xml](values-zh-rCN/arrays.xml) 为**唯一权威来源**，提交 PR 时请直接编辑这两个文件。
2. 切勿翻译 `scripts/validate_chunk.py` 中列出的 `PROTECTED_MACHINE_VALUE_KEYS`（VoIP 持久化选项、`preferences_text102` 及自定义操作栏 `android:key`），也切勿在 `arrays.xml` 中添加 `geofence_triggers` 或 `geofence_tracked_types`（上游 `GeoFenceReceiver.java` 通过英文枚举名 `Enum.valueOf()` 解析选中项）。
3. 提交前务必在本地运行质检脚本：
   ```bash
   python scripts/qa_audit.py --res-dir values-zh-rCN --run-jvm
   ```
   若本地同时克隆了官方 `atak-civ` 仓库，建议补充上游 1:1 对齐校验：
   ```bash
   python scripts/qa_audit.py --res-dir values-zh-rCN --atak-repo /path/to/atak-civ --run-jvm
   ```
   确认输出为 **0 errors / 0 warnings** 且 **JVM `String.format()` 全部通过**。

## 3. 跟进上游新版本（例如 5.5.2 / 5.6）

当官方 [TAK-Product-Center/atak-civ](https://github.com/TAK-Product-Center/atak-civ) 发布新版本时，可运行增量提取工具：

```bash
python scripts/diff_upstream.py /path/to/new/atak-civ/atak/ATAK/app/src/main/res/values/strings.xml \
  --old-upstream-strings /path/to/old/strings.xml \
  --out work/delta_todo.json
```

该脚本会自动列出新增、废弃和英文原文有变更的词条，方便团队快速完成增量汉化。

## 4. 开源协议

提交的所有贡献均默认以 **GNU General Public License v3.0 (GPLv3)** 协议开源，与上游 `TAK-Product-Center/atak-civ` 保持一致。
