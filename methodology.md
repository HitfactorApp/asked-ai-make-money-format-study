# Methodology — Study 006

## Study type

Observational census of one title format. Unit of analysis: the **video**. We do not sample; we
attempt to enumerate the full population of long-form YouTube videos using the format, then describe
the outcome distribution. There is no holdout and no pre-registered hypothesis (see README, "What
kind of study this is"). All inference is descriptive.

## Population discovery

1. **Search sweep.** A public YouTube search-results API was queried with 56 title-phrasing variants:
   7 AI products (Claude, ChatGPT, Gemini, Grok, DeepSeek, Copilot, generic "AI") × 8 templates
   ("I Asked {p} To Make Me As Much Money As Possible", "I gave {p} one goal make me money", "I Asked
   {p} to Make Me Rich", etc.), each at result depth 100. This returned 1,486 unique videos topically
   adjacent to the format.

2. **Strict format filter.** A title-level rule kept only the agentic frame and excluded adjacent
   genres. A title qualifies iff it contains: (a) an AI-product token, (b) a delegation verb
   (asked / told / gave / challenged / had / let), and (c) a make-money intent that co-occurs with a
   first/third-person target ("make me money", "make me $X", "make me rich", "make us money"). It is
   rejected if it contains course/tutorial/listicle/comparison markers ("full course", "tutorial",
   "N ways to", "vs", "review", "explained", "guide to", "how to use", "prompts to/for/I", etc.).
   This reduced 1,486 → **97 videos / 85 channels**. The rule above is the complete filter, and it is
   deterministic; borderline titles can shift the count by a handful but not the distribution shape.

3. **Selection stance.** Selecting on "used the format" is correct and unavoidable — a format's
   performance can only be measured on videos that used it. The bias to guard against is selecting on
   *success*; a raw title search does not (it returns 1-view videos alongside million-view ones), which
   is precisely why the census beats the promoter's hand-picked screenshot.

4. **Format taken at face value (a scoping decision, not an oversight).** Inclusion is judged from the
   *surface* — title, thumbnail, and overall concept — exactly what is visible without watching. We did
   **not** view all 97 and rate execution (script quality, editing, whether the creator delivered on
   the premise). This is deliberate and matches the claim under test: promoters of "outlier formats"
   pitch *copy the title, thumbnail, and concept* as the actionable move, treating the surface as the
   thing that travels. So we measure the surface. The cost is that a confound — content quality
   correlated with both format adoption and views — is uncontrolled. But note the direction of the
   "out": if the format only performs when the underlying content is also excellent, then the operative
   variable is content quality, not the format, and "copy the format" is no longer the lever being
   sold. Either way the copy-the-surface claim does not survive.

## Outcome metric — the within-channel multiplier

For each format video, multiplier = (its view count) ÷ (a baseline of its own channel's typical
long-form video), so the question is "did this beat what the channel normally does," not "is this a
big channel."

- **Long-form** = duration > 180 s with a captured view count (Shorts excluded: no comparable view
  data and a different view distribution).
- **Baseline = prior-90-day median.** The median view count of the channel's long-form videos
  published in the 90 days *before* the format video, the focal video excluded. Prior-only (not a
  symmetric window) because a hit lifts a channel's *subsequent* traffic; including post-hit videos
  would inflate the baseline with the format video's own halo and understate its multiplier. Median
  (not mean) because channel view distributions are right-skewed and a mean is dragged by the
  channel's own past spikes.
- **Fallback.** When the 90-day-prior window is empty but the channel has earlier long-form, the
  all-prior long-form median is used (flagged `all-prior` in the data). A video is scoreable with
  **≥1 prior peer**; the prior-peer count is published per row as the confidence indicator. We do not
  drop low-peer channels — small/new channels are exactly the audience the "blow up your channel"
  pitch targets, and excluding them would re-introduce the survivorship bias the census exists to
  remove. Robustness cuts at ≥5 and ≥20 prior peers are reported alongside.

16 of 97 videos have **zero** prior long-form (the format video was the channel's first/near-first
upload). These are unscoreable by construction and reported by raw views, split at 5,000 subscribers
into genuinely-small channels (the no-reach exhibit) and large channels we could not baseline (a
data-coverage note, not a finding).

## View capture

View counts are a single snapshot taken at data-collection time (June 2026), not normalized to a
fixed days-since-publish. Older format videos have had longer to accumulate, which if anything
*flatters* the format — so the "unreliable" conclusion is conservative with respect to this bias.

## Population base-rate benchmark

To judge the format's hit rate against chance, we measured how often *any* long-form video is a
within-channel outlier. **The benchmark must use the same metric as the study's multiplier, or the
comparison is rigged.** We report it three ways. The background rates need every other video on these
channels, so they come from one warehouse query and ship as committed tables; they cannot be recomputed
from the 97-row dataset.

**Same channels, same metric (the benchmark we use for the lift).** Every non-format long-form video
the same 85 channels posted, scored with the identical multiplier: views ÷ the channel's prior-90-day
long-form **median**, focal excluded, ≥1 prior peer. n = 15,007 videos
(`aggregates/within_channel_base_rate.csv`):

| Level | Base rate | 1 in N |
|---|---|---|
| ≥2x | 25.1% | 4 |
| ≥3x | 16.7% | 6 |
| ≥5x | 9.9% | 10 |
| ≥10x | 4.7% | 21 |

The format hits ≥10x at 16.0%, so the lift is 16.0 ÷ 4.68 ≈ **3.4x**. The rate is pooled per video, so
the largest channels carry more weight (the top 5 channels supply about 30% of the 15,007). Weighted
equally per channel the ≥10x base rate is 4.2% (median of per-channel rates 3.4%), which gives a lift of
about 3.4–3.8x. The pooled figure is the conservative one. `aggregates/lift_by_threshold.csv` repeats the
comparison at each bar from 2x to 20x; it scores the format videos on the strict prior-90-day window
only (n = 80), so its format column differs from `outcome_distribution.csv` by about one video.

**Cross-channel, same metric (context).** The same multiplier on a uniform sample of about 400 eligible
channels (about 25,700 videos):

| Level | Base rate | 1 in N |
|---|---|---|
| ≥3x | 12.5% | 8 |
| ≥5x | 7.1% | 14 |
| ≥10x | 3.6% | 28 |
| ≥20x | 2.0% | 50 |

**Channel-mean (reported for continuity, NOT used for the lift).** Multiplier = views ÷ channel **mean**
over about 767,000 long-form videos (channels with ≥20 long-form in the trailing 12 months): ≥3x 4.99%,
≥5x 2.24%, ≥10x 0.73%, ≥20x 0.21% (`aggregates/population_base_rate.csv`).

We use the same-channel benchmark for the lift because money/AI/hustle channels run hotter than YouTube
at large: their own background ≥10x rate (4.7%) is higher than the cross-channel rate (3.6%). A higher
base rate gives a smaller lift, so the same-channel comparison is both the like-for-like test and the
conservative one.

**Why the two differ, and why we use the median one.** Channel view distributions are right-skewed, so
mean > median; dividing by the larger mean makes "clearing 10x" *harder*, which makes the channel-mean
base rate (0.73%) artificially low. A lift computed against it (format ≥10x 16% ÷ 0.73% ≈ 22x) is
**inflated** — the denominator mismatch biases it upward in a known direction. The honest, same-metric,
same-channel comparison is **format ≥10x 16% vs base 4.7% ≈ a 3.4x lift.** The format genuinely beats
chance, but by about three to four times, not twentyfold. The channel-mean column is retained only because the promoter tool
appears to use a mean-like short-window denominator; it is not the benchmark for our lift claim.

The same-channel base rate also reframes the "reliable" question sharply: **16.7% of these channels'
normal videos already hit 3x their channel median by chance**, and this format gets only 36% of attempts
to 3x. The format's edge is real but modest against the true background rate.

## Baseline-window sensitivity

`aggregates/baseline_sensitivity.csv` rescored the format videos with prior windows of 60, 90, 180, and
365 days and all prior videos, each with a median and a mean baseline. With a median baseline, the
median multiplier stays between 1.42x and 1.50x. With a mean baseline (the screenshot's yardstick), it
falls to 0.66x–0.80x, and 52–60% of attempts land below 1x. The headline uses the median baseline, which
is the kinder bar for the format.

## What the dataset proves vs. what it doesn't

The released dataset (`dataset/asked_ai_money_videos.csv`) is **identified** — real channel names,
titles, and view counts — so a replicator can re-verify both the *method* (recompute every multiplier
and aggregate from the CSV via `build_aggregates.py`) and the *measurement* (open any row's video on
YouTube and check the views). This is stronger verifiability than the de-identified method-only
datasets of 001–005, and it's appropriate here because every value is public.
