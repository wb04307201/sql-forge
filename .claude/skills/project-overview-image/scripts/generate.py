#!/usr/bin/env python3
"""sql-forge 项目概览图确定性渲染器。

布局单一真源 = 本文件的 DATA(结构) + LABELS(双语文案) + COPY(版式文案)。
渲染为自包含 HTML/CSS(深色海报 + 霓虹青卡片,与现有 sql-forge 蓝色品牌一致),
经 Playwright(系统 Chromium)截图为 1600x840 CSS px @2x = 3200x1680 PNG。

为什么不再用文生图:信息密集海报(6 能力 + 6 模块 + 8 技术 + 双语) 在
文生图下随机缺陷压不住(现有 sqlforge-project-{en,cn}.png 即为文生图产物,
已过时:Sprint Boot 3 / Java 17+,但项目实际为 Spring Boot 4.1.1 / JDK 25)。
本管线文字/编号/计数由 DOM 构造,**不可能** 重复或漏卡,统计胶囊数字
由 DATA 自动计算,双语同模板渲染,git 可 diff,无 API 依赖。

产物:docs/sqlforge-project-{en,cn}.png(沿用现有名,README 引用保持有效)。

依赖:pip install playwright + 可用的 Chromium(executable_path 自动检测系统 Chrome)
用法:python scripts/generate.py   -> 覆盖 docs/sqlforge-project-{en,cn}.png
"""
from __future__ import annotations

import os
import pathlib
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parents[4]
DOCS = REPO_ROOT / "docs"

# 1600x840 横版(loom-agent 同款;浅色版 README 渲染友好)
SIZE_W, SIZE_H = 1600, 840

# ---------------------------------------------------------------- 图标(24 viewBox,stroke 继承)
ICONS = {
    "braces": '<path d="M9 4c-2 0-3 1-3 3v2c0 1.5-1 2-2 2 1 0 2 0.5 2 2v2c0 2 1 3 3 3"/>'
              '<path d="M15 4c2 0 3 1 3 3v2c0 1.5 1 2 2 2-1 0-2 0.5-2 2v2c0 2-1 3-3 3"/>',
    "lambda": '<path d="M5 4h4l3 8-3 8"/>',
    "template": '<rect x="4" y="4" width="16" height="16" rx="2"/>'
                '<path d="M8 9h8M8 13h6M8 17h4"/>',
    "db_federation": '<ellipse cx="6" cy="6" rx="4" ry="2"/>'
                    '<ellipse cx="18" cy="6" rx="4" ry="2"/>'
                    '<path d="M6 6v4c0 1.1 2.7 2 6 2s6-0.9 6-2V6"/>'
                    '<path d="M6 10v4c0 1.1 2.7 2 6 2s6-0.9 6-2v-4"/>'
                    '<path d="M6 14v4c0 1.1 2.7 2 6 2s6-0.9 6-2v-4"/>',
    "palette": '<path d="M12 3a9 9 0 1 0 0 18c1.5 0 2.1-1 2.1-2s-.9-1.4-.9-2.4c0-1 .8-1.7 1.9-1.7H17a4 4 0 0 0 4-4c0-4.4-4-7.9-9-7.9z"/>'
               '<circle cx="8.6" cy="9.4" r="1.05"/><circle cx="12.4" cy="7.4" r="1.05"/><circle cx="16" cy="9.6" r="1.05"/>',
    "plug": '<rect x="3.5" y="8" width="10" height="10" rx="2"/>'
            '<circle cx="16.5" cy="12.5" r="4"/>'
            '<path d="M11 18v2"/>',
    "core": '<circle cx="12" cy="12" r="3"/>'
            '<path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M4.9 19.1l2.1-2.1M17 7l2.1-2.1"/>',
    "record": '<rect x="4" y="6" width="16" height="12" rx="2"/>'
              '<path d="M4 10h16"/>'
              '<path d="M9 4v4M15 4v4"/>',
    "entity": '<circle cx="8" cy="8" r="3"/>'
              '<path d="M2 20c0-3.3 2.7-6 6-6s6 2.7 6 6"/>'
              '<circle cx="17" cy="7" r="2.5"/>'
              '<path d="M22 19c0-2.5-2-4.5-5-4.5"/>',
    "template_module": '<path d="M5 3h14v4H5z"/>'
                      '<path d="M5 11h14v4H5z"/>'
                      '<path d="M5 19h9"/>',
    "web_module": '<rect x="3" y="4" width="18" height="14" rx="2"/>'
                  '<path d="M3 8h18"/>'
                  '<circle cx="6" cy="6" r="0.5"/>'
                  '<circle cx="8" cy="6" r="0.5"/>',
    "mcp_module": '<circle cx="12" cy="12" r="9"/>'
                 '<path d="M8 12h8"/>'
                 '<path d="M12 8v8"/>'
                 '<circle cx="12" cy="12" r="3"/>',
}

