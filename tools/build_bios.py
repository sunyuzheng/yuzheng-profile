#!/usr/bin/env python3
"""Build BIOS.md from bios/template.md, bios/PRECEDENTS.md and facts.json.

Placeholders in the template:
  {{m:<metric id>}}         the metric's `value` (English style, e.g. 3,000+)
  {{m:<metric id>:public}}  `public_wording` when the metric has one, else `value`
  {{m:<metric id>:zh}}      `public_wording_zh` when the metric has one, else `value`
  {{m:<metric id>:bare}}    the public wording without the trailing +, for prose like "grown past 30,000"
  {{asof}} / {{asof:zh}} / {{asof:en}}   facts.json meta.as_of as 2026-12-01 / 2026 年 12 月 / December 2026
  {{credentials}}           table built from facts.json career[].expression_context
  {{precedents}}            the entries of bios/PRECEDENTS.md

  python3 tools/build_bios.py           # write BIOS.md
  python3 tools/build_bios.py --check   # fail if BIOS.md is stale, a placeholder is unknown,
                                        # or the template types a changing number by hand
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "bios" / "template.md"
PRECEDENTS = ROOT / "bios" / "PRECEDENTS.md"
FACTS = ROOT / "facts.json"
OUT = ROOT / "BIOS.md"

PLACEHOLDER = re.compile(r"\{\{([a-z]+)(?::([A-Za-z0-9_]+))?(?::([a-z]+))?\}\}")
# Numbers that change and must come from facts.json: 3,000+ / 400K+ / 900+ / 3万+ / 150多位
HAND_TYPED = re.compile(r"(?<![\w.])(\d{1,3}(?:,\d{3})+\+|\d+K\+|\d{3}\+|\d+(?:\.\d)?\s?万\+|\d{2,}\s?多位)")


def month(as_of: str, lang: str) -> str:
    d = dt.date.fromisoformat(as_of)
    return f"{d.year} 年 {d.month} 月" if lang == "zh" else d.strftime("%B %Y")


def credentials_table(facts: dict) -> str:
    rows = ["| 经历 | 正式说法 | 常用简写 | 回答观众的哪个问题 | 边界 |", "|---|---|---|---|---|"]
    for c in facts["career"]:
        ec = c.get("expression_context")
        if not ec:
            continue
        formal = f"{c['role']}（{c['organization']}）"
        shorts = [ec.get(k) for k in ("full_zh", "compact_zh", "shortest_zh", "compact_zh_poster") if ec.get(k)]
        if ec.get("with_yage_zh"):
            shorts.append(f"和鸭哥一起出现时：{ec['with_yage_zh']}")
        seen, uniq = set(), []
        for s in shorts:
            if s not in seen:
                seen.add(s)
                uniq.append(s)
        en = ec.get("compact_en") or ec.get("full_en") or ""
        short_cell = "；".join(uniq) + (f"；英文：{en}" if en else "")
        rows.append("| {org} | {formal} | {short} | {ans} | {b} |".format(
            org=c["organization"], formal=formal, short=short_cell,
            ans=ec.get("answers_zh", ""), b=ec.get("semantic_boundary", "")))
    return "\n".join(rows)


def precedents_block() -> str:
    text = PRECEDENTS.read_text(encoding="utf-8")
    parts = text.split("\n---\n", 1)
    entries = parts[1] if len(parts) == 2 else text
    entries = entries.strip()
    intro = ("立正在具体场合里定过、改过或认可的写法，按时间排；源文件是 [bios/PRECEDENTS.md](bios/PRECEDENTS.md)。"
             "先例是下限，不是模板：同类位置别比先例漏掉更有分量的经历，几行、放哪几条按这一次的观众定。")
    return intro + "\n\n" + entries


def render(facts: dict) -> tuple[str, list[str]]:
    metrics = {m["id"]: m for m in facts["metrics"]}
    as_of = facts["meta"]["as_of"]
    problems: list[str] = []

    def sub(match: re.Match) -> str:
        kind, key, mode = match.group(1), match.group(2), match.group(3)
        if kind == "asof":
            return as_of if not key else month(as_of, key)
        if kind == "credentials":
            return credentials_table(facts)
        if kind == "precedents":
            return precedents_block()
        if kind == "m":
            m = metrics.get(key)
            if not m:
                problems.append(f"unknown metric {key}")
                return match.group(0)
            if mode in (None, ""):
                return m["value"]
            if mode == "public":
                return m.get("public_wording", m["value"])
            if mode == "zh":
                return m.get("public_wording_zh", m["value"])
            if mode == "bare":
                return m.get("public_wording", m["value"]).rstrip("+")
        problems.append(f"unknown placeholder {match.group(0)}")
        return match.group(0)

    template = TEMPLATE.read_text(encoding="utf-8")
    # 模板里不该手打会变的数字（先例文件是历史记录，不查）
    for i, line in enumerate(template.splitlines(), 1):
        for hit in HAND_TYPED.findall(PLACEHOLDER.sub("", line)):
            problems.append(f"bios/template.md:{i} types a changing number by hand: {hit}")
    return PLACEHOLDER.sub(sub, template), problems


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    facts = json.loads(FACTS.read_text(encoding="utf-8"))
    out, problems = render(facts)
    if args.check:
        if OUT.read_text(encoding="utf-8") != out:
            problems.append("BIOS.md is out of date: run python3 tools/build_bios.py")
        for p in problems:
            print("BIOS check:", p)
        return 1 if problems else 0
    if problems:
        for p in problems:
            print("BIOS build:", p)
        return 1
    OUT.write_text(out, encoding="utf-8")
    print(f"BIOS.md written ({len(out)} chars, numbers as of {facts['meta']['as_of']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
