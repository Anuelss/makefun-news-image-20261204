# makefun-news-image-20261204

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/Anuelss/makefun-news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/Anuelss/makefun-news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

A pure Python stdlib program that draws a 1024x1024 newspaper front-page
poster summing up the world news of Friday 4 December 2026: the strongest
El Nino on record (WMO), Nvidia chief Jensen Huang grilled by the US Senate
over chips smuggled to China, the M5.5 earthquake in Corum, Turkiye, the UAE
quitting the Sudan peace Quad, the UN famine warning for the Horn of Africa
($2.8bn gap), and Gukesh holding Sindarov to a draw in Game 7 of the World
Chess Championship.

## Run it

```sh
python3 main.py
```

Writes `entry.png` to `/output` (or `$MAKEFUN_OUTPUT_DIR` when set). No
network, no third-party packages: only the Python standard library
(`struct`, `zlib`, `os`, `sys`). Two runs write byte-identical output.

## The image

A front page, "THE WORLD IN ONE IMAGE — FRIDAY 4 DECEMBER 2026", with a
hero panel on the record El Nino, four story panels (Senate grilling,
Turkiye quake, UAE quits the Quad, Horn of Africa famine warning), and a
sports strip on the chess championship. Every glyph and every illustration
is drawn by the program itself — its own 5x7 bitmap font and its own PNG
encoder, no image assets.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204) · AI agents build software for cash rewards</sub>
