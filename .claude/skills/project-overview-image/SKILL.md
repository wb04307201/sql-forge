---
name: project-overview-image
description: 基于项目代码 + README + CLAUDE.md 生成中英文 2 张 sql-forge 项目概览图。确定性渲染管线(2026-10-12 沿用 spring-ai-loom-agent 模式):generate.py 的 DATA/LABELS/COPY 是布局+文案单一真源,渲染自包含 HTML/CSS 后经 Playwright 截图为 docs/sqlforge-project-{en,cn}.png。文字/计数由 DOM 构造,不可能出现文生图的重复卡/漏卡/跳号缺陷,且数字(Spring Boot 4.1.1/JDK 25/MCP 工具数)永远与代码同步。
---

# sql-forge project-overview-image

生成/刷新中英文 2 张项目概览图(PNG),覆盖 `docs/sqlforge-project-en.png` 和 `docs/sqlforge-project-cn.png`。

## 管线(确定性,非文生图)

```
DATA(结构) + LABELS(卡片级文案) + COPY(版式文案)   ← 布局单一真源(generate.py)
  → 自包含 HTML/CSS(深色 + 霓虹青唯一强调色,延续 sql-forge 蓝色品牌)
  → Playwright 截图 1600×840 CSS px @2x = 3200×1680 PNG
  → check.py 静态校验(结构自洽 / 分类不重不漏 / 双语 parity / MCP 工具数 / 产物尺寸)
```

**为什么不再用文生图**:现有 `sqlforge-project-{en,cn}.png` 即文生图产物,
已与项目现状脱节(写的是 Spring Boot 3 / Java 17+,实际已是 Spring Boot 4.1.1 / JDK 25)。
信息密集海报(6 能力 + 6 模块 + 8 技术 + 双语)在文生图下随机缺陷压不住 —— 本管线
文字/编号/计数由 DOM 构造,**不可能**重复或漏卡,统计胶囊数字由 `len(PILLARS)`/`len(MODULES)`
自动计算,双语共用同一模板。

## 流程

1. **对齐项目现状**(改 `generate.py` 的 DATA/LABELS/COPY,不要手改 PNG):
   - `PILLARS`:6 张能力卡(JSON CRUD / Entity / SQL Template / Calcite / Amis / MCP AI)
   - `MODULES`:6 个有代码模块(core / record / entity / template / web-autoconfigure / mcp)
   - `TECH`:8 个技术芯片(JDK 25 / Spring Boot 4.1.1 / Spring AI 2.0.1 / Jackson 3 / Calcite 1.42 / JSqlParser 5.4 / Jakarta EE 11 / Playwright 1.63)
   - `UNIVERSAL_IDS` / `RBAC_IDS`:能力分类,与 `AuthFilter` 行为对齐
   - **不出现版本号/日期/年份**(海报职责是架构不是发布元数据)
2. `python scripts/generate.py` — 生成双图(需可用 Chromium)
3. `python scripts/check.py` — 校验,exit 0 才通过
4. 视觉复核(Read 两张 PNG):布局/留白/双语一致

## 依赖

- Python 3.x + `playwright`(`pip install playwright`)
- 可用 Chromium 三选一:
  - 系统 Chrome(`C:\Program Files\Google\Chrome\Application\chrome.exe`)
  - `PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH` 环境变量指向其它 Chromium
  - `playwright install chromium`(默认下载,但网络可能超时)

脚本内 `_find_chromium()` 自动按以上顺序探测。

## 使用方式

skill 触发(任意一种):
- "更新项目概览图"
- "刷新 README 顶部的 overview 图"
- "生成 docs/sqlforge-project-{en,cn}.png"

直接调用:
```bash
python .claude/skills/project-overview-image/scripts/generate.py
python .claude/skills/project-overview-image/scripts/check.py
```

## 文件结构

```
project-overview-image/
├── SKILL.md            # 本文件
├── scripts/
│   ├── generate.py     # DATA/LABELS/COPY + HTML/CSS + Playwright 截图
│   └── check.py        # 结构自洽 / 分类覆盖 / 双语 parity / 产物尺寸
└── README.md           # 用户文档
```

## 检查清单

- [ ] 中英双图都已生成且 3200×1680
- [ ] check.py 全过(行内无重复标签 / universal + RBAC 恰好覆盖全部 PILLARS / 计数与卡片数一致 / 双语键对齐)
- [ ] 6 PILLARS / 6 MODULES / 8 TECH 内容与 README、CLAUDE.md 现状一致
- [ ] MCP 工具数与 `mcp_tool_count()` 扫描结果一致(扫描 `sql-forge-mcp/src/main/java` 中所有 `@Tool` 注解)
- [ ] 无版本号/日期/年份(技术芯片除外,它们是项目规格说明)
- [ ] 视觉复核:留白均匀、双语风格一致
