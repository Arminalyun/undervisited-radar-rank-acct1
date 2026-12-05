# Undervisited Radar — Rank the Next Roblox Breakout

[![make.fun](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/Arminalyun/undervisited-radar-rank-acct1/rank.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/Arminalyun/undervisited-radar-rank-acct1/reward.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

Entry for the make.fun bounty
[Undervisited Radar: Rank the Next Roblox Breakout](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4).

## What it does

`main.py` (Python 3.13, standard library only) reads a snapshot of Roblox game
records and writes a ranked shortlist of at most 10 game ids — the games under
25,000 total visits most likely to pass 100,000 visits within the following
30 days. It reads every `*.in` file in the input directory (named by the
`MAKEFUN_INPUT_DIR` environment variable, default `/input`) and writes one
`<id>.out` file per case to the output directory (`MAKEFUN_OUTPUT_DIR`,
default `/output`).

## Method

A linear score over spike-robust median features, plus week-type detection
from the platform drift of established games, which sets the list length:

- `score = 1.5 * growth + 2.0 * level + 0.25 * session - 1.0 * spike_penalty`
  - `growth`: log growth of the median of the last 5 days vs. the 5 days
    before that (medians, not means — a 1–2 day spike cannot fake growth).
  - `level`: log of the robust recent rate vs. the daily visits still needed
    to reach 100k.
  - `session`: average session length, a noisy staying-power signal.
  - `spike_penalty`: explicit penalty when the recent max dwarfs the earlier
    median; a game with no baseline history is treated as a spike suspect.
- Week type from the median last3/first3 ratio of established games
  (visits >= 25,000): no-breakout week -> empty list (scores 1, any pick
  scores 0); viral week -> 10 picks; quiet/normal week -> 3 picks.
- Deterministic, no network, runs all 13 dev cases in ~0.06 s total
  (limit is 2 s per case).

## Development score

`makefun grade-local --driver process`: **60 / 100 points, 8 / 13 cases passed**
(ex1, p03, p05, p06, p08, p10, p11, p12). Held-out validation (two disjoint
windows, odd vs. even practice snapshots): 24 points on the odd window,
32 on the even window — beating every naive baseline (empty list, most
recent-day visits, most total visits, raw 7-day growth) on both windows.
Details: `VALIDATION.md`. Research notes: `RESEARCH.md`, `STRATEGY.md`.
