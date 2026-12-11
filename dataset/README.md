# Dataset — "I Asked AI To Make Me Money" format census

`asked_ai_money_videos.csv` — one row per long-form YouTube video using the "I asked [an AI] to make
me money" title format, as found by the discovery sweep (see `../methodology.md`). **97 videos / 85
channels.**

This dataset is **identified**, not de-identified: it carries real channel names, video titles, and
view counts. Every value is public information you can re-verify by opening the video on YouTube.
There is no proprietary measurement here (no thumbnail detector, no hook score) and nothing private,
so naming the videos makes the study more verifiable, not less — that is the point of a census.

## Columns

| Column | Meaning |
|---|---|
| `channel` | YouTube channel name. |
| `subscribers` | Channel subscriber count at capture. |
| `title` | The video's title (the format instance). |
| `views` | View count at the single capture time (June 2026). |
| `published` | Publish timestamp (ISO). |
| `prior_median` | Median views of the channel's long-form videos in the 90 days before this one (or all-prior, per `baseline_basis`). Blank if the channel had no prior long-form. |
| `n_prior_peers` | How many prior long-form videos the baseline rests on — the confidence indicator. Blank/0 → unscoreable. |
| `baseline_basis` | `90d` (prior-90-day median), `all-prior` (fallback when the 90-day window was empty), or `none` (no prior long-form). |
| `multiplier` | `views ÷ prior_median`. Blank for the 16 zero-baseline videos. |

## Reproduce the published numbers

```
python ../build_aggregates.py
```

reads this CSV and rewrites every file in `../aggregates/`. The published figures must match its
output exactly. No warehouse access is needed — the dataset is frozen public data.

- `outcome_distribution.csv` — multiplier distribution over scoreable videos (≥1 prior peer), with
  robustness cuts at ≥5 and ≥20 peers.
- `chart_scoreable.csv` — the 81 scoreable videos sorted by multiplier (the main chart).
- `zero_baseline_small_channels.csv` — 15 channels under 5,000 subs whose early video used the format;
  all got 1–87 views (the "no reach" exhibit).
- `unbaselined_large_channels.csv` — 1 large channel we could not baseline (posts almost no long-form).
- `raw_view_distribution.csv` — raw view percentiles + buckets across all 97 (the census view).
- `definition_sensitivity.csv` — the same distribution for the broad format, the core phrase, and the
  exact verbatim title.
- `multiplier_buckets.csv` — the share of scoreable videos in each multiplier band (the page chart).
- `median_multiplier_ci.csv` — the median multiplier with its 10k-resample bootstrap interval (seed 42).
- `repeat_attempts.csv`, `repeat_summary.csv` — the channels that made the format more than once.
- `winner_payouts.csv` — the raw views of the videos that cleared 10x.
- `population_base_rate.csv` — the cross-channel outlier base rate (committed constants; see
  `../methodology.md`).

Three more tables need every *other* video on these channels, so one warehouse query produced them and
they ship as committed files (`build_aggregates.py` does not write them):

- `within_channel_base_rate.csv` — how often the 85 channels' 15,007 non-format videos clear each bar on
  the identical multiplier (the lift benchmark).
- `lift_by_threshold.csv` — format rate vs that base rate at each bar from 2x to 20x.
- `baseline_sensitivity.csv` — the format videos rescored with other prior windows and a mean baseline.

## What this dataset can and cannot do

- **Can:** reproduce every multiplier and aggregate; re-verify any view count on YouTube; re-run the
  filter logic against the titles.
- **Cannot, from the CSV alone:** reproduce the base-rate and baseline-window tables above (they need
  the channels' other videos; the methodology defines each one) or the discovery sweep that found these 97
  (needs search-API access — that's how the dataset is *refreshed*, not how it's *checked*).
