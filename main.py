"""Undervisited Radar: rank the Roblox games most likely to break out.

Reads every ``*.in`` snapshot in the input directory and writes a ranked
shortlist of at most 10 game ids per snapshot to the output directory, one
``<id>.out`` file per ``<id>.in`` file. The directories come from the
MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR environment variables the grader sets
(``/input`` and ``/output`` inside its container), or from the two optional
command-line arguments.

Method (see STRATEGY.md): a linear score over spike-robust median features
(median of the last 5 days, growth of that median, level vs. the visits still
needed to reach 100k, session length, minus an explicit spike penalty), plus
two shape terms on the last day against the recent median level: a fade
penalty (a last day far below the median means the spike already spent
itself) and a capped rise bonus (a last day well above the median means late
acceleration). Week-type detection from the platform drift of established
games sets the list length: empty for a no-breakout week, 10 for a viral
week, 3 else.

Standard library only. Deterministic: ties break by game id. No network.
"""

import json
import math
import os
import sys

W_GROWTH = 1.5
W_LEVEL = 2.5
W_SESSION = 0.25
W_SPIKE = 1.0
# Fade / rise terms (V2): the last day against the recent median level.
# A spike's decay tail inflates the 5-day median while the last day has
# already collapsed; a game still accelerating sits above its median.
W_FADE = 2.0
W_RISE = 1.0
FADE_THR = 0.9
RISE_THR = 1.1

NONE_EST_MED = 0.84
NONE_PLAT = 1.08
VIRAL_EST_MED = 1.20

K_MID = 3
K_VIRAL = 10
ELIGIBLE_VISITS = 25000
BREAKOUT_VISITS = 100000
DAYS_AHEAD = 30


def median(values):
    vals = sorted(values)
    n = len(vals)
    if n == 0:
        return 0.0
    mid = n // 2
    if n % 2:
        return float(vals[mid])
    return (vals[mid - 1] + vals[mid]) / 2.0


def clip(value, low, high):
    return low if value < low else high if value > high else value


def game_features(game):
    """Robust features for one game record."""
    daily = game.get("daily_visits") or []
    n = len(daily)
    last5 = daily[-5:]
    prev5 = daily[max(0, n - 10):n - 5] if n > 5 else []
    r5 = median(last5)
    rprev = median(prev5)
    growth = math.log((r5 + 20.0) / (rprev + 20.0))
    base = daily[:-3] if n > 3 else []
    base_med = median(base)
    last3_max = max(daily[-3:]) if daily else 0
    # No baseline history (median 0) means the surge cannot be shown to be
    # sustained growth, so the game is treated as a spike suspect: dividing
    # by max(1, base_med) makes jump the raw recent max in that case.
    jump = last3_max / max(1.0, base_med)
    spike_pen = max(0.0, math.log(jump) - math.log(3.0)) if jump > 3.0 else 0.0
    npts = sum(1 for d in daily if d > 0)
    # Fade: the last day against the median of the nonzero days in the
    # last five. A spike's decay tail inflates r5 while the last day has
    # already fallen back (fade 0.3-0.6); a sustained grower sits at or
    # above its recent level (fade ~1.0-2.0). For 1-2 day games the median
    # of the active days is the day itself, so fade is neutral (1.0).
    last5_nonzero = [d for d in last5 if d > 0]
    r5_nz = median(last5_nonzero) if last5_nonzero else 0.0
    fade = (daily[-1] / r5_nz) if r5_nz > 0 else 1.0
    return {
        "r5": r5,
        "growth": growth,
        "spike_pen": spike_pen,
        "fade": fade,
        "npts": npts,
        "visits": game.get("visits", 0),
        "favshare": game.get("favorites", 0) / max(1, game.get("visits", 1)),
        "session": game.get("avg_session_min", 0.0),
    }


