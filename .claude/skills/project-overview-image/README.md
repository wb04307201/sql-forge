# sql-forge project-overview-image skill

> **确定性渲染**生成中英文 2 张 sql-forge 项目概览图,覆盖 `docs/sqlforge-project-{en,cn}.png`。
> 2026-10-12 沿用 spring-ai-loom-agent 模式:文生图管线已退役。

## 管线

```
generate.py 的 DATA(结构) + LABELS(卡片级文案) + COPY(版式文案)   ← 布局单一真源
  → 自包含 HTML/CSS(深色 + 霓虹青唯一强调色,延续 sql-forge 蓝色品牌)
  → Playwright 截图 1600×840 CSS px @2x = 3200×1680 PNG
  → check.py 静态校验
```

文生图管线退役原因:现有 `sqlforge-project-{en,cn}.png` 是文生图产物,与项目
现状脱节(显示 Spring Boot 3 / Java 17+,实际已是 4.1.1 / 25)。信息密集海报
(6 能力 + 6 模块 + 8 技术 + 双语)在文生图下随机缺陷压不住 —— 旧图实测章节
跳号、版本错乱。确定性渲染下标签/编号/计数来自代码列表与自动计算,**不可能**
错;双语共用同一模板;git 可 diff;无 API 依赖。

## 依赖

```bash
pip install playwright
```

Chromium 三选一(自动探测):
1. 系统 Chrome(Windows 默认 `C:\Program Files\Google\Chrome\Application\chrome.exe`)
2. `PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH` 环境变量
3. `playwright install chromium`

## 使用

```bash
# 生成双图(覆盖 docs/sqlforge-project-{en,cn}.png)
python .claude/skills/project-overview-image/scripts/generate.py

# 校验(结构自洽 / 分类覆盖 / 双语 parity / MCP 工具数 / 产物尺寸)
python .claude/skills/project-overview-image/scripts/check.py
```

## 改内容 = 改 generate.py,不要手改 PNG

| 想改什么 | 改哪里 |
|---|---|
| 增删能力卡 | `PILLARS`(分类自动跟随 universal/RBAC 计数) |
| 增删模块卡 | `MODULES` |
| 改技术芯片 | `TECH`(用于底部 chip 行) |
| 改能力分类 | `UNIVERSAL_IDS` / `RBAC_IDS`(`check.py` 校验不重叠不遗漏) |
| 改平台静默带 | `PLATFORM` + `LABELS` 中对应 id 的中英文 |
| 改 hero 标题/副标题/徽章 | `COPY[*].title` / `.claim` / `.badges` |
| 改 hero 右侧统计块 | `COPY[*].hr_cap` / `hr_r1` / `hr_r2` / `hr_r3`(由 `np/nu/nr/nm/nt` 自动计算) |
| 改任一双语卡片文案 | `LABELS["en"|"zh"]` |
| 改版式(标题/副标题/分组标签) | `COPY["en"|"zh"]` |
| 视觉 token(配色) | `BG / PANEL / PANEL2 / EDGE / INK / INK2 / RULE / ACCENT / MONO` |
| 尺寸 | `SIZE_W` / `SIZE_H`(默认 1600×840 @2x)|
| MCP 工具数 | **不手写** —— `_count_mcp_tools()` 自动扫描 `sql-forge-mcp/src/main/java` 中所有 `@Tool` 注解,扫不到返回 0,`check.py` 校验非零 |

## 视觉语言

- 深色底 `#0E1117` + 霓虹青 `#5EEAD4` 卡片强调色 + 白色主文字
- 浮起面板 `#161B24` + 描边 `#2A313D` + 微光晕(科技风)
- 紫色(`Calcite`)和黄色(MCP AI)是分类色,通过卡片背景色暗示
- 不出现版本号/日期/年份
- 模块卡用等宽字体(`ui-monospace`)显示包名风格

## 文件

```
project-overview-image/
├── SKILL.md        # skill 流程与检查清单
├── scripts/
│   ├── generate.py # DATA/LABELS/COPY + HTML/CSS + Playwright 截图
│   └── check.py    # 静态校验(exit 0 = 通过)
└── README.md       # 本文件
```

## 与 spring-ai-loom-agent skill 的差异

| 维度 | loom-agent | sql-forge |
|---|---|---|
| 核心卡数 | 7 (chat/knowledge/files/mcp/skill/canvas/rbac) | 6 (json_crud/entity/sql_template/calcite/amis/mcp) |
| 模块/工具区分 | 11 tools(11 张工具卡) | 6 modules(横向 mono 字体卡) |
| MCP 工具数显示 | 独立 MCP server 数量(54) | sql-forge-mcp 单 server 工具总数(扫描 @Tool) |
| 平台字段 | 6 字段纯文字 | 6 字段纯文字 |
| 颜色 | 同(`#0E1117` + `#5EEAD4`) | 同 |
| 产出命名 | `project-overview-{en,zh}.png` | `sqlforge-project-{en,cn}.png`(保留原文件名,README 引用无需改) |
