# 006 — "I Asked AI To Make Me Money": does the format deliver?

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25097378.svg)](https://doi.org/10.5281/zenodo.25097378)

**Status:** Published 2026-06-23. **Read the study:** https://hitfactorapp.com/labs/2026-outlier-format-test/
**One-line question:** Across every YouTube video we can find that uses the "I asked [an AI] to make me money" title format, how does the video actually perform — and is it the reliable outlier its promoters claim?

## What kind of study this is

This is **not** one of the within-channel feature-vs-views inference studies (001–005). It is an
**observational census of a single, specific video format**, identified by its title. We searched
YouTube for the format's phrasings, took every long-form video that genuinely uses it, and measured
how each one did against its own channel's normal output.

Two consequences of that design, stated plainly:

1. **No pre-registration / no holdout.** We had already looked at a handful of these videos (the four
   that circulate in a promoter's screenshot) before deciding to census the format. So there is no
   blind hypothesis test here; this study's job is to *describe the full population* that the
   screenshot sampled from, not to confirm a pre-declared effect. Every number is descriptive.
2. **Identified, not de-identified.** Unlike 001–005, this study **names the channels, video titles,
   and view counts.** It can: every figure is public information you can reproduce by typing the
   title into YouTube search. There is no proprietary measurement to protect (no thumbnail detector,
   no hook score) and nothing private. Naming the videos makes the study *more* verifiable, not less.
   The dataset is the evidence: "here are the actual videos, go look."

## The motivating claim

A promoter's screenshot shows four channels whose "I Asked Claude To Make Me As Much Money As Possible"
video scored 5x–15x their channel average, presented as proof that the format is a reliable outlier
worth copying. The census asks: of *everyone* who made this video, how many got that result?

## Cohort and measurement

- **Population:** long-form YouTube videos whose title uses the agentic "I asked / told / gave [an AI]
  [to] make me money" frame (across Claude, ChatGPT, Gemini, Grok, DeepSeek, Copilot, and generic
  "AI"). Found via a public YouTube SERP sweep (56 query variants), then strict-filtered to the true
  format — excluding tutorials, listicles, course ads, and comparisons. **97 videos / 85 channels.**
- **Outcome:** the video's view count vs. its own channel's typical long-form video. The multiplier is
  views ÷ the median views of the channel's long-form videos published in the 90 days before it
  (falling back to all earlier long-form when that window is empty). A video with at least one prior
  long-form video is scoreable; **81 of 97** are.
- **The other 16** have no prior long-form at all — the format video was the channel's first or near-
  first upload. Those can't get a multiplier; they're reported by raw views, split by channel size.
- **Benchmark:** how often the same 85 channels' other long-form videos (15,007 of them) clear each bar
  on the identical multiplier, so the format's hit rate is judged against how often *any* video pops on
  these channels.

## The two exhibits

1. **The scoreable chart** (`aggregates/chart_scoreable.csv`): 81 format videos vs. their channel's
   prior median, sorted by outlier score, with the prior-peer count on each row as the confidence flag.
2. **The small-channel exhibit** (`aggregates/zero_baseline_small_channels.csv`): 15 channels under
   5,000 subscribers whose early video used this exact format. All got 1–87 views. The format conferred
   no reach on a channel without an audience — the cleanest refutation of "this will blow up your
   channel."

## Folder contents

```
./
├── README.md                  # this file
├── CITATION.cff, .zenodo.json # citation and archive metadata
├── design-spec.md             # question, population, outcome, filters, study-type rationale
├── methodology.md             # discovery sweep, strict filter, multiplier + base-rate definitions
├── report.md                  # the findings, written for the skeptic (repo register)
├── build_aggregates.py        # regenerates 12 of the 15 aggregates/ CSVs from dataset/ alone
├── dataset/
│   ├── asked_ai_money_videos.csv   # the 97 videos: channel, subs, title, views, multiplier
│   ├── table_rows.json             # the same 97 rows as shown in the page's sortable table
│   └── README.md
└── aggregates/                # the tables behind every chart/stat (see dataset/README.md)
```

## Reproduce

```sh
python3 build_aggregates.py   # reads dataset/, rewrites 12 aggregates/ CSVs; git diff must be empty
```

The dataset is frozen public data. No warehouse access is needed to reproduce every figure about the 97
format videos. The three background-rate tables (`within_channel_base_rate.csv`, `lift_by_threshold.csv`,
`baseline_sensitivity.csv`) need every other video on these channels, so they ship as committed tables;
`methodology.md` defines each one.
The discovery + scoring pipeline that *produced* the dataset (YouTube SERP + view fetch + per-channel
median) is documented in `methodology.md`; rerunning it requires API access and is how the dataset
would be refreshed, not how the published numbers are checked.

## Citation

> Hitfactor (2026). *The Outlier Format Test: "I Asked AI to Make Me Money." A broad sample of 97
> videos across 85 YouTube channels.* https://hitfactorapp.com/labs/2026-outlier-format-test/

## License

The text and the aggregate tables are released under CC BY 4.0. The dataset lists public YouTube titles,
channel names, and view counts; those titles belong to their creators.