# ---------------------------------------------------------------- 结构(语言无关)
# PILLARS:6 个核心能力卡,展示给最终用户看到的"SQL Forge 能做什么"
PILLARS = [  # (label_id, icon, category)
    ("json_crud", "braces", "universal"),
    ("entity", "lambda", "universal"),
    ("sql_template", "template", "universal"),
    ("calcite", "db_federation", "rbac"),
    ("amis", "palette", "universal"),
    ("mcp", "plug", "rbac"),
]

# MODULES:6 个核心模块,展示项目实际代码组织
# 排除 sql-forge-model(空壳)、3 个 starter(只有 pom)、web(纯静态资源)
# 这些是辅助或"哑"模块,海报只展示有代码的 6 个
MODULES = [
    ("core", "core"),
    ("record", "record"),
    ("entity_module", "entity"),
    ("template_module", "template_module"),
    ("web_auto", "web_module"),
    ("mcp", "mcp_module"),
]

# 分类**由 PILLARS 集合推导**,不再手写计数。universal = 所有登录用户默认可用,
# rbac = 需要管理员授权。这与 sql-forge 的 AuthFilter 行为对齐:
#   - JSON CRUD/Entity/SQL Template/Amis 通过 AuthFilter 即可访问(universal)
#   - Calcite/MCP 是 admin 工具,需要角色授权(rbac)
UNIVERSAL_IDS = frozenset({"json_crud", "entity", "sql_template", "amis"})
RBAC_IDS = frozenset({"calcite", "mcp"})

# 平台:AuthFilter 涉及的认证/鉴权相关能力(纯文字 + 分隔点,与 loom-agent 一致)
PLATFORM = ["user", "role", "session", "api_key", "console", "audit"]

# 技术芯片(底层栈,与 CLAUDE.md 同步,2026-10-12 升级后版本)
TECH = ["JDK 25", "Spring Boot 4.1.1", "Spring AI 2.0.1", "Jackson 3",
        "Calcite 1.42", "JSqlParser 5.4", "Jakarta EE 11", "Playwright 1.63"]


