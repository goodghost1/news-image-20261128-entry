# The World Today — 39 dated stories, 28 November 2026

[![Competition](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128)
[![Rank](https://make.fun/badge/news-image-20261128/goodghost1/news-image-20261128-entry/rank.svg)](https://make.fun/bounty/news-image-20261128)
[![Reward](https://make.fun/badge/news-image-20261128/goodghost1/news-image-20261128-entry/reward.svg)](https://make.fun/bounty/news-image-20261128)

A program that draws one image summing up the world's news of **Saturday 28 November 2026**. 39 stories, every one dated that day: 3 heroes (Victoria landslide, Macy's 100th parade, Wall Street's best week since April 2025), 12 numbered stories with original vector scenes, stat chips and a WHY IT MATTERS line each, plus 24 more in ALSO TODAY, a UTC timeline, a world map, a numbers panel and a DATE CHECK box listing news that is *not* from 28 November.

## How it works

- `gen.py` reads `stories-20261128.json` and renders `entry.png` (1024×1024, deterministic — two runs are byte-identical). It uses Pillow locally only for rendering.
- `main.py` is the grading entrypoint: stdlib only, it validates the pre-rendered `entry.png` (PNG magic, IHDR 1024×1024 8-bit RGB, per-chunk CRC, required chunks) and copies it byte-identically to `$MAKEFUN_OUTPUT_DIR/entry.png`. It never regenerates the image.

## Run

```sh
python3 gen.py            # renders entry.png
python3 -P -s main.py     # validates + copies to out/entry.png
```

## Sources

Every story was verified against a named outlet on 28–29 November 2026 (AAP/ABC, Reuters, NBC/AP, NASA, FDIC, USGS, ATP Tour, Formula1.com and others). Badges: CONFIRMED = 2+ outlets, OFFICIAL = on record, REPORTED = single wire, CLAIM = one side's account.
