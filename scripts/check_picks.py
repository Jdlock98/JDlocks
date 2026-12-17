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

args = [a for a in sys.argv[1:] if not a.startswith("--")]
ONLY_LOCKS = "--only-locks" in sys.argv  # morning locks refresh checks just the locks section
path = args[0] if args else "data/picks.json"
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


BOOKS = ("draftkings", "fanduel", "betmgm", "caesars", "espn bet", "thescore bet", "fanatics", "betrivers", "hard rock", "bet365")


def check_book(x, where):
    """Prices must come from a licensed US sportsbook, not prediction markets, offshore books or consensus numbers."""
    raw = str(x.get("book", "")).strip()
    names = [n.strip().lower() for n in raw.replace("&", "/").replace(",", "/").split("/") if n.strip()]
    if not names:
        bad(f"{where}: missing book")
        return
    for n in names:
        if not any(n.startswith(bk) or bk in n for bk in BOOKS):
            bad(f"{where}: book '{n}' is not an allowed US sportsbook (use DraftKings, FanDuel, BetMGM, Caesars, ESPN BET, Fanatics, BetRivers, Hard Rock Bet or bet365)")


def check_date(x, where):
    if str(x.get("date", ""))[:10] != today:
        bad(f"{where}: date must be today's Eastern date {today}, got '{x.get('date')}' (check the schedule; search results often show yesterday's games)")


def check_legs(legs, where, n=None):
    if not isinstance(legs, list) or not legs:
        bad(f"{where}: legs must be a non-empty list")
        return None
    if n and len(legs) != n:
        bad(f"{where}: needs exactly {n} legs, has {len(legs)}")
    d = 1.0
    for i, leg in enumerate(legs):
        w = f"{where} leg {i + 1}"
        check_date(leg, w)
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
if ONLY_LOCKS:
    drop = None
for slot, lo, hi, n in (() if drop is None else (("play", -120, 120, 1), ("homerun", 500, 1000, None), ("lay", None, None, 3))):
    pick = drop.get(slot)
    if not isinstance(pick, dict):
        bad(f"drop.{slot} is missing")
        continue
    check_book(pick, f"drop.{slot}")
    total = check_legs(pick.get("legs"), f"drop.{slot}", n)
    if total is not None and lo is not None and not lo <= total <= hi:
        bad(f"drop.{slot}: combined odds {total:+d} must be between {lo:+d} and {hi:+d}")
    if not str(pick.get("reasoning", "")).strip():
        bad(f"drop.{slot}: missing reasoning")
lay = [] if drop is None else ((drop.get("lay") or {}).get("legs") or [])
if lay and len({str(l.get("sport", "")).lower() for l in lay}) < 2:
    bad("drop.lay: legs must come from at least two different sports")
if drop is not None:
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
    check_date(x, w)
    check_book(x, w)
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
edges = [] if ONLY_LOCKS else (data.get("edges") or {}).get("edges")
if not isinstance(edges, list):
    bad("edges.edges must be a list")
    edges = []
if not ONLY_LOCKS and not 10 <= len(edges) <= 20:
    bad(f"edges: need 10 to 20, has {len(edges)}")
for i, x in enumerate(edges):
    w = f"edge {i + 1} ({x.get('selection', '?')})"
    check_date(x, w)
    check_book(x, w)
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

# Hands-free
hf = data.get("handsfree")
if ONLY_LOCKS:
    hf = {"singles": None}
elif not isinstance(hf, dict):
    bad("handsfree section is missing")
    hf = {}
singles = {str(x.get("target", "")).replace("\u2212", "-"): x for x in hf.get("singles") or []}
for t in (() if ONLY_LOCKS else ("-110", "+100", "+150", "+200", "+300")):
    x = singles.get(t)
    if not x:
        bad(f"handsfree.singles: missing target {t}")
        continue
    check_book(x.get("pick") or {}, f"handsfree single {t}")
    total = check_legs((x.get("pick") or {}).get("legs"), f"handsfree single {t}", 1)
    if total is not None and abs(dec(total) / dec(odds(t)) - 1) > 0.12:
        bad(f"handsfree single {t}: odds {total:+d} are too far from the target")
    if not str((x.get("pick") or {}).get("reasoning", "")).strip():
        bad(f"handsfree single {t}: missing reasoning")
parl = {str(x.get("legs_count")): x for x in hf.get("parlays") or []}
for n in (() if ONLY_LOCKS else ("2", "3", "4")):
    x = parl.get(n)
    if not x:
        bad(f"handsfree.parlays: missing {n}-leg parlay")
        continue
    check_book(x.get("pick") or {}, f"handsfree {n}-leg parlay")
    check_legs((x.get("pick") or {}).get("legs"), f"handsfree {n}-leg parlay", int(n))
plans = {(str(x.get("amount")), str(x.get("mix", "")).lower()): x for x in hf.get("plans") or []}
for amt in (() if ONLY_LOCKS else ("25", "50", "100")):
    for mix in ("safe", "balanced", "aggressive"):
        w = f"handsfree plan ${amt} {mix}"
        x = plans.get((amt, mix))
        if not x:
            bad(f"{w}: missing")
            continue
        bets = x.get("bets") or []
        if not 3 <= len(bets) <= 6:
            bad(f"{w}: needs 3 to 6 bets, has {len(bets)}")
        try:
            stakes = [float(b.get("stake")) for b in bets]
        except (TypeError, ValueError):
            bad(f"{w}: every bet needs a numeric stake")
            continue
        if abs(sum(stakes) - float(amt)) > 0.01:
            bad(f"{w}: stakes add up to {sum(stakes):.2f}, must be exactly {amt}")
        cap = 0.40 if mix == "safe" else 0.35
        if stakes and max(stakes) > float(amt) * cap + 0.001:
            bad(f"{w}: one bet is over {int(cap * 100)}% of the amount")
        for k, b in enumerate(bets):
            check_legs(b.get("legs"), f"{w} bet {k + 1}")
            check_book(b, f"{w} bet {k + 1}")
            if b.get("risk") not in ("Low", "Medium", "High"):
                bad(f"{w} bet {k + 1}: risk must be Low, Medium or High")
if hf and not ONLY_LOCKS:
    check_sources(hf.get("sources"), "handsfree")

if problems:
    print(f"FAIL: {len(problems)} problem(s) in {path}")
    for p in problems:
        print(" -", p)
    sys.exit(1)
print(f"OK: {path} is valid for {today} ({len(locks)} locks, {len(edges)} edges)")