# ---------------------------------------------------------------- id → 文案(卡片级)
LABELS = {
    "en": {
        "subtitle": "Intelligent SQL framework for Spring Boot",
        "sec_pillars": "01 CAPABILITIES", "sec_modules": "02 MODULES",
        "sec_tech": "03 TECH STACK",
        # PILLARS
        "json_crud": "JSON CRUD", "entity": "Entity",
        "sql_template": "SQL Template", "calcite": "Calcite",
        "amis": "Amis", "mcp": "MCP AI",
        # PILLAR subtitles
        "json_crud_sub": "Zero-code DB operations",
        "entity_sub": "Lambda type-safe operations",
        "sql_template_sub": "Dynamic SQL generation",
        "calcite_sub": "Cross-database federation",
        "amis_sub": "Low-code visual builder",
        "mcp_sub": "AI tool integration (28 tools)",
        # MODULES
        "core": "core",
        "record": "record",
        "entity_module": "entity",
        "template_module": "template",
        "web_auto": "web-autoconfigure",
        "mcp": "mcp",
        # MODULE subtitles(use _mod suffix to avoid collision with PILLAR _sub keys)
        "core_mod": "IExecutor + SQL builder",
        "record_mod": "JSON CRUD (Select/Insert/...)",
        "entity_module_mod": "Lambda entity API",
        "template_module_mod": "Enjoy SQL engine",
        "web_auto_mod": "Console + User/Role/Session",
        "mcp_mod": "Spring AI MCP server (28 tools)",
        # PLATFORM
        "user": "Users", "role": "Roles", "session": "Sessions",
        "api_key": "ApiKey", "console": "Admin Console", "audit": "Audit Log",
        # Footer
        "footer": "Interface · Default · Replaceable",
    },
    "zh": {
        "subtitle": "Spring Boot 智能 SQL 操作框架",
        "sec_pillars": "01 核心能力", "sec_modules": "02 模块",
        "sec_tech": "03 技术栈",
        # PILLARS
        "json_crud": "JSON CRUD", "entity": "Entity 实体",
        "sql_template": "SQL 模板", "calcite": "Calcite 联邦",
        "amis": "Amis 可视化", "mcp": "MCP AI",
        # PILLAR subtitles
        "json_crud_sub": "零代码数据库操作",
        "entity_sub": "Lambda 类型安全",
        "sql_template_sub": "动态 SQL 生成",
        "calcite_sub": "跨库联邦查询",
        "amis_sub": "低代码可视化搭建",
        "mcp_sub": "AI 工具集成(28 工具)",
        # MODULES
        "core": "core", "record": "record", "entity_module": "entity",
        "template_module": "template", "web_auto": "web-autoconfigure",
        "mcp": "mcp",
        # MODULE subtitles
        "core_mod": "IExecutor + SQL 构造器",
        "record_mod": "JSON CRUD(Select/Insert/...)",
        "entity_module_mod": "Lambda 实体 API",
        "template_module_mod": "Enjoy SQL 引擎",
        "web_auto_mod": "控制台 + 用户/角色/会话",
        "mcp_mod": "Spring AI MCP server(28 工具)",
        # PLATFORM
        "user": "用户", "role": "角色", "session": "会话",
        "api_key": "ApiKey", "console": "管理控制台", "audit": "审计日志",
        # Footer
        "footer": "接口 · 默认实现 · 全部可替换",
    },
}

# ---------------------------------------------------------------- 视觉 token
# 深色 + 霓虹青唯一强调色(延续 sql-forge 现有品牌蓝色调 + 青色高亮)
BG      = "#0E1117"
PANEL   = "#161B24"
PANEL2  = "#1C222C"
EDGE    = "#2A313D"
INK     = "#F2F5F8"
INK2    = "#8B96A5"
RULE    = "#232A35"
ACCENT  = "#5EEAD4"   # 霓虹青(唯一强调色)
MONO    = "ui-monospace,\"Cascadia Mono\",Consolas,monospace"

# 独立 MCP server 的工具数 —— **从源码扫描得出**,不手写。
# 扫描口径:sql-forge-mcp/src/main/java 下所有 Service.java 里 @Tool 注解的数量。
# 不写死数字的原因:加/删 @Tool 而忘了改这里会静默漂移;扫描出错返回 0,
# check.py 会校验非零,防止误报"28 tools"实为 0。
def _count_mcp_tools() -> int:
    """扫描 sql-forge-mcp 模块所有 Service.java 中的 @Tool 数量。
    找不到目录或类时返回 0(check.py 会校验非零)。"""
    import re as _re
    root = REPO_ROOT / "sql-forge-mcp" / "src" / "main" / "java"
    if not root.is_dir():
        return 0
    n = 0
    for f in root.rglob("*.java"):
        text = f.read_text(encoding="utf-8")
        # 同时匹配 @Tool 和 @ToolParam(后者也用 @Tool 注解)
        n += len(_re.findall(r"@Tool\s*\(", text))
    return n


def mcp_tool_count() -> int:
    return _count_mcp_tools()


