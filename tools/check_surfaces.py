#!/usr/bin/env python3
"""Find public numbers that no longer match facts.json.

Reads the public pages listed in SURFACES plus this repository's narrative files, finds
member, project, guest, learner and follower counts, and reports the ones that are lower
than the current public wording (stale) or higher (overstated). It only reports; fixing a
page stays with that page's owner.

  python3 tools/check_surfaces.py            # markdown report on stdout, exit 0
  python3 tools/check_surfaces.py --strict   # exit 1 when anything is found
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FACTS = ROOT / "facts.json"

SURFACES = [
    "https://www.lizheng.ai/",
    "https://www.lizheng.ai/en",
    "https://www.lizheng.ai/about",
    "https://www.lizheng.ai/en/about",
    "https://www.lizheng.ai/collab",
    "https://ai-builders.com/",
    "https://www.staysuperlinear.com/",
]
# EVIDENCE.md and DATED_VIEWS.md keep dated history on purpose; BIOS.md is generated.
REPO_FILES = ["README.md", "CONTEXT.md", "PROFILE.md", "ECOSYSTEM.md", "THESIS.md"]


def num(s: str) -> float:
    s = s.replace(",", "").replace(" ", "").strip()
    if s.endswith("万"):
        return float(s[:-1]) * 10000
    if s.lower().endswith("k"):
        return float(s[:-1]) * 1000
    return float(s)


def current(facts: dict) -> dict:
    m = {x["id"]: x for x in facts["metrics"]}
    def floor_of(v):
        return num(re.sub(r"[^\d.,万Kk]", "", v))
    return {
        "members": floor_of(m["free_community_members"]["public_wording"]),
        "projects": floor_of(m["community_projects"]["value"]),
        "guests": floor_of(m["conversations"]["value"]),
        "learners": floor_of(m["paying_learners"]["value"]),
        "followers": floor_of(m["audience"]["value"]),
    }


# (metric, pattern); group 1 is the number
PATTERNS = [
    ("members", r"(\d+(?:\.\d)?\s?万)\+?\s?(?:多)?(?:名|位)?(?:成员|人在这里|社区成员)"),
    ("members", r"(\d{1,3}(?:,\d{3})+)\+?\s+(?:community\s+)?members"),
    ("members", r"(?:超过|已有|有)\s?(\d+(?:\.\d)?\s?万)\+?\s?(?:人|成员)"),
    ("projects", r"(\d{3}|\d,\d{3})\+?\s?(?:个)?(?:真实|公开)?(?:的)?(?:项目|作品)"),
    ("projects", r"(\d{3}|\d,\d{3})\+?\s+(?:shared\s+|public\s+|free-community\s+)?(?:real-world\s+)?project(?:s\b|\s+posts)"),
    ("guests", r"(\d{2,3})(?:\+|多)\s?(?:位|场)?\s?(?:嘉宾|科技领袖|对话|场对话)"),
    ("guests", r"(\d{2,3})\+\s+(?:guests|conversations)"),
    ("learners", r"(\d,\d{3}|\d{4})\+?\s?(?:名|位)?(?:付费)?学员"),
    ("learners", r"(\d,\d{3})\+\s+(?:paying\s+)?(?:learners|students)"),
    ("followers", r"(?:全网|跨平台)(?:关注者?|粉丝)?(?:合计)?\s?(\d{2,3}\s?(?:K|万))"),
    ("followers", r"(\d{2,3}K)\+?\s+(?:cross-platform\s+)?(?:followers|audience)"),
]
RETIRED = [
    (r"\d{3}\+?\s?场(?:公开)?对话|\d{3}\+\s+(?:public\s+)?conversations", "数场次的说法已停用，改说嘉宾数（150多位嘉宾 / 150+ guests）"),
    (r"主理人", "不用「主理人」，用「主持人」或「人称课代表立正」"),
]


def page_text(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (profile drift check)"})
    with urllib.request.urlopen(req, timeout=40) as r:
        raw = r.read().decode("utf-8", errors="ignore")
    raw = re.sub(r"<script.*?</script>|<style.*?</style>", " ", raw, flags=re.S)
    text = html.unescape(re.sub(r"<[^>]+>", " ", raw))
    return re.sub(r"\s+", " ", text)


def scan(text: str, cur: dict) -> list[str]:
    found = []
    for metric, pat in PATTERNS:
        for m in re.finditer(pat, text):
            try:
                v = num(m.group(1))
            except ValueError:
                continue
            ctx = text[max(0, m.start() - 30): m.end() + 20].strip()
            # 只报像是同一个数的旧版本（0.5–0.9 倍）；差得太远多半是别的东西（活动嘉宾、别人的粉丝）
            if cur[metric] * 0.5 <= v < cur[metric] * 0.9:
                found.append(f"偏旧：{metric} 写的是 {m.group(1)}，现在对外是 {int(cur[metric]):,}+ ——「…{ctx}…」")
            elif v > cur[metric] * 1.25 and metric != "followers":
                found.append(f"偏高：{metric} 写的是 {m.group(1)}，事实是 {int(cur[metric]):,}+ ——「…{ctx}…」")
    for pat, why in RETIRED:
        for m in re.finditer(pat, text):
            ctx = text[max(0, m.start() - 30): m.end() + 20].strip()
            found.append(f"旧说法：{why} ——「…{ctx}…」")
    return list(dict.fromkeys(found))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args()
    facts = json.loads(FACTS.read_text(encoding="utf-8"))
    cur = current(facts)
    out = [f"# 对外数字核对（facts.json as of {facts['meta']['as_of']}）", ""]
    total = 0
    targets = [(u, None) for u in SURFACES] + [(None, f) for f in REPO_FILES]
    for url, f in targets:
        name = url or f"yuzheng-profile/{f}"
        try:
            text = page_text(url) if url else re.sub(r"\s+", " ", (ROOT / f).read_text(encoding="utf-8"))
        except Exception as e:  # a page being down is itself worth knowing
            out.append(f"- {name}：读不到（{type(e).__name__}: {e}）")
            continue
        issues = scan(text, cur)
        total += len(issues)
        if issues:
            out.append(f"## {name}")
            out += [f"- {i}" for i in issues]
            out.append("")
    if total == 0:
        out.append("没有发现对不上的数字。")
    print("\n".join(out))
    return 1 if (args.strict and total) else 0


if __name__ == "__main__":
    sys.exit(main())
