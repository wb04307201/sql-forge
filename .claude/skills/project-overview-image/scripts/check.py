#!/usr/bin/env python3
"""sql-forge 项目概览图静态校验。

与 generate.py 配套:不在浏览器里看图,直接在源码层面检查布局真源,
在产物层面检查尺寸。错误即 exit 1。

检查项:
1. 结构自洽:每行标签唯一、universal + RBAC 计数等于 PILLARS 总数、
   MODULES 数与 LABELS 对应、计数函数与卡片数一致;
2. 双语 parity:en/zh 共享同一 id 集合,无缺失文案;
3. 版式文案齐全:COPY 双语键对齐,所有占位符有值;
4. MCP 工具数扫描非零(防止"模块改名导致扫描返回 0"的静默漂移);
5. 产物存在且为 3200x1680(1600 CSS px @2x)PNG。
"""
from __future__ import annotations

import pathlib
import struct
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import generate as G  # noqa: E402

FAILURES: list[str] = []


def fail(msg: str) -> None:
    FAILURES.append(msg)


def check_structure() -> None:
    # 1) 行内标签唯一
    for row_name, ids in (
        ("PILLARS", [lid for lid, _, _ in G.PILLARS]),
        ("MODULES", [lid for lid, _ in G.MODULES]),
        ("PLATFORM", list(G.PLATFORM)),
        ("TECH", list(G.TECH)),
    ):
        dup = {i for i in ids if ids.count(i) > 1}
        if dup:
            fail(f"{row_name} 行存在重复标签: {sorted(dup)}")

    # 2) universal + RBAC 必须**恰好覆盖** PILLARS(不重叠、不遗漏)
    ids = [lid for lid, _, _ in G.PILLARS]
    both = G.UNIVERSAL_IDS & G.RBAC_IDS
    if both:
        fail(f"同一能力不能同时算 universal 与 RBAC: {sorted(both)}")
    uncategorized = [i for i in ids if i not in G.UNIVERSAL_IDS and i not in G.RBAC_IDS]
    if uncategorized:
        fail(f"能力未归类(universal 或 RBAC): {uncategorized}")
    unknown = (G.UNIVERSAL_IDS | G.RBAC_IDS) - set(ids)
    if unknown:
        fail(f"分类集合里有不存在的能力 id: {sorted(unknown)}")
    # 计数函数一致性
    if G.universal_count() + G.rbac_count() != len(G.PILLARS):
        fail("universal + RBAC 计数应等于 PILLARS 总数")

    # 3) MCP 工具数非零(防止扫描漂移)
    n = G.mcp_tool_count()
    if n == 0:
        fail("mcp_tool_count 扫描到 0 个 @Tool(模块改名或路径错了?)")
    if n < 20 or n > 40:
        fail(f"MCP 工具数 {n} 看起来不像 28(项目实际值),请核实")


def check_i18n_parity() -> None:
    # PILLARS / MODULES / PLATFORM / TECH 的所有 id 必须 en/zh 都有对应文案
    # PILLARS 还需 *_sub 副标题;MODULES 用 *_mod 副标题(避免与 PILLAR _sub 冲突)
    all_ids = ([lid for lid, _, _ in G.PILLARS]
               + [lid + "_sub" for lid, _, _ in G.PILLARS]
               + [lid for lid, _ in G.MODULES]
               + [lid + "_mod" for lid, _ in G.MODULES]
               + list(G.PLATFORM)
               + list(["subtitle", "sec_pillars", "sec_modules", "sec_tech",
                        "footer"]))
    for lang, table in G.LABELS.items():
        missing = [i for i in all_ids if not table.get(i)]
        if missing:
            fail(f"{lang} 缺少文案: {missing}")
    en_only = set(G.LABELS["en"]) - set(G.LABELS["zh"])
    zh_only = set(G.LABELS["zh"]) - set(G.LABELS["en"])
    if en_only or zh_only:
        fail(f"LABELS 双语键不对齐: en_only={sorted(en_only)} zh_only={sorted(zh_only)}")

    # COPY 同样要求双语键对齐
    c_en, c_zh = set(G.COPY["en"]), set(G.COPY["zh"])
    if c_en != c_zh:
        fail(f"COPY 双语键不对齐: en_only={sorted(c_en - c_zh)} zh_only={sorted(c_zh - c_en)}")


def check_section_titles() -> None:
    for lang in G.LABELS:
        c = G.COPY[lang]
        for key in ("sec_pillars", "sec_modules", "sec_tech",
                    "g_univ", "g_rbac", "sig", "title", "claim"):
            if not c.get(key):
                fail(f"{lang} 版式文案缺少 {key}")


def png_size(path: pathlib.Path) -> tuple[int, int]:
    with path.open("rb") as fh:
        head = fh.read(24)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"非 PNG: {path}")
    w, h = struct.unpack(">II", head[16:24])
    return w, h


def check_artifacts() -> None:
    expected = {"en": "sqlforge-project-en.png",
                "zh": "sqlforge-project-cn.png"}
    for lang, name in expected.items():
        png = G.DOCS / name
        if not png.exists():
            fail(f"缺少产物: {png}(先跑 generate.py)")
            continue
        w, h = png_size(png)
        if (w, h) != (G.SIZE_W * 2, G.SIZE_H * 2):
            fail(f"{png.name} 尺寸 {w}x{h} ≠ {G.SIZE_W * 2}x{G.SIZE_H * 2}")


def main() -> int:
    check_structure()
    check_i18n_parity()
    check_section_titles()
    check_artifacts()
    if FAILURES:
        print("[overview-check] FAIL:")
        for f in FAILURES:
            print("  -", f)
        return 1
    print("[overview-check] OK:结构自洽 / 双语 parity / 版式齐全 / MCP 工具数合理 / 产物尺寸 全过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
