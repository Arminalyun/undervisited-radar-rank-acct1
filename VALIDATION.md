# VALIDATION — Undervisited Radar (acct1)

Grader: kit checker `examples/reference/checker/pack/main.ts` (same code the
server grader runs) + `makefun grade-local --kit <kit> --bot <workdir>
--driver process --worktree`. Both agree.

## Grade-local (dev, 13 cases, 100 points)
- **V2 — Score 84 / 100, 11 / 13 cases passed.**
- `result_sha256: 078afda472de72b42c12b1b6f6ce974f9ebd8a07676b3f5ef24efa03539fdb4b`
- Two runs byte-identical; all 13 in ~0,06 s total (limit 2 s per case).
- V1 was 60 / 100, 8 / 13. V2 beats V1 on BOTH held-out windows and on the
  HALF1/HALF2 split (40/48 each), so it is accepted as the resubmission
  candidate. Week-type detection unchanged (none 3/3 still perfect).

Per-case checker scores (bar 0,4; ex1 bar 1,0), V2 vs V1:

| case | type | V2 | V1 | picks | breakouts |
|------|------|-------|-------|-------|-----------|
| ex1  | example | 1,0000 | 1,0000 | 1 | 1 |
| p01  | quiet | 0,4693 | 0,2346 | 3 | 2 |
| p02  | quiet | 0,2961 | 0,0000 | 3 | 2 |
| p03  | quiet | 0,7654 | 0,7039 | 3 | 3 |
| p04  | normal | 0,5087 | 0,3392 | 3 | 5 |
| p05  | quiet | 0,6367 | 0,6367 | 3 | 4 |
| p06  | normal | 0,4483 | 0,4483 | 3 | 7 |
| p07  | viral | 0,7183 | 0,3031 | 10 | 15 |
| p08  | viral | 0,6489 | 0,4537 | 10 | 14 |
| p09  | viral | 0,2369 | 0,1396 | 10 | 16 |
| p10  | none | 1,0000 | 1,0000 | 0 | 0 |
| p11  | none | 1,0000 | 1,0000 | 0 | 0 |
| p12  | none | 1,0000 | 1,0000 | 0 | 0 |

## Held-out validation (skill: prediction_bounty_held_out_validation)
Windows: WA = odd practice snapshots (p01, p03, p05, p07, p09, p11),
WB = even (p02, p04, p06, p08, p10, p12). A second split with different
boundaries (first half p01–p06 vs. second half p07–p12) was checked too.

| window | V2 points (of 48) | V2 avg | V1 points | V1 avg |
|--------|------|-----------|-----------|------|
| WA odd | 40 | 0,638 | 24 | 0,503 |
| WB even | 40 | 0,650 | 32 | 0,540 |
| HALF1 p01–p06 | 40 | 0,583 | 24 | 0,394 |
| HALF2 p07–p12 | 40 | 0,733 | 32 | 0,649 |

By week type (V2): quiet 24/32 (3/4 passed), normal 16/16 (2/2),
viral 16/24 (2/3), none 24/24 (3/3). Viral is still the weakest type
(p09 0,2369: 4 of its 16 breakouts are 1-day launches, unreachable;
3 more are flat late risers), but it improved from 8/24 to 16/24.

## V2 round — variants tried and rejected on held-out grounds
- Fade last-2 median (instead of last day): worse than last-1 (dev 76 at
  w=1,5; only reaches 84 at w>=2,0 with lower WA avg).
- Signed fade term `w * log(fade/0.9)` without cap: w=1,0 gives dev 84
  avg 0,643, but w>=1,5 COLLAPSES to dev 28 — tiny-baseline games with
  huge fade explode the score. Hinge + capped rise is the safe form.
- List length K_MID 4 or 5: WA drops (p01/p03 fall below bar). K_MID=3 kept.
- Session weight 0: avg rises to 0,680 but p06 (normal) collapses
  0,45 -> 0,27 — session is real signal there. Kept 0,25.
- Young-launch slope bonus (log-linear slope, npts 3-4, w=3,0): +0,006 avg
  but only moves ONE game (p08 g71577) — single-case knife-edge, dropped.
- Young-growth (first/second half median) for npts<=4: no change at all.
- Young spike penalty from within-window max/min (instead of baseline
  jump): dev 68, WB 24 — letting young games in floods ranks. Rejected.
- Viral-specific fade weight (2,5–4,0): no change at all (already saturated).
- Level weight 2,5 WITHOUT fade/rise: dev 52 — the level rise only pays
  off together with the fade term.
- Rise weight 1,5: p02 passes (0,47) but p04 fails (0,34). Kept 1,0.

## Mock-judge vs. baselines (RULES "programs written to be wrong")
Baselines: (a) empty list every week, (b) 10 games with most visits on the
last day, (c) 10 eligible games with most total visits, (d) 10 games with
largest 7-day growth, no spike penalty. Dev points / avg score:

| ranker | WA odd | WB even | ALL 13 |
|--------|--------|---------|--------|
| (a) empty | 8 / 0,167 | 16 / 0,333 | 24 / 0,231 |
| (b) last-day top10 | 0 / 0,054 | 0 / 0,074 | 4 / 0,136 |
| (c) total-visits top10 | 0 / 0,045 | 0 / 0,047 | 4 / 0,119 |
| (d) growth7 top10 | 0 / 0,047 | 0 / 0,050 | 4 / 0,121 |
| **V1 (this entry)** | **24 / 0,503** | **32 / 0,540** | **60 / 0,558** |
| **V2 (this entry)** | **40 / 0,638** | **40 / 0,650** | **84 / 0,671** |

The entry beats every baseline on BOTH held-out windows, not only pooled.

## Versions rejected on held-out grounds
- v1 linear score with raw log-growth `log((last3+40)/(first3+40))`: 28 pts
  pooled; top picks were recent launches / fading spikes.
- Projection ranker (log-linear slope, 30-day compounding): 28 pts pooled.
- OLS regression on log future visits: held-out A->B 16 pts, B->A 8 pts.
- Logistic regression on the breakout label: held-out A->B 24 pts,
  B->A 8 pts (binary label too sparse: 68 positives).
- v5 (nonzero-day medians, spike penalty gated off for young games): 28 pts
  pooled — letting young games in floods the top ranks with spikes.
- v6-separate (separate score for young games): 48 pts pooled.
- v4/v6-cap (this entry): 60 pts pooled, best on both held-out windows.

## Known misses / limits (V2)
- p02 scores 0,2961 (1 hit at rank 2): the other breakout is the 4-day-old
  launch g245 — rescuing it needs a young-game redesign that was tried and
  REJECTED on held-out grounds (dev 68, WB 24). The launch is
  indistinguishable from spikes at that age; accepted as a partial miss.
- p09 scores 0,2369 (3 hits): 4 of its 16 breakouts are 1-day launches
  (unpredictable by construction) and 3 more are flat late risers.
- 16/68 practice breakouts are flat at the snapshot and rise only later;
  no snapshot signal predicts them.
- Viral precision improved (2/3 practice viral weeks passed, 16/24 pts)
  but remains the weakest type.
- Final hidden set has different bars (0,2/0,4/0,6) and 17 tests; dev bars
  are all 0,4 (ex1: 1,0). Expected hidden performance is proportional to
  the held-out averages above, not to the pooled 84.
