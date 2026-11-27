# The World in One Page — 26 November 2026

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b18-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b18-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

One image summing up world news on **Thursday 26 November 2026** — 50 stories
from 18 countries, for the make.fun bounty
[news-image-20261126](https://make.fun/bounty/news-image-20261126).

## The three biggest stories

1. **Macy's 100th Thanksgiving Parade postponed [C]** — first weather
   postponement in parade history; gusts to 60 mph ground the giant
   balloons. Back Saturday 28 Nov, 08:30 ET.
2. **IRGC claims 2 tankers hit by mines in Hormuz [CL]** — a supertanker
   said to carry 2M+ barrels; the claim is unverified, no ship names given.
3. **Markets rebound on tariff relief [C]** — STOXX 600 +1.6% as the new
   levies look milder than feared; 14 partners, China at 20%.

## Layout (V16)

Masthead on top, a two-line DATE CHECK underneath (including what was
deliberately excluded as not-26-Nov: COP31 fail 22 Nov, Shenzhou-24 25 Nov,
Ras Tanura 25 Nov, tariff announcement 25 Nov), then a full-height ALSO
rail on the left (37 more stories) and on the right: the Macy's banner, the
Hormuz and tariffs heroes side by side, 10 cards in 2 rows of 5, a numbered
world map with real locations, and a thin 26 Nov timeline strip. Every
story carries a literal evidence tag: `[C]` confirmed, `[R]` reported,
`[CL]` claim (unverified).

## Files

- `gen.py` — renders `entry.png` with Pillow at build time (1024x1024).
  Every string is measured with PIL font metrics and asserted to fit its
  box; no text sits on scene art; every scene is drawn on its own layer
  and pasted clamped inside its box.
- `main.py` — stdlib-only grader entry point: copies `entry.png` into
  `MAKEFUN_OUTPUT_DIR` and verifies the copy byte-for-byte.
- `entry.png` — the rendered image (1024x1024, under 1 MiB).

## Build

```sh
python3 gen.py        # renders entry.png
python3 main.py       # copies entry.png to $MAKEFUN_OUTPUT_DIR (default ./out)
```

## Verification

- `entry.png`: 1024x1024, 229916 bytes,
  sha256 `f8f7ec5c3622946faad025687fd6e7c6a096a557cf67c84888a1871a4fcacce9`
- Stories: 3 heroes + 10 cards + 37 ALSO = 50; 18 countries.
- Stdlib-venv simulation: venv without Pillow, different cwd, read-only
  repo copy, empty out dir — exit 0, output sha256 identical to
  `entry.png` (verified 27 Nov 2026, sim in /tmp/sim-b18b; re-run after
  ALSO fix: duplicate synagogue-plot item replaced by Kryvyi Rih strike).
- Zoom-check lessons applied: all strings PIL-measured (ALSO items measured
  against the real rail width, max 2 lines each, no truncation); WHY IT
  MATTERS complete sentences ending above the stat bars (asserted); tags
  `[C]`/`[R]`/`[CL]` verified per story (Macy's `[C]`, Hormuz `[CL]`,
  tariffs `[C]`); card cities are the real cities (Netanyahu case pinned
  JERUSALEM, synagogue plot COLOGNE, SpaceX approval WASHINGTON); no card
  mixes stories (Kyiv card carries no Savasleyka stat); map pins on real
  locations with nudges + leader lines where close (Khasab/Dubai,
  Gaza/Jerusalem); ALSO duplicate scan vs heroes/cards and vs ALSO: 0 flags;
  no forbidden depot name anywhere (Bangkok oil depot instead); Ras Tanura dated
  25 Nov.
