# Consulting Slide & Blueprint Engine (`consulting-slide-engine`)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776ab.svg)](https://www.python.org/)
[![Native Editable](https://img.shields.io/badge/Output-Native_Editable_PPTX_%2F_DOCX-0f766e.svg)](#architecture--pipeline)

**A deterministic pipeline for turning structured business analysis into 100% native-editable consulting slides, blueprints, and data charts—with automated layout and editability gates.**  
**面向企业架构与管理咨询场景的结构化演示稿与蓝图编译引擎：拒绝“整页死图”，输出 100% 原生可编辑的 PPTX / Word / 图表，并内置版式与可编辑性门禁。**

---

## Core Design Philosophy / 核心设计理念

1. **Native Editable First (原生可编辑优先)**  
   AI-generated full-bleed slide images look flashy in demos but are unusable in real enterprise delivery where stakeholders revise numbers and wording at 11 PM. Every shape, connector, table, and chart compiled by this engine remains natively editable in PowerPoint / Word.
2. **Source Traceability & Fact States (来源可追溯与待确认显式化)**  
   Every claim, KPI, and process step preserves its source reference or explicit `[TBD]` state across storyline planning, copy-fitting, and final rendering—preventing silent fabrication during slide polishing.
3. **Neutral Open-Source Visual Theme (中立开源极简主题)**  
   Ships with a clean, vendor-neutral *Clean Slate* typography and color token specification—free from any proprietary consulting-firm templates or brand assets.

---

## Architecture & Pipeline / 模块流水线（逐步开源中）

```text
Raw Notes / CSV Data
   │
   ▼
[1. Storyline Planner]       -> Traceable slide-by-slide thesis, evidence & structure JSON
   │
   ▼
[2. Design Brief & Copy-Fit] -> Slot capacity fitting, relationship mapping & orphan-word control
   │
   ▼
[3. Native Deck Compiler]    -> Controlled HTML/JSON spec -> Native editable PPTX & data charts
   │
   ▼
[4. Editability & Visual Gate] -> Before/after native-object diff, boundary overflow & chart audit
```

### Planned Modules / 开源路线图

- `01-storyline-planner`: Source-backed slide decomposition (`storyboard.json` + bilingual outline).
- `02-copy-fit-and-brief`: Visual component selection and text-slot fitting without dropping caveats.
- `03-native-pptx-compiler`: Deterministic compilation of cards, swimlanes, waterfalls, Pareto, and comparison charts into native Office Open XML objects.
- `04-editability-gate`: Automated regression audit comparing two `.pptx` revisions to detect accidental rasterization, lost connectors, or reduced editable text objects.

---

## License & Disclaimer / 许可与声明

Released under the [MIT License](./LICENSE). Built with vendor-neutral styling tokens and synthetic business datasets for open-source community use.