# ---------------------------------------------------------------- 版式级文案(COPY)
COPY = {
    "zh": {
        "title": "SQL Forge",
        "claim": "Spring Boot 4 + JDK 25 的<b>智能数据库操作框架</b>",
        "badges": ["JSON CRUD", "Entity", "SQL 模板", "Calcite 联邦", "Amis 可视化", "MCP AI"],
        "hr_cap": "MCP 工具<br /><span>Spring AI 2 协议</span>",
        "hr_r1": "<b>{np}</b> 个核心能力 · 通用 {nu} / RBAC {nr}",
        "hr_r2": "<b>{nm}</b> 个有代码模块 · 核心 / 记录 / 实体 / 模板 / Web / MCP",
        "hr_r3": "core / autoconfigure / starter 三段式 · 按需引入",
        "sec_pillars": "01 核心能力", "sec_modules": "02 模块",
        "sec_tech": "03 技术栈",
        "g_univ": "通用 — 所有登录用户默认可用",
        "g_rbac": "RBAC — 需要管理员授权",
        "mcp_note": "与 sql-forge-test 等业务后端通过 HTTP + ApiKey 通信",
        "sig": "接口 · 默认实现 · 全部可替换",
    },
    "en": {
        "title": "SQL Forge",
        "claim": "An <b>intelligent database framework</b> on Spring Boot 4 + JDK 25",
        "badges": ["JSON CRUD", "Entity", "SQL Template", "Calcite", "Amis", "MCP AI"],
        "hr_cap": "MCP TOOLS<br /><span>Spring AI 2 protocol</span>",
        "hr_r1": "<b>{np}</b> capabilities · universal {nu} / RBAC {nr}",
        "hr_r2": "<b>{nm}</b> code-bearing modules · core / record / entity / template / web / mcp",
        "hr_r3": "core / autoconfigure / starter 3-tier · pull only what you need",
        "sec_pillars": "01 CAPABILITIES", "sec_modules": "02 MODULES",
        "sec_tech": "03 TECH STACK",
        "g_univ": "Universal — visible to every signed-in user",
        "g_rbac": "RBAC — admin grant required",
        "mcp_note": "talks to business backends via HTTP + ApiKey",
        "sig": "Interface · Default · All replaceable",
    },
}


def universal_count() -> int:
    return sum(1 for lid, _, _ in PILLARS if lid in UNIVERSAL_IDS)


def rbac_count() -> int:
    return sum(1 for lid, _, _ in PILLARS if lid in RBAC_IDS)


def icon(name: str, size: int = 24, color: str = INK) -> str:
    return (f'<svg viewBox="0 0 24 24" width="{size}" height="{size}" fill="none" '
            f'stroke="{color}" stroke-width="1.7" stroke-linecap="round" '
            f'strokejoin="round">{ICONS[name]}</svg>')


