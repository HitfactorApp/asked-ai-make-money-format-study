# Design spec — Study 006

## Question (written before the census)

A format is circulating as a guaranteed outlier: "I asked [an AI] to make me as much money as
possible," shown via a screenshot of four channels whose version scored 5x–15x their channel average.
**Across every video that uses this format — not the hand-picked four — how does it actually perform,
and how often does it produce the outlier its promoters claim?**

Why it matters: creators are being sold this exact title + thumbnail as a reliable growth move. A
census of real outcomes either supports that or shows the visible winners are a thin tail over a large
graveyard.

Why we can answer it: the format is identifiable from the title alone, and both inputs (view count,
the channel's other videos) are public. We can enumerate the population by search and score each video
against its own channel.

## Study type and its honest limits

Observational **census of one title format**, not a within-channel inference study. Declared
explicitly because it changes what the numbers can claim:

- **Prior exposure.** We saw four of these videos (the promoter's screenshot) before deciding to run
  the census. There is therefore no pre-registered, blind hypothesis test. The study describes the
  full population those four were drawn from; it does not confirm a pre-declared effect. Every figure
  is descriptive.
- **No holdout.** Appropriate for a census — the goal is to characterize a known finite population,
  not to estimate a transferable coefficient.

## Unit of analysis and clustering

- **Unit:** the video. The population is videos using the format.
- **Channel structure:** each video is scored against *its own channel*, so the channel is the
  control, not a clustering nuisance to average away. We report the distribution across videos and
  note where multiple videos share a channel (a few channels appear 2–3 times).

## Outcome

Within-channel view multiplier (views ÷ prior-channel-median long-form views). Right-skew handled by
using the median baseline and reporting the multiplier distribution by percentile and threshold-
crossing counts, never a raw mean.

## Inclusion / exclusion

- Include: long-form (> 180 s) videos whose title matches the strict agentic format filter.
- Exclude: Shorts (no comparable view data); tutorials, listicles, course ads, comparisons (not the
  format); videos whose channel has zero prior long-form are moved to the raw-views exhibit, not
  scored.
- Every filter and its rationale is in `methodology.md`.

## Confounds

- **Channel size** is the dominant confound for *raw* views (a big channel gets views on anything).
  The within-channel multiplier removes it by construction — each video is judged against its own
  channel. We still report channel size so the reader sees that the high-multiplier hits skew toward
  small channels (low baseline) and the megachannels post modest multipliers.
- **Video age** (single-snapshot views) biases multipliers upward for older videos; this flatters the
  format, so it is conservative for the study's conclusion.
- **Novelty/era** (the format may decay as the AI model stops being new) is a known time confound; the
  census mixes 2023–2026 videos and does not attempt to net it out — noted, not controlled.

## Practical-significance bar (declared up front)

The promoter's claim is "reliable outlier." We treat the format as a reliable outlier-producer only if
a clear majority of attempts clear a meaningful multiple (say ≥3x) of the channel's own typical video.
If instead the median attempt is near 1x and a large share land below 1x, the format is a high-variance
bet, not a reliable move — regardless of how impressive the top tail looks.