def game_score(feat):
    growth = clip(feat["growth"], -1.0, 1.0)
    pen = feat["spike_pen"]
    if feat["npts"] <= 4:
        # A 1-4 day history cannot prove a spike, nor a trend: cap both terms.
        growth = min(growth, 0.5)
        pen = min(pen, 1.0)
    need_day = (BREAKOUT_VISITS - feat["visits"]) / float(DAYS_AHEAD)
    level = math.log1p(feat["r5"] / max(1.0, need_day))
    level = min(level, 2.0)
    session = clip((feat["session"] - 13.0) / 8.0, -1.0, 1.5)
    score = (W_GROWTH * growth + W_LEVEL * level
             + W_SESSION * session - W_SPIKE * pen)
    # Fade: a game whose last day has already fallen well below its
    # recent median is a spent spike, not a grower (practice: fade < 0.9
    # holds ~0 breakouts in 600+ games). Rise: a last day well above the
    # recent median is late acceleration; the bonus is capped so a tiny
    # baseline cannot explode the score.
    fade = feat["fade"]
    if fade < FADE_THR:
        score -= W_FADE * math.log(FADE_THR / fade)
    elif fade > RISE_THR:
        score += W_RISE * min(math.log(fade / RISE_THR), 1.0)
    return score


def week_type(games):
    """Classify the snapshot week from platform drift.

    Returns 'none' (no breakouts expected), 'viral', or 'mid'.
    """
    established = [g for g in games if g.get("visits", 0) >= ELIGIBLE_VISITS]
    ratios = []
    for game in established:
        daily = game.get("daily_visits") or []
        first3 = sum(daily[:3])
        last3 = sum(daily[-3:])
        if first3 > 0:
            ratios.append(last3 / first3)
    est_med = median(ratios) if ratios else 1.0
    ndays = len(games[0].get("daily_visits") or []) if games else 0
    plat = 1.0
    if ndays >= 6:
        day_totals = [sum(g.get("daily_visits", [0] * ndays)[d] for g in games)
                      for d in range(ndays)]
        first_avg = sum(day_totals[:3]) / 3.0
        last_avg = sum(day_totals[-3:]) / 3.0
        if first_avg > 0:
            plat = last_avg / first_avg
    if est_med < NONE_EST_MED and plat < NONE_PLAT:
        return "none"
    if est_med > VIRAL_EST_MED:
        return "viral"
    return "mid"


def rank_snapshot(snapshot):
    games = snapshot.get("games") or []
    kind = week_type(games)
    if kind == "none":
        return []
    eligible = [g for g in games if g.get("visits", 0) < ELIGIBLE_VISITS]
    scored = []
    for game in eligible:
        feat = game_features(game)
        scored.append((game_score(feat), str(game.get("id"))))
    # Highest score first; game id breaks ties deterministically.
    scored.sort(key=lambda item: (-item[0], item[1]))
    limit = K_VIRAL if kind == "viral" else K_MID
    return [gid for _, gid in scored[:limit]]


def process_file(in_path, out_path):
    with open(in_path, "r", encoding="utf-8") as handle:
        snapshot = json.load(handle)
    ranked = rank_snapshot(snapshot)
    with open(out_path, "w", encoding="utf-8") as handle:
        json.dump({"ranked": ranked}, handle)
        handle.write("\n")


def main(argv):
    # The grader names the mounts through MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR
    # (absolute /input and /output inside its container, host directories under
    # the process driver). Command-line arguments override the environment.
    input_dir = argv[1] if len(argv) > 1 else (
        os.environ.get("MAKEFUN_INPUT_DIR")
        or os.environ.get("RADAR_INPUT_DIR", "/input"))
    output_dir = argv[2] if len(argv) > 2 else (
        os.environ.get("MAKEFUN_OUTPUT_DIR")
        or os.environ.get("RADAR_OUTPUT_DIR", "/output"))
    os.makedirs(output_dir, exist_ok=True)
    names = sorted(name for name in os.listdir(input_dir) if name.endswith(".in"))
    for name in names:
        stem = name[:-3]
        process_file(os.path.join(input_dir, name),
                     os.path.join(output_dir, stem + ".out"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
