"""
Regenerate every published number for study 006 from the released dataset alone.

Reads dataset/asked_ai_money_videos.csv (the identified, public row data) and
writes the aggregates/ CSVs that back every chart and stat in the report. No prod,
no external calls — a replicator runs this against the committed CSV and must
reproduce the published numbers exactly.

  python build_aggregates.py

Study type: observational format census. The dataset is the full set of YouTube
videos we could find using the "I asked <AI> to make me money" title format,
each scored against its own channel's prior long-form median (where a baseline
exists). This script computes:
  - the outcome distribution over scoreable videos (>=1 prior peer), with
    robustness cuts at >=5 and >=20 prior peers,
  - the zero-baseline exhibit (channels whose format video had no prior catalog),
  - the population base-rate benchmark table (committed constants, sourced once
    from the warehouse; see methodology.md for the query and N).
"""
from __future__ import annotations

import csv
import math
import re
from pathlib import Path
from statistics import median


def _norm(t: str) -> str:
    return re.sub(r"[^a-z0-9 ]", "", t.lower()).strip()


def is_exact_title(t: str) -> bool:
    """Verbatim screenshot title: 'I Asked <AI> (To) Make Me As Much Money As Possible'."""
    n = _norm(t)
    return bool(re.fullmatch(r"i asked (claude|claude ai|chatgpt|chat gpt|ai|an ai|gpt) (to )?make me as much money as possible", n))