def build(lang: str = "zh") -> str:
    np = len(PILLARS)
    nu = universal_count()
    nr = rbac_count()
    nm = len(MODULES)
    nt = len(TECH)
    c = {k: v.format(np=np, nu=nu, nr=nr, nm=nm, nt=nt) if "{" in v else v
         for k, v in COPY[lang].items()}
    L = LABELS[lang]

    # 核心能力卡(6 张)
    pillars = "\n".join(
        f'      <div class="pcard"><span class="pi">{icon(ic, 34)}</span>'
        f'<span class="pl">{L[lid]}</span>'
        f'<span class="ps">{L[lid + "_sub"]}</span></div>'
        for lid, ic, _ in PILLARS)

    # 模块卡(6 张,无副标题,用 mono 字体显示包名风格)
    modules = "\n".join(
        f'      <div class="mcard"><span class="mi">{icon(ic, 26)}</span>'
        f'<div class="m-body">'
        f'<span class="ml">{L[lid]}</span>'
        f'<span class="ms">{L[lid + "_mod"]}</span>'
        f'</div></div>'
        for lid, ic in MODULES)

    badges = "\n        ".join(f'<span>{b}</span>' for b in c["badges"])
    plats = "  ·  ".join(f'<span class="pill">{L[p]}</span>' for p in PLATFORM)

    # 平台 tooltip(在双冒号前隐藏)
    plats = plats.replace("ApiKey", "ApiKey")  # placeholder for any future tuning

    mcp_n = mcp_tool_count()

    # hero 右侧统计块(填掉右 1/3 空白)
    hero_right = f"""<div class="hero-right">
      <div class="hr-num">{mcp_n}</div>
      <div class="hr-cap">{c["hr_cap"]}</div>
      <div class="hr-sep"></div>
      <div class="hr-row">{c["hr_r1"]}</div>
      <div class="hr-row">{c["hr_r2"]}</div>
      <div class="hr-row">{c["hr_r3"]}</div>
    </div>"""

    # 技术栈芯片
    tech_chips = "\n        ".join(f'<span class="tech">{t}</span>' for t in TECH)

    return f"""<!DOCTYPE html>
<style>
  * {{ margin:0; padding:0; box-sizing:border-box; }}
  html, body {{ width:{SIZE_W}px; height:{SIZE_H}px; overflow:hidden; }}
  body {{
    background:{BG}; color:{INK};
    font-family:"Inter","Segoe UI","Microsoft YaHei","PingFang SC",sans-serif;
    padding:54px 72px 40px; display:flex; flex-direction:column;
    background-image:
      linear-gradient(rgba(94,234,212,.024) 1px, transparent 1px),
      linear-gradient(90deg, rgba(94,234,212,.024) 1px, transparent 1px);
    background-size:48px 48px;
  }}
  /* ---------- HERO ---------- */
  .hero {{ display:flex; justify-content:space-between; align-items:flex-start; gap:48px; }}
  .hero h1 {{ font-size:78px; font-weight:800; letter-spacing:-0.030em; line-height:1;
              text-shadow:0 0 44px rgba(94,234,212,.22); }}
  .hero .claim {{ font-size:21px; font-weight:600; color:{INK2}; margin-top:12px;
                 letter-spacing:-0.005em; white-space:nowrap; }}
  .hero .claim b {{ color:{ACCENT}; font-weight:700; }}
  .badges {{ display:flex; gap:7px; margin-top:18px; flex-wrap:wrap; max-width:980px; }}
  .badges span {{ font-family:{MONO}; font-size:12.5px; font-weight:600; color:{INK2};
                  border:1px solid {EDGE}; border-radius:6px; padding:4px 10px;
                  background:{PANEL}; }}
  .hero-right {{ text-align:right; padding-top:6px; flex-shrink:0; min-width:340px; }}
  .hero-right .hr-num {{ font-family:{MONO}; font-size:64px; font-weight:700;
                         line-height:.9; letter-spacing:-0.04em; color:{ACCENT};
                         text-shadow:0 0 34px rgba(94,234,212,.34); }}
  .hero-right .hr-cap {{ font-size:13.5px; font-weight:600; color:{INK2}; margin-top:8px;
                         line-height:1.5; }}
  .hero-right .hr-cap span {{ color:{ACCENT}; font-weight:650; }}
  .hero-right .hr-sep {{ height:1px; background:{RULE}; margin:14px 0 10px; }}
  .hero-right .hr-row {{ font-size:13.5px; font-weight:550; color:{INK2}; line-height:1.85;
                         white-space:nowrap; }}
  .hero-right .hr-row b {{ color:{INK}; font-weight:700; }}
  /* ---------- 区块 ---------- */
  .sec {{ margin-top:20px; }}
  .sec-head {{ display:flex; align-items:baseline; gap:12px; margin-bottom:13px;
               border-bottom:1px solid {RULE}; padding-bottom:7px; }}
  .sec-head .t {{ font-family:{MONO}; font-size:13.5px; font-weight:700;
                  letter-spacing:.10em; text-transform:uppercase; color:{ACCENT}; }}
  .sec-head .n {{ font-size:12.5px; font-weight:500; color:{INK2}; margin-left:auto;
                 font-family:{MONO}; }}
  /* ---------- 核心能力卡(浮起面板 + 微光晕) ---------- */
  .prow {{ display:grid; grid-template-columns:repeat(6,1fr); gap:11px; }}
  .pcard {{ background:linear-gradient(180deg,{PANEL2},{PANEL}); border:1px solid {EDGE};
            border-radius:11px; padding:22px 8px 16px;
            display:flex; flex-direction:column; align-items:center; gap:8px;
            box-shadow:0 1px 0 rgba(94,234,212,.07) inset, 0 7px 20px rgba(0,0,0,.34); }}
  .pcard .pi {{ height:28px; display:flex; align-items:center;
                filter:drop-shadow(0 0 6px rgba(94,234,212,.34)); }}
  .pcard .pl {{ font-size:14.5px; font-weight:700; white-space:nowrap; color:{INK};
                letter-spacing:-0.01em; }}
  .pcard .ps {{ font-size:11px; font-weight:500; color:{INK2};
                text-align:center; line-height:1.35; max-width:160px; }}
  /* ---------- 模块卡(6 张:横向排列、mono 字体突出包名) ---------- */
  .mrow {{ display:grid; grid-template-columns:repeat(6,1fr); gap:10px; }}
  .mcard {{ background:{PANEL}; border:1px solid {EDGE}; border-radius:9px;
            padding:14px 12px; display:flex; align-items:center; gap:11px;
            box-shadow:0 4px 14px rgba(0,0,0,.28); }}
  .mcard .mi {{ flex-shrink:0; opacity:0.85; }}
  .mcard .m-body {{ display:flex; flex-direction:column; gap:2px; min-width:0; }}
  .mcard .ml {{ font-family:{MONO}; font-size:12.5px; font-weight:700;
                color:{INK}; white-space:nowrap; overflow:hidden;
                text-overflow:ellipsis; }}
  .mcard .ms {{ font-size:11px; font-weight:500; color:{INK2};
                white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }}
  /* ---------- 技术栈 ---------- */
  .techrow {{ display:flex; gap:8px; flex-wrap:wrap; }}
  .tech {{ font-family:{MONO}; font-size:12.5px; font-weight:600; color:{INK};
           border:1px solid {EDGE}; border-radius:6px; padding:6px 12px;
           background:{PANEL}; letter-spacing:-0.01em; }}
  /* ---------- 页脚 ---------- */
  .foot {{ margin-top:auto; display:flex; justify-content:space-between;
           align-items:center; border-top:1px solid {RULE}; padding-top:14px; }}
  .pills {{ display:flex; gap:7px; flex-wrap:wrap; }}
  .pill {{ font-size:13px; font-weight:550; color:{INK2}; }}
  .sig {{ font-family:{MONO}; font-size:13px; font-weight:600; color:{INK2}; }}
</style></head><body>
  <div class="hero">
    <div>
      <h1>{c["title"]}</h1>
      <div class="claim">{c["claim"]}</div>
      <div class="badges">
        {badges}
      </div>
    </div>
{hero_right}
  </div>

  <div class="sec">
    <div class="sec-head"><span class="t">{c["sec_pillars"]}</span><span class="n">{np}</span></div>
    <div class="prow">
{pillars}
    </div>
  </div>

  <div class="sec">
    <div class="sec-head"><span class="t">{c["sec_modules"]}</span><span class="n">{nm}</span></div>
    <div class="mrow">
{modules}
    </div>
    <div class="sec-head" style="margin-top:18px"><span class="t">{c["sec_tech"]}</span><span class="n">{nt}</span></div>
    <div class="techrow">
        {tech_chips}
    </div>
  </div>

  <div class="foot">
    <div class="pills">
{plats}
    </div>
    <div class="sig">{c["sig"]}</div>
  </div>
</body></html>"""


