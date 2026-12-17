# JDLock daily update

These are the instructions for the scheduled task that refreshes JDLock every morning so the new picks are live by 10 AM Eastern. The site's day runs from 10 AM to 10 AM. It rewrites one file, `data/picks.json`, checks it, and pushes it. GitHub Pages then puts it live within a minute or two.

## Steps

1. Work out today's date in US Eastern time (`TZ=America/New_York date +%F`). Every pick is for games or matches on that date that have not started yet.
2. **Prices must come from licensed US sportsbooks only:** DraftKings, FanDuel, BetMGM, Caesars, ESPN BET, Fanatics, BetRivers, Hard Rock Bet or bet365. Never use prediction markets (Kalshi, Polymarket, Novig and the like), offshore books (BUSR, Bovada, BetOnline and the like), or "consensus" or model numbers from pick sites as the price. Pick sites are fine for research, but the odds you publish must be a real line at a named book, ideally confirmed on that book's page or ESPN's odds pages (https://www.espn.com/nba/odds, /nhl/odds, /nfl/odds, /mens-college-basketball/odds, which show DraftKings lines). Every pick, lock, edge and plan bet names exactly one of those books in `book`. If a parlay's legs are priced at different books, price the whole parlay at one book.
3. **Check every player and game:** before using a player prop, confirm on the team's current roster or the league's injury report that the player is on one of the two teams in that game and is expected to play. Write `game` as "Away at Home" using the real matchup from today's schedule. Never mix up which team a player is on.
4. Research with web search. Take your time and use many sources, not one: BettingPros (prop odds, projections and hit rates), Action Network, Covers, OddsShark, Rotowire, Props.cash, Outlier, Linemate, StatMuse, ESPN and league game logs, and the sportsbooks' own pages (DraftKings, FanDuel, BetMGM, Caesars). Cover every sport in season: NBA, NFL, NHL, MLB, college basketball, college football, soccer, UFC, tennis, golf, boxing, cricket, darts, rugby, esports, motorsports and anything else with events today. Check injury reports. Use the best available price for each leg and name the book.
5. Only use games or matches scheduled for today's Eastern date that have not started yet. Search results often show yesterday's games, so confirm each game's date on a schedule page (ESPN, the league site or the sportsbook) and put it in the `date` field. Give `start_time` as a clock time like `7:30 PM ET` so the site can hide games once they start.
6. For every leg, estimate the true probability it wins from matchup, injuries, form, rest, usage and line movement. Be realistic: most real edges are a few points.
7. Write `data/picks.json` in exactly the format below.
8. Run `python3 scripts/check_picks.py`. If it prints FAIL, fix every problem it lists and run it again. Never commit a file that fails.
9. Commit with the message `Picks for YYYY-MM-DD` and push to `main`.

Locks: BettingPros, Props.cash, Linemate and Outlier list player hit rates over the last 10 and 20 games; start there and check them against game logs. Lower alternate lines on stars (for example over 3.5 rebounds for a 9-rebound player) at -200 to -600 are often where locks are. Aim for at least 10. If fewer truly qualify, list only the ones that do; never loosen the rules to fill the list.

## What goes in each section

- **drop.play** (Play of the Day): one single bet priced from -120 to +120 that you like most today.
- **drop.homerun** (Home Run): a bet whose odds land from +500 to +1000. It can be one long shot or a small parlay. Pick the one with the best real chance at those odds.
- **drop.lay** (Lay of the Day): your favorite 3-leg parlay, with legs from at least two different sports and different games.
- **locks**: up to 20 player props priced from -200 to -600 whose exact line (same stat, number and side) hit in at least 90% of the player's last 10 or last 20 games, checked against game logs. Leave out anyone out, doubtful or questionable. Sort by hit rate, highest first.
- **handsfree**: ready-made picks for the Hands-free tab. Reuse your research above; every leg still needs real current odds and a book.
  - `singles`: one entry for each target price `-110`, `+100`, `+150`, `+200`, `+300`. Each is the best single bet (exactly 1 leg) whose odds are within about 12% of the target in decimal terms (for example +150 means roughly +130 to +180).
  - `parlays`: one entry for each size 2, 3 and 4 legs. Each is your best parlay of exactly that many legs, legs from different games.
  - `plans`: nine bankroll plans, one for each amount ($25, $50, $100) and style (Safe, Balanced, Aggressive). Each plan has 3 to 6 bets (straight bets or parlays of 2 to 4 legs) whose stakes add up exactly to the amount, with no single bet over 35% of it (over 40% for Safe). Safe plans put most money on bets you estimate win about 65% or more; Balanced mixes; Aggressive adds parlays and long shots but still sizes the biggest stakes on the best-value bets. Give every bet a risk of Low, Medium or High and a one-sentence reason.
- **edges**: the 10 to 20 single legs across all sports, any odds and any market, where your estimated probability beats the probability implied by the odds by the most. Sort from biggest edge to smallest, using different games where possible.

## Format

Every leg, lock and edge has a `date` (the game's Eastern date, which must be today) and a clock-time `start_time`. `odds` are American odds as strings ("+150", "-110"). `estimated_probability` and `hit_rate` are decimals between 0 and 1. `updated` is the Eastern time the picks were made. Every `sources` list holds the pages you actually used, each with an https URL.

```json
{
  "day": "2026-12-16",
  "updated": "12:15 AM",
  "drop": {
    "play": {
      "legs": [{"selection": "Nuggets -2.5", "sport": "NBA", "game": "Nuggets at Trail Blazers", "date": "2026-12-16", "start_time": "10:00 PM ET", "market": "Spread", "odds": "-104", "estimated_probability": 0.55}],
      "book": "DraftKings",
      "reasoning": "Two or three plain sentences on why."
    },
    "homerun": {"legs": [...], "book": "", "reasoning": ""},
    "lay": {"legs": [3 legs], "book": "", "reasoning": ""},
    "sources": [{"title": "Page title", "url": "https://..."}]
  },
  "locks": {
    "locks": [{"player": "", "team": "", "sport": "NBA", "prop": "Over 3.5 rebounds", "game": "Away at Home", "date": "2026-12-16", "start_time": "8:00 PM ET", "odds": "-350", "book": "FanDuel", "hit": "19/20", "hit_rate": 0.95, "games": 20}],
    "sources": [{"title": "", "url": "https://..."}],
    "note": "One short line, e.g. props not posted yet for late games."
  },
  "edges": {
    "edges": [{"selection": "", "sport": "", "game": "", "date": "2026-12-16", "start_time": "7:00 PM ET", "market": "Moneyline", "odds": "-115", "book": "", "estimated_probability": 0.58, "reason": "One short sentence."}],
    "sources": [{"title": "", "url": "https://..."}],
    "note": ""
  },
  "handsfree": {
    "singles": [{"target": "+150", "pick": {"legs": [1 leg], "book": "", "risk": "Medium", "reasoning": ""}}],
    "parlays": [{"legs_count": 3, "pick": {"legs": [3 legs], "book": "", "risk": "High", "reasoning": ""}}],
    "plans": [{"amount": 50, "mix": "Balanced", "bets": [{"stake": 20, "legs": [...], "book": "", "risk": "Low", "reason": ""}], "note": "One short line about the plan."}],
    "sources": [{"title": "", "url": "https://..."}]
  }
}
```

The `sport` value for locks must match one of the site's sport menu names exactly (for example "NBA", "NFL", "NHL", "MLB", "College basketball", "College football", "Soccer", "Tennis", "Golf", "UFC") so the Locks sport filter works.