def is_core_phrase(t: str) -> bool:
    """Contains the exact core phrase (allows AI swap + trailing words)."""
    n = _norm(t)
    return "make me as much money as possible" in n and "i asked" in n


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Wilson score 95% CI for a proportion (well-behaved at small n / near 0/1)."""
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    denom = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = (z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / denom
    return (round(100 * (center - half), 1), round(100 * (center + half), 1))

HERE = Path(__file__).resolve().parent
DATASET = HERE / "dataset" / "asked_ai_money_videos.csv"
AGG = HERE / "aggregates"
AGG.mkdir(exist_ok=True)

THRESHOLDS = [2, 3, 5, 10, 20]
PEER_FLOORS = [("all_ge1", 1), ("ge5", 5), ("ge20", 20)]


def load_rows() -> list[dict]:
    with DATASET.open() as f:
        return list(csv.DictReader(f))


def pct(xs: list[float], p: float) -> float:
    if not xs:
        return 0.0
    s = sorted(xs)
    return s[min(len(s) - 1, int(p / 100 * len(s)))]


def distribution(rows: list[dict], min_peers: int) -> dict:
    mults = [
        float(r["multiplier"])
        for r in rows
        if r["multiplier"] != "" and int(r["n_prior_peers"]) >= min_peers
    ]
    n = len(mults)
    kb = sum(m < 1 for m in mults)
    out = {
        "n": n,
        "median": round(median(mults), 3) if n else None,
        "p25": round(pct(mults, 25), 3) if n else None,
        "p75": round(pct(mults, 75), 3) if n else None,
        "max": round(max(mults), 2) if n else None,
        "pct_below_1x": round(100 * kb / n, 1) if n else None,
        "ci_below_1x": wilson(kb, n) if n else None,
    }
    for t in THRESHOLDS:
        k = sum(m >= t for m in mults)
        out[f"n_ge_{t}x"] = k
        out[f"pct_ge_{t}x"] = round(100 * k / n, 1) if n else None
        out[f"ci_ge_{t}x"] = wilson(k, n) if n else None
    return out


def main() -> None:
    rows = load_rows()
    scoreable = [r for r in rows if r["multiplier"] != ""]
    zero = [r for r in rows if r["multiplier"] == ""]

    # 1. Outcome distribution + robustness cuts, with Wilson 95% CIs.
    with (AGG / "outcome_distribution.csv").open("w", newline="") as f:
        w = csv.writer(f)
        header = ["peer_floor", "n", "median", "p25", "p75", "max", "pct_below_1x", "ci_below_1x_lo", "ci_below_1x_hi"]
        for t in THRESHOLDS:
            header += [f"pct_ge_{t}x", f"ci_ge_{t}x_lo", f"ci_ge_{t}x_hi"]
        w.writerow(header)
        for name, floor in PEER_FLOORS:
            d = distribution(rows, floor)
            row = [name, d["n"], d["median"], d["p25"], d["p75"], d["max"], d["pct_below_1x"], d["ci_below_1x"][0], d["ci_below_1x"][1]]
            for t in THRESHOLDS:
                row += [d[f"pct_ge_{t}x"], d[f"ci_ge_{t}x"][0], d[f"ci_ge_{t}x"][1]]
            w.writerow(row)

    # 1a. Definition sensitivity. The format's measured strength depends entirely
    #     on how literally you define it. The broadest cut (everyone who adapted
    #     the "I asked AI to make/save money" idea to their channel — what the
    #     advice actually tells you to do) is the headline. The verbatim-title cut
    #     looks far stronger, but (a) it's a tiny, selection-biased slice of
    #     creators sophisticated enough to ride the exact trending title, and
    #     (b) copying a title byte-for-byte is NOT what "copy the format" means.
    def subset_dist(rows_in, label):
        sc = sorted(float(r["multiplier"]) for r in rows_in if r["multiplier"] != "")
        n = len(sc)
        if not n:
            return None
        ge = lambda t: sum(x >= t for x in sc)  # noqa: E731
        kb = sum(x < 1 for x in sc)
        return {
            "definition": label, "n": n,
            "median": round(median(sc), 2),
            "pct_below_1x": round(100 * kb / n, 1), "ci_below_1x": wilson(kb, n),
            "pct_ge_5x": round(100 * ge(5) / n, 1), "ci_ge_5x": wilson(ge(5), n),
            "pct_ge_10x": round(100 * ge(10) / n, 1), "ci_ge_10x": wilson(ge(10), n),
        }

    DEFS = [
        ("broad: any 'I asked AI to make/save money' (the advice as sold)", lambda r: True),
        ("core phrase 'make me as much money as possible'", lambda r: is_core_phrase(r["title"])),
        ("exact verbatim title", lambda r: is_exact_title(r["title"])),
    ]
    with (AGG / "definition_sensitivity.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["definition", "n", "median", "pct_below_1x", "ci_below_1x_lo", "ci_below_1x_hi",
                    "pct_ge_5x", "ci_ge_5x_lo", "ci_ge_5x_hi", "pct_ge_10x", "ci_ge_10x_lo", "ci_ge_10x_hi"])
        for label, test in DEFS:
            d = subset_dist([r for r in rows if test(r)], label)
            if d:
                w.writerow([d["definition"], d["n"], d["median"], d["pct_below_1x"], d["ci_below_1x"][0], d["ci_below_1x"][1],
                            d["pct_ge_5x"], d["ci_ge_5x"][0], d["ci_ge_5x"][1], d["pct_ge_10x"], d["ci_ge_10x"][0], d["ci_ge_10x"][1]])

    # 1b. Mutually-exclusive multiplier buckets for the page chart (must sum to 100).
    #     Sourced here so the chart can't drift from the data (study-004 lesson).
    sc_mults = sorted(float(r["multiplier"]) for r in rows if r["multiplier"] != "")
    nsc = len(sc_mults)
    BUCKETS = [
        ("Worse than usual (under 1x)", lambda m: m < 1),
        ("About 1x to 2x", lambda m: 1 <= m < 2),
        ("2x to 5x", lambda m: 2 <= m < 5),
        ("5x to 10x", lambda m: 5 <= m < 10),
        ("10x or more", lambda m: m >= 10),
    ]
    with (AGG / "multiplier_buckets.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["bucket", "n", "pct"])
        for label, test in BUCKETS:
            k = sum(test(m) for m in sc_mults)
            w.writerow([label, k, round(100 * k / nsc, 1)])

    # 2. The sorted chart (scoreable videos, by outlier score). Published as-is.
    with (AGG / "chart_scoreable.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["rank", "multiplier", "n_prior_peers", "baseline_basis", "views", "channel", "title"])
        sc = sorted(scoreable, key=lambda r: float(r["multiplier"]), reverse=True)
        for i, r in enumerate(sc, 1):
            w.writerow([i, r["multiplier"], r["n_prior_peers"], r["baseline_basis"], r["views"], r["channel"], r["title"]])

    # 3. Zero-baseline videos split by channel size. "No prior catalog in our
    #    data" conflates two very different things, so we split on subscribers:
    #      - SMALL (<5,000 subs): genuinely new/tiny channels with little/no track
    #        record. This is the real "no magical reach" exhibit — a channel's
    #        early video using the format. Sorted by views (all tiny).
    #      - LARGE (>=5,000 subs): established channels we simply could not
    #        baseline (their long-form fell outside our captured window). NOT a
    #        finding about the format — a data-coverage note. Listed separately so
    #        a big channel's view count is never miscounted as a "flop".
    SMALL_SUB_CEIL = 5000

    def subs_of(r: dict) -> int:
        return int(r["subscribers"]) if r["subscribers"] != "" else 0

    small = sorted((r for r in zero if subs_of(r) < SMALL_SUB_CEIL), key=lambda r: int(r["views"]), reverse=True)
    large = sorted((r for r in zero if subs_of(r) >= SMALL_SUB_CEIL), key=lambda r: int(r["views"]), reverse=True)

    with (AGG / "zero_baseline_small_channels.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["rank", "views", "subscribers", "channel", "title", "published"])
        for i, r in enumerate(small, 1):
            w.writerow([i, r["views"], r["subscribers"], r["channel"], r["title"], r["published"]])

    with (AGG / "unbaselined_large_channels.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["rank", "views", "subscribers", "channel", "title", "published"])
        for i, r in enumerate(large, 1):
            w.writerow([i, r["views"], r["subscribers"], r["channel"], r["title"], r["published"]])

    # 4. Raw-view distribution across ALL 97 (the unbiased census view).
    views = sorted(int(r["views"]) for r in rows)
    with (AGG / "raw_view_distribution.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["stat", "value"])
        w.writerow(["n_videos", len(rows)])
        w.writerow(["n_channels", len({r["channel"] for r in rows})])
        for p in (10, 25, 50, 75, 90):
            w.writerow([f"p{p}_views", pct([float(v) for v in views], p)])
        w.writerow(["max_views", max(views)])
        for lo, hi, lbl in [(0, 1000, "under_1k"), (1000, 10000, "1k_to_10k"), (10000, 100000, "10k_to_100k"), (100000, 10**12, "over_100k")]:
            w.writerow([f"videos_{lbl}", sum(lo <= v < hi for v in views)])

    # 5. Population base-rate benchmark (committed constants; methodology.md has
    #    the definitions + N). Reported TWO ways:
    #      - same_def: views / prior-90d MEDIAN, focal excluded, >=1 prior peer,
    #        on a ~400-channel cross-channel sample (n~25,719). Context only: the
    #        lift baseline is the same-85-channel rate in within_channel_base_rate.csv.
    #      - channel_mean: views / channel MEAN over ~767,000 long-form videos
    #        (channels >=20 long-form/12mo). Reported for continuity with the
    #        promoter tool's apparent denominator; NOT used for the lift (mean<median
    #        denominator makes 10x harder to clear, understating the base rate and
    #        overstating any lift computed against it).
    BASE_RATE = [
        # level, same_def_pct, same_def_one_in_n, channel_mean_pct, channel_mean_one_in_n
        # channel_mean: full population n=767,484 long-form (>=20 lf/12mo). same_def
        # (prior-90d median): ~400-channel sample n~25,719. 2x/50x/100x same_def left
        # blank (not separately sampled; channel_mean is the canonical full-pop table).
        ("2x", None, None, 9.40, 11),
        ("3x", 12.53, 8, 4.99, 20),
        ("5x", 7.15, 14, 2.24, 45),
        ("10x", 3.60, 28, 0.73, 136),
        ("20x", 2.02, 50, 0.21, 467),
        ("50x", None, None, 0.032, 3155),
        ("100x", None, None, 0.0070, 14200),
    ]
    with (AGG / "population_base_rate.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["level", "same_def_pct", "same_def_one_in_n", "channel_mean_pct", "channel_mean_one_in_n", "_source"])
        for lvl, sd, sdn, cm, cmn in BASE_RATE:
            w.writerow([lvl, sd if sd is not None else "", sdn if sdn is not None else "", cm, cmn,
                        "channel_mean full-pop n=767484; same_def ~400-ch sample n~25719; methodology.md"])

    # Console summary.
    # 5b. Repeat attempts: channels that made the format 2+ times. The cleanest
    #     within-creator evidence for "is it repeatable?" — same channel, same
    #     format, multiple tries. One row per attempt, grouped by channel, in
    #     chronological order, with the multiplier per try.
    from collections import defaultdict
    by_ch = defaultdict(list)
    for r in rows:
        by_ch[r["channel"]].append(r)
    repeats = {c: v for c, v in by_ch.items() if len(v) >= 2}
    with (AGG / "repeat_attempts.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["channel", "subscribers", "attempt_no", "published", "multiplier", "n_prior_peers", "views", "title"])
        # order channels by their best multiplier desc, then attempts chronologically
        def best(v):
            ms = [float(x["multiplier"]) for x in v if x["multiplier"] != ""]
            return max(ms) if ms else -1
        for ch in sorted(repeats, key=lambda c: best(repeats[c]), reverse=True):
            vids = sorted(repeats[ch], key=lambda r: r["published"])
            for i, v in enumerate(vids, 1):
                w.writerow([ch, v["subscribers"], i, v["published"][:10], v["multiplier"], v["n_prior_peers"], v["views"], v["title"]])
    # Summary: of channels with 2+ scoreable attempts, how many EVER hit >=5x, and
    # how many hit >=5x on MORE THAN ONE attempt (i.e. repeated the hit)?
    rep_scored = {c: [float(x["multiplier"]) for x in v if x["multiplier"] != ""] for c, v in repeats.items()}
    rep_scored = {c: m for c, m in rep_scored.items() if len(m) >= 2}
    ever5 = sum(any(x >= 5 for x in m) for m in rep_scored.values())
    twice5 = sum(sum(x >= 5 for x in m) >= 2 for m in rep_scored.values())
    with (AGG / "repeat_summary.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["stat", "value"])
        w.writerow(["channels_with_2plus_scoreable_attempts", len(rep_scored)])
        w.writerow(["channels_that_ever_hit_5x", ever5])
        w.writerow(["channels_that_hit_5x_on_2plus_attempts", twice5])

    # 6. The ROI twist: among videos that cleared 10x, what were the ABSOLUTE views?
    #    A big multiplier is not a big payout — this quantifies the disconnect.
    winners = sorted(int(r["views"]) for r in rows if r["multiplier"] != "" and float(r["multiplier"]) >= 10)
    with (AGG / "winner_payouts.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["stat", "value"])
        w.writerow(["n_winners_ge10x", len(winners)])
        w.writerow(["min_views", winners[0] if winners else 0])
        w.writerow(["median_views", winners[len(winners) // 2] if winners else 0])
        w.writerow(["max_views", winners[-1] if winners else 0])

    # Bootstrap CI for the median multiplier (resample videos; seeded for reproducibility).
    import random
    rng = random.Random(42)
    sc = [float(r["multiplier"]) for r in rows if r["multiplier"] != ""]
    boots = sorted(median(rng.choices(sc, k=len(sc))) for _ in range(10000))
    med_lo, med_hi = round(boots[250], 2), round(boots[9750], 2)
    with (AGG / "median_multiplier_ci.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["n", "median", "boot_ci_lo", "boot_ci_hi", "_method"])
        w.writerow([len(sc), round(median(sc), 3), med_lo, med_hi, "10k video bootstrap, seed 42"])

    d1 = distribution(rows, 1)
    print(f"scoreable (>=1 peer): n={d1['n']}  median={d1['median']}x (95% CI {med_lo}-{med_hi})  >=10x={d1['pct_ge_10x']}% CI{d1['ci_ge_10x']}  <1x={d1['pct_below_1x']}% CI{d1['ci_below_1x']}")
    sm = [r for r in zero if (int(r['subscribers']) if r['subscribers'] != '' else 0) < SMALL_SUB_CEIL]
    lg = [r for r in zero if (int(r['subscribers']) if r['subscribers'] != '' else 0) >= SMALL_SUB_CEIL]
    print(f"zero-baseline SMALL (<5k subs): {len(sm)}  (views {min(int(r['views']) for r in sm)}-{max(int(r['views']) for r in sm)})")
    print(f"unbaselined LARGE (>=5k subs): {len(lg)}  (data-coverage gap, not a finding)")
    print(f"total census: {len(rows)} videos / {len({r['channel'] for r in rows})} channels")
    print(f"wrote 12 aggregate CSVs to {AGG}")


if __name__ == "__main__":
    main()