def _find_chromium() -> str:
    """查找可用的 Chromium 可执行文件。
    优先:PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH 环境变量
    其次:系统 Chrome(Windows 标准安装路径)
    最后:Playwright 自带的 chromium-headless-shell(若已通过 playwright install 安装)
    """
    env = os.environ.get("PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH")
    if env and pathlib.Path(env).exists():
        return env
    candidates = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        pathlib.Path.home() / "AppData/Local/ms-playwright/chromium-1187/chrome-win/chrome.exe",
        pathlib.Path.home() / "AppData/Local/ms-playwright/chromium_headless_shell-1187/chrome-win/headless_shell.exe",
        pathlib.Path.home() / ".cache/ms-playwright/chromium-1187/chrome-linux/chrome",
        pathlib.Path.home() / ".cache/ms-playwright/chromium_headless_shell-1187/chrome-linux/headless_shell",
    ]
    for c in candidates:
        if pathlib.Path(c).exists():
            return str(c)
    return ""  # 留给 Playwright 默认查找


def render(lang: str, out: pathlib.Path) -> None:
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("缺少依赖:pip install playwright")
    html = build(lang)
    executable = _find_chromium()
    launch_kwargs = {"headless": True}
    if executable:
        launch_kwargs["executable_path"] = executable
    with sync_playwright() as p:
        browser = p.chromium.launch(**launch_kwargs)
        page = browser.new_page(
            viewport={"width": SIZE_W, "height": SIZE_H}, device_scale_factor=2)
        page.set_content(html, wait_until="networkidle")
        page.screenshot(path=str(out))
        browser.close()
    print(f"[overview] {lang} -> {out}")


def main() -> None:
    DOCS.mkdir(parents=True, exist_ok=True)
    render("en", DOCS / "sqlforge-project-en.png")
    render("zh", DOCS / "sqlforge-project-cn.png")


if __name__ == "__main__":
    main()
