#!/usr/bin/env python3
"""Check data/picks.json before it goes live.

Usage: python3 scripts/check_picks.py [path]
Exits 0 and prints OK when the file is valid; otherwise prints every problem and exits 1.
The nightly job runs this and only commits when it passes.
"""
import json
import re
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

path = sys.argv[1] if len(sys.argv) > 1 else "data/picks.json"
problems = []


def bad(msg):
    problems.append(msg)


def odds(v):
    """Parse American odds like '+150', '-110', '−110'. Returns int or None."""
    if v is None:
        return None
    s = str(v).replace("−", "-").replace("–", "-").strip()
    m = re.fullmatch(r"([+-]?)(\d{3,5})", s)
    if not m:
        return None
    n = int(m.group(2))
    return -n if m.group(1) == "-" else n


def dec(o):
    return 1 + o / 100 if o > 0 else 1 + 100 / abs(o)


def american(d):
    return round((d - 1) * 100) if d >= 2 else round(-100 / (d - 1))


def prob(v, where):
    try:
        p = float(v)
    except (TypeError, ValueError):
        bad(f"{where}: estimated_probability missing or not a number")
        return None
    if not 0 < p < 1:
        bad(f"{where}: estimated_probability must be between 0 and 1, got {p}")
        return None
    return p


def check_legs(legs, where, n=None):
    if not isinstance(legs, list) or not legs:
        bad(f"{where}: legs must be a non-empty list")
        return None
    if n and len(legs) != n:
        bad(f"{where}: needs exactly {n} legs, has {len(legs)}")
    d = 1.0
    for i, leg in enumerate(legs):
        w = f"{where} leg {i + 1}"
        for k in ("selection", "sport", "game", "market"):
            if not str(leg.get(k, "")).strip():
                bad(f"{w}: missing {k}")
        o = odds(leg.get("odds"))
        if o is None or abs(o) < 100:
            bad(f"{w}: odds '{leg.get('odds')}' are not valid American odds")
            return None
        prob(leg.get("estimated_probability"), w)
        d *= dec(o)
    return american(d)


def check_sources(lst, where):
    if not isinstance(lst, list) or not lst:
        bad(f"{where}: sources must list at least one page")
        return
    for s in lst:
        if not str(s.get("url", "")).startswith("https://"):
            bad(f"{where}: source url must start with https:// ({s.get('url')})")


try:
    data = json.load(open(path, encoding="utf-8"))
except Exception as e:  # noqa: BLE001
    print(f"FAIL: {path} is not valid JSON: {e}")
    sys.exit(1)

today = datetime.now(ZoneInfo("America/New_York")).strftime("%Y-%m-%d")
if data.get("day") != today:
    bad(f"day must be today's Eastern date {today}, got '{data.get('day')}'")
if not str(data.get("updated", "")).strip():
    bad("updated must say when the picks were made, e.g. '12:15 AM'")

# The Daily Drop
drop = data.get("drop") or {}
for slot, lo, hi, n in (("play", -120, 120, 1), ("homerun", 500, 1000, None), ("lay", None, None, 3)):
    pick = drop.get(slot)
    if not isinstance(pick, dict):
        bad(f"drop.{slot} is missing")
        continue
    total = check_legs(pick.get("legs"), f"drop.{slot}", n)
    if total is not None and lo is not None and not lo <= total <= hi:
        bad(f"drop.{slot}: combined odds {total:+d} must be between {lo:+d} and {hi:+d}")
    if not str(pick.get("reasoning", "")).strip():
        bad(f"drop.{slot}: missing reasoning")
lay = (drop.get("lay") or {}).get("legs") or []
if lay and len({str(l.get("sport", "")).lower() for l in lay}) < 2:
    bad("drop.lay: legs must come from at least two different sports")
check_sources(drop.get("sources"), "drop")

# Locks
locks = (data.get("locks") or {}).get("locks")
if not isinstance(locks, list):
    bad("locks.locks must be a list")
    locks = []
if len(locks) > 20:
    bad(f"locks: at most 20, has {len(locks)}")
seen = set()
for i, x in enumerate(locks):
    w = f"lock {i + 1} ({x.get('player', '?')})"
    for k in ("player", "sport", "prop", "game", "book", "hit"):
        if not str(x.get(k, "")).strip():
            bad(f"{w}: missing {k}")
    o = odds(x.get("odds"))
    if o is None or not -600 <= o <= -200:
        bad(f"{w}: odds '{x.get('odds')}' must be between -200 and -600")
    try:
        hr = float(x.get("hit_rate"))
    except (TypeError, ValueError):
        hr = -1
    if not 0.9 <= hr <= 1:
        bad(f"{w}: hit_rate must be a decimal from 0.90 to 1, got {x.get('hit_rate')}")
    key = (str(x.get("player", "")).lower(), str(x.get("prop", "")).lower())
    if key in seen:
        bad(f"{w}: duplicate of an earlier lock")
    seen.add(key)
if locks:
    check_sources((data.get("locks") or {}).get("sources"), "locks")

# Top edges
edges = (data.get("edges") or {}).get("edges")
if not isinstance(edges, list):
    bad("edges.edges must be a list")
    edges = []
if not 10 <= len(edges) <= 20:
    bad(f"edges: need 10 to 20, has {len(edges)}")
for i, x in enumerate(edges):
    w = f"edge {i + 1} ({x.get('selection', '?')})"
    for k in ("selection", "sport", "game", "market", "book", "reason"):
        if not str(x.get(k, "")).strip():
            bad(f"{w}: missing {k}")
    o = odds(x.get("odds"))
    p = prob(x.get("estimated_probability"), w)
    if o is None:
        bad(f"{w}: odds '{x.get('odds')}' are not valid")
    elif p is not None and p - 1 / dec(o) > 0.15:
        bad(f"{w}: edge of {100 * (p - 1 / dec(o)):.1f} pts is unrealistically large; recheck it")
if edges:
    check_sources((data.get("edges") or {}).get("sources"), "edges")

if problems:
    print(f"FAIL: {len(problems)} problem(s) in {path}")
    for p in problems:
        print(" -", p)
    sys.exit(1)
print(f"OK: {path} is valid for {today} ({len(locks)} locks, {len(edges)} edges)")
