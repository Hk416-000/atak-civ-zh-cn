# ATAK-CIV 简体中文汉化包（`values-zh-rCN`）

[![ATAK-CIV](https://img.shields.io/badge/ATAK--CIV-5.5.1.x%20%7C%205.6.0.12-blue)](https://github.com/TAK-Product-Center/atak-civ)
[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-orange.svg)](LICENSE)

面向官方开源仓库 [TAK-Product-Center/atak-civ](https://github.com/TAK-Product-Center/atak-civ) 的**全量简体中文（中国大陆）本地化资源包**、可选设置页补丁、5 KB 一键导入高速地图包与自动化质检工具链。同时支持 **`5.5.1.8` / `5.5.1.10`** 与最新 **`5.6.0.12`**。

> **English Summary**: Complete Simplified Chinese (`values-zh-rCN`) localization pack for [TAK-Product-Center/atak-civ](https://github.com/TAK-Product-Center/atak-civ) `5.5.1.x` (5,819 strings) & `5.6.0.12` (5,899 strings) + 12 source-verified safe UI `string-array`s + 5 KB one-click map pack, released under **GPLv3**.

---

## 实机中文界面与等高线效果预览

### 1. CyclOSM 精细等高线户外图 + 内置高速地图源面板
![ATAK 5.6.0.12 CyclOSM 精细等高线户外图与中文地图面板](docs/screenshots/01_cyclosm_contour.png)

### 2. 高清卫星路网 + 全简体中文工具菜单
![ATAK 5.6.0.12 高清卫星路网与简体中文工具九宫格](docs/screenshots/02_tools_grid.png)

### 3. Bing 微软无偏移高清卫星与中文地名
![ATAK 5.6.0.12 Bing 微软高清卫星与中文地名](docs/screenshots/03_satellite_china.png)

---

## 直接下载成品 APK（普通用户看这里）

请在右侧 **[Releases](../../releases)** 页面直接下载最新成品安装包（免编译、开箱即用）：
1. **`ATAK-CIV-5.6.0.12-zh-rCN-signed.apk`**（约 103.5 MB，无红色 `DEVELOPER BUILD` 水印，含全部 5,907 条简体中文 + 12 组菜单）；
2. **`ATAK-中文高速地图包.zip`**（仅 5 KB，含 10 套高速卫星/等高线地图源，在 ATAK 中点 **导入管理器 → 本机 SD 卡** 选中导入即可）。

> **安装提醒**：如手机已安装官方原版 ATAK，因重签名包签名不同需先卸载旧版（卸载前请备份 `/sdcard/atak` 内重要数据）；手机系统语言为简体中文即可自动生效（请勿在设置中开启“强制英文”）。

---

## 核心特性

- **100% 主程序可翻译字符串覆盖**：
  - `5.5.1.8` / `5.5.1.10`：[values-zh-rCN/strings.xml](values-zh-rCN/strings.xml)（**5,819 / 5,819** 条可翻译字符串）
  - `5.6.0.12`：[values-zh-rCN-5.6/strings.xml](values-zh-rCN-5.6/strings.xml)（**5,899** 条 ATAK 主程序字符串，完整同步 5.6 新增词条与 `GPS → GNSS` 更新）
- **源码级安全保护（避免运行期/切语言 Bug）**：
  - **机读持久化键值保护**：`voip_assignment_disabled` / `voip_assignment_manual_entry` / `voip_assignment_ip` / `voip_assignment_ip_callsign`（VoIP 持久化选项）、`preferences_text102`（位置上报策略默认值 `Dynamic`）及 `custom_actionbar_preferences.xml` 的 3 个 `android:key` 标识符，均保持上游英文原值并在 `qa_audit.py` 中强制防回退。
  - **安全 `arrays.xml` 白名单**：包含 **12 组、39 项**经 Java 源码核实的 UI 选项数组（其中 11 组被当前设置页/极坐标面板直接引用，`polar_action` 为上游预留未直接引用项）。刻意排除 `geofence_triggers` / `geofence_tracked_types`（上游 `GeoFenceReceiver.java` 通过 `Enum.valueOf()` 解析选中项，翻译会导致解析失败并回退默认值）。
- **5 KB 一键导入高速地图包**：[optional-patches/ATAK-中文高速地图包.zip](optional-patches/ATAK-中文高速地图包.zip) 内含标准 ATAK v2 `MANIFEST/manifest.xml` 与 10 套公开瓦片图源（Bing 微软无偏移中文卫星/纯卫星、OpenTopoMap / CyclOSM 精细等高线、ArcGIS 世界地形/卫星、谷歌中文地形/卫星、高德 15ms 国内极速图——其中高德源已标注 GCJ-02 偏移提示）。在线瓦片来自各第三方公开服务，支持在 ATAK 中直接框选区域离线缓存。
- **可选设置页硬编码补丁**：针对上游 `res/xml/*.xml` 中 30 处硬编码英文设置项标题/简介，提供原子化、可逆补丁 [optional-patches/res-xml-hardcoded/](optional-patches/res-xml-hardcoded/)。
- **专业测绘/应急/战术术语统一**：详见 [GLOSSARY.md](GLOSSARY.md)（如 `Contour Interval → 等高距`、`Major/Minor Lines → 计曲线/首曲线`、`Resection → 后方交会`、`Elevation Profile → 高程剖面图`、`Viewshed → 视域分析`、`Bloodhound → 追踪导引`、`Range & Bearing → 测距测向`；保留 `MGRS`、`UTM`、`CoT`、`DTED`、`HAE/MSL/AGL`、`TAK`、`GNSS` 等国际标准缩写）。
- **自动化质检与 CI**：[.github/workflows/qa.yml](.github/workflows/qa.yml) 自动执行上游 1:1 键对齐、GB2312 繁体漏网检测、港台用语扫描、Android XML 转义规则、**JVM `String.format(Locale.SIMPLIFIED_CHINESE, ...)` 实测（5.5: 290/290，5.6: 295/295 全部通过）** 与真实 Android `aapt2 compile`。

---

## 目录结构

```text
atak-civ-zh-cn/
├── .github/workflows/
│   └── qa.yml                            # GitHub Actions 质检（上游对齐 + JVM 实测 + aapt2 compile）
├── values-zh-rCN/                        # ATAK-CIV 5.5.1.8 / 5.5.1.10 简体中文资源
│   ├── strings.xml                       # 5,819 条主程序简体中文字符串
│   └── arrays.xml                        # 12 组（39 项）安全 UI 数组
├── values-zh-rCN-5.6/                    # ATAK-CIV 5.6.0.12 简体中文资源
│   ├── strings.xml                       # 5,899 条主程序简体中文字符串
│   └── arrays.xml                        # 12 组（39 项）安全 UI 数组
├── optional-patches/
│   ├── ATAK-中文高速地图包.zip            # 5 KB 一键导入 10 套高速卫星/等高线地图包
│   └── res-xml-hardcoded/                # 可选、原子化、可逆的 30 处 res/xml 硬编码英文补丁
│       ├── patch_map.json
│       └── apply_xml_patch.py
├── scripts/
│   ├── apply_patch.py                    # 一键原子安装 values-zh-rCN 到本地 atak-civ
│   ├── diff_upstream.py                  # 上游升级时提取新增/变更/移除词条
│   ├── qa_audit.py                       # 全量 XML 审计、术语一致性与 CI 入口
│   ├── VerifyFormatStrings.java          # JVM String.format() 运行时占位符验证器
│   ├── extract_chunks.py                 # 大版本重译分片提取工具
│   ├── validate_chunk.py                 # 分片质量校验工具
│   ├── build_xml.py                      # 分片总装工具
│   └── gen_prompts.py                    # 批量翻译提示词生成工具
├── GLOSSARY.md                           # 简体中文测绘与战术术语规范表
├── CONTRIBUTING.md                       # 贡献与上游升级指南
├── LICENSE                               # GNU GPLv3（与上游 atak-civ 保持一致）
└── README.md
```

---

## 开发者编译指南

### 1. 应用主汉化包到官方 `atak-civ` 源码（零侵入）

```bash
git clone --depth 1 --branch 5.5.1.10 https://github.com/TAK-Product-Center/atak-civ.git
python scripts/apply_patch.py /path/to/atak-civ
```

### 2. （可选）应用 `res/xml` 硬编码设置页补丁

```bash
python optional-patches/res-xml-hardcoded/apply_xml_patch.py /path/to/atak-civ
# 如需安全还原：
python optional-patches/res-xml-hardcoded/apply_xml_patch.py /path/to/atak-civ --revert
```

### 3. 本地运行全量质检

```bash
python scripts/qa_audit.py --res-dir values-zh-rCN --atak-repo /path/to/atak-civ --run-jvm
python scripts/qa_audit.py --res-dir values-zh-rCN-5.6 --run-jvm
```

---

## 已知上游国际化限制（纯资源包边界）

以下为上游 `atak-civ` Java/XML 代码本身存在的国际化缺陷（同样影响官方自带的德语、日语、韩语、繁体中文等语言包），纯 `values-zh-rCN` 资源包无法在不改动上游代码的前提下彻底消除：

1. **应用领域与影像页签**（`unit_display_preferences.xml` + `UnitDisplayPreferenceFragment.java`）：上游用可翻译的 `@string/ground`、`@string/maps`、`@string/imagery` 作为配置比对值，从航空切回地面时页签自动联动可能需手动刷新。
2. **KML 导出默认模式**（`route_preferences.xml`）：上游将 `android:defaultValue` 绑定到了可翻译的 `@string/both`；运行期 Java 会捕获枚举解析异常并回退为 `Both`，实际导出行为仍为“两者”。
3. **联系人小队恢复分支**（`ContactListAdapter.java`）：个别非 `Contact` 对象的恢复分支拿显示名 `squad_names` 匹配英文小队 UID。

---

## 开源协议

本项目遵循与上游 [TAK-Product-Center/atak-civ](https://github.com/TAK-Product-Center/atak-civ) 一致的 **GNU General Public License v3.0 (GPLv3)** 协议发布，详见 [LICENSE](LICENSE)。欢迎在遵守 [CONTRIBUTING.md](CONTRIBUTING.md) 的前提下提交 Issue 与 Pull Request。
