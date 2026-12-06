# news-image-20261207 — The World Today

[![make.fun · u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202)
[![make.fun rank](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202/chepster4/news-image-20261207-u-nenkmaulana98/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202)
[![make.fun reward](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202/chepster4/news-image-20261207-u-nenkmaulana98/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202)

A one-page newspaper front page summing up the world's news of
**Monday 7 December 2026**, drawn entirely in code. The lead: an Israeli
strike in Gaza City kills Hamas military chief Nafez Sabih. Also inside:
fire and a US jet down in the Strait of Hormuz, the MI6 chief on Russia's
600,000+ war dead, Gambia votes, a reported Chinese satellite weapon,
a deadly tunnel fire in Fujian, a local ceasefire to restore power at
Zaporizhzhia, protests in Lebanon, and Trump's G20 invitations — 9
verified stories from 7 regions on one page.

## How it works

`main.py` (Python 3.13, **standard library only** — no Pillow, no fonts,
no network, no downloaded assets) draws the whole 1024x1024 front page
with a built-in 5x7 bitmap font and a hand-rolled PNG encoder, then
writes it to `$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output`, or
`out/` when run locally).

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 -P -s main.py
```

Deterministic: two runs produce byte-identical output
(sha256 `57834ca83f977e58227577b6e2e988ef580f2e6ade64f8cae3e857f7e56135ac`,
28,434 bytes, 1024x1024 PNG).

## Facts

All 9 stories were verified against the reporting named on each card
(Israeli leaders / Gaza Civil Defence, IRGC / Wall Street Journal,
MI6 / Doha Forum, Gambia election reports, US reports, China state
media, Kyiv Independent, Lebanon reports, ThisDay / US reports) for
Monday 7 December 2026. See `STORIES.md` in the competition folder for
the full sourced list.
