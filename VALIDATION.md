# VALIDATION — Undervisited Radar (acct1)

Grader: kit checker `examples/reference/checker/pack/main.ts` (same code the
server grader runs) + `makefun grade-local --kit <kit> --bot <workdir>
--driver process --worktree`. Both agree.

## Grade-local (dev, 13 cases, 100 points)
- **Score 60 / 100, 8 / 13 cases passed.**
- `result_sha256: dbe17f47c4dc3f8873eb1ae3ba7625b662ace3ac8babd10be55a7cf9c8f6f512`
- Size: 12.629 bytes, 3 files, compressed 4.300,033 bytes (limit 1 MiB).
- Eligibility notes from grade-local are only `no_transcripts` +
  `cost_unpriced` (expected locally; the submit carries the live recording).
- All 13 cases run OK; two runs byte-identical; all 13 in ~0,06 s total
  (limit 2 s per case).

Per-case checker scores (bar 0,4; ex1 bar 1,0):

| case | type | score | pass | picks | breakouts |
|------|------|-------|------|-------|-----------|
| ex1  | example | 1,0000 | yes | 1 | 1 |
| p01  | quiet | 0,2346 | no | 3 | 2 |
| p02  | quiet | 0,0000 | no | 3 | 2 |
| p03  | quiet | 0,7039 | yes | 3 | 3 |
| p04  | normal | 0,3392 | no | 3 | 5 |
| p05  | quiet | 0,6367 | yes | 3 | 4 |
| p06  | normal | 0,4483 | yes | 3 | 7 |
| p07  | viral | 0,3031 | no | 10 | 15 |
| p08  | viral | 0,4537 | yes | 10 | 14 |
| p09  | viral | 0,1396 | no | 10 | 16 |
| p10  | none | 1,0000 | yes | 0 | 0 |
| p11  | none | 1,0000 | yes | 0 | 0 |
| p12  | none | 1,0000 | yes | 0 | 0 |

## Held-out validation (skill: prediction_bounty_held_out_validation)
Windows: WA = odd practice snapshots (p01, p03, p05, p07, p09, p11),
WB = even (p02, p04, p06, p08, p10, p12). Weights were selected by
combined held-out performance (no version was chosen from the pooled
practice score alone). A second split with different boundaries
(first half p01–p06 vs. second half p07–p12) was checked too.

| window | points (of 48) | avg score | cases passed |
|--------|------|-----------|------|
| WA odd | 24 | 0,503 | 3/6 |
| WB even | 32 | 0,540 | 4/6 |
| HALF1 p01–p06 | 24 | 0,394 | 3/6 |
| HALF2 p07–p12 | 32 | 0,649 | 4/6 |

By week type (final config): quiet 16/32 (2/4 passed), normal 8/16 (1/2),
viral 8/24 (1/3), none 24/24 (3/3). Viral weeks are the weakest — in a viral
week everything grows, so relative-growth signals are noisier; the
no-breakout detector is perfect on practice (3/3 detected, 0 false empties).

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
| **FINAL (this entry)** | **24 / 0,503** | **32 / 0,540** | **60 / 0,558** |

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

## Known misses / limits
- p02 scores 0: both breakouts are a 4-day-old launch and a steady grower
  ranked 12th — the launch is indistinguishable from spikes at that age.
- 16/68 practice breakouts are flat at the snapshot and rise only later;
  no snapshot signal predicts them.
- Viral precision is the main open gap (1/3 practice viral weeks passed).
- Final hidden set has different bars (0,2/0,4/0,6) and 17 tests; dev bars
  are all 0,4 (ex1: 1,0). Expected hidden performance is proportional to
  the held-out averages above, not to the pooled 60.
