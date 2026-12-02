#!/usr/bin/env python3
"""Refresh the metrics in facts.json that have a public, machine-readable source.

Sources (all public, no credentials):
- free_community_members  <- community map data (city.json `count`)
- community_projects      <- project wall data (wall.json `total`)
- conversations (guests)  <- Open Context guest catalog (guests.json `entities`)

Public wording is always rounded down, so copy never overstates:
  members  30,209 -> 30,000+ / 3万+      (English to the thousand, Chinese to half a 万)
  projects    994 -> 900+               (to the hundred; to the thousand from 1,000)
  guests      157 -> 150+ / 150多位嘉宾  (to ten)

Metrics without a public source (followers, paying learners, Maven) are left alone;
the script reports the ones whose as_of is older than STALE_DAYS so a person can check them.

Writes facts.json only when a public number changed, or when the stored as_of is a week old
(so the observed counts stay fresh without a commit every day).

  python3 tools/refresh_metrics.py            # show what would change
  python3 tools/refresh_metrics.py --write    # write facts.json
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FACTS = ROOT / "facts.json"
BLOB = "https://kwicxc1px65aokwa.public.blob.vercel-storage.com/community"
GUESTS = "https://raw.githubusercontent.com/sunyuzheng/lizheng-open-context/main/catalog/guests.json"
STALE_DAYS = 120
REWRITE_AFTER_DAYS = 7


def fetch(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": "yuzheng-profile-refresh"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def commas(n: int) -> str:
    return f"{n:,}"


def members_wording(n: int) -> tuple[str, str]:
    en = commas(n // 1000 * 1000) + "+"
    if n < 10000:
        return en, en
    half_wan = n // 5000 * 5000
    zh_num = half_wan / 10000
    zh = (f"{zh_num:.1f}".rstrip("0").rstrip(".")) + "万+"
    return en, zh


def projects_wording(n: int) -> str:
    step = 1000 if n >= 1000 else 100
    return commas(n // step * step) + "+"


def guests_wording(n: int) -> tuple[str, str]:
    floor10 = n // 10 * 10
    return f"{floor10}+", f"{floor10}多位嘉宾"


def observe(today: str) -> dict:
    city = fetch(f"{BLOB}/city.json")
    wall = fetch(f"{BLOB}/wall/wall.json")
    guests = fetch(GUESTS)
    return {
        "free_community_members": {"n": int(city["count"]), "as_of": city.get("generatedAt", today)[:10]},
        "community_projects": {"n": int(wall["total"]), "as_of": (wall.get("asOf") or wall.get("generatedAt") or today)[:10]},
        "conversations": {"n": len(guests["entities"]), "as_of": today},
    }


def days_since(date: str, today: str) -> int:
    return (dt.date.fromisoformat(today) - dt.date.fromisoformat(date[:10])).days


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--today", default=dt.date.today().isoformat())
    args = ap.parse_args()
    today = args.today

    facts = json.loads(FACTS.read_text(encoding="utf-8"))
    metrics = {m["id"]: m for m in facts["metrics"]}
    obs = observe(today)
    public_changed = []
    lines = []

    m = metrics["free_community_members"]
    n, as_of = obs["free_community_members"]["n"], obs["free_community_members"]["as_of"]
    en, zh = members_wording(n)
    if (m.get("public_wording"), m.get("public_wording_zh")) != (en, zh):
        public_changed.append(f"members {m.get('public_wording')} -> {en} / {zh}")
        m["previous"] = f"{m.get('public_wording')} ({m.get('as_of')}); " + m.get("previous", "")
    lines.append(f"members: {m.get('value')} ({m.get('as_of')}) -> {commas(n)} ({as_of}); public {en} / {zh}")
    m.update({"value": commas(n), "public_wording": en, "public_wording_zh": zh, "as_of": as_of})

    m = metrics["community_projects"]
    n, as_of = obs["community_projects"]["n"], obs["community_projects"]["as_of"]
    wording = projects_wording(n)
    if m.get("value") != wording:
        public_changed.append(f"projects {m.get('value')} -> {wording}")
        m["previous"] = f"{m.get('value')} ({m.get('as_of')}); " + m.get("previous", "")
    lines.append(f"projects: {m.get('observed_published_posts')} ({m.get('as_of')}) -> {n} ({as_of}); public {wording}")
    m.update({"value": wording, "observed_published_posts": n, "as_of": as_of})

    m = metrics["conversations"]
    n, as_of = obs["conversations"]["n"], obs["conversations"]["as_of"]
    en, zh = guests_wording(n)
    if (m.get("value"), m.get("public_wording_zh")) != (en, zh):
        public_changed.append(f"guests {m.get('value')} -> {en} / {zh}")
    lines.append(f"guests: {m.get('observed_guest_entries')} ({m.get('as_of')}) -> {n} ({as_of}); public {en} / {zh}")
    m.update({"value": en, "public_wording_zh": zh, "observed_guest_entries": n, "as_of": as_of})

    stale = [f"{k} {v.get('value')} as_of {v.get('as_of')} ({days_since(v['as_of'], today)} days)"
             for k, v in metrics.items()
             if k not in obs and v.get("as_of") and days_since(v["as_of"], today) > STALE_DAYS]

    old_as_of = facts["meta"].get("as_of", "1970-01-01")
    due = bool(public_changed) or days_since(old_as_of, today) >= REWRITE_AFTER_DAYS
    print("\n".join(lines))
    print("public wording changed:", "; ".join(public_changed) if public_changed else "no")
    if stale:
        print("needs a person to check (no public source, older than %d days):" % STALE_DAYS)
        for s in stale:
            print("  -", s)
    if not due:
        print(f"facts.json left as is (last written {old_as_of}, nothing public changed)")
        return 0
    facts["meta"]["as_of"] = today
    if args.write:
        FACTS.write_text(json.dumps(facts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("facts.json written, as_of", today)
    else:
        print("(dry run; pass --write to save)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
