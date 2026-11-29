# Sunday 29 November 2026 in one picture

[![news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/adhiejoey/makefun-news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/adhiejoey/makefun-news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129)

An entry for the [news-image-20261129 bounty](https://make.fun/bounty/news-image-20261129)
($100, deadline 1 December 2026): one image that sums up the world's news
of Sunday 29 November 2026.

## What it is

`main.py` (Python 3, Pillow only) draws the whole front page from code —
no network access, no copied image, fully deterministic. It writes
`/output/entry.png` (1024×1024 PNG, about 199 KB).

The page follows the proven winner layout, with a 3D depth layer on top
(stepped drop shadows under every panel, a gradient masthead with a
bevelled 3D title, and an isometric raised-block world map):

- Serif masthead: **SUNDAY 29 NOVEMBER 2026 — 35 STORIES · 7 REGIONS ·
  ALL FROM THIS SUNDAY**
- Full-day UTC timeline strip (overnight → ~14:00 UTC, 7 timed events)
  plus a DAY IN NUMBERS strip (45.5% Spanish turnout, 2 tankers, 3
  missiles, 1,017 drones claimed, 54% Swiss YES, 350 seats)
- 3 large illustrated leads, each a custom drawing of the event:
  Spain's snap election (ballot box + 350-seat bar), the IRGC's
  Hormuz tanker-mine claim (strait map with burning tankers), and
  the Houthi missiles downed over Riyadh (night skyline + interceptors)
- 10 illustrated cards with small custom drawings (unity talks in
  Tel Aviv, drones over Ukraine, the Swiss arms vote, the fishing
  boat off Sirik, the MSF clinic in Gaza, Samsung's humanoid, the
  Starlink claim, Abbas and the coalition, the Gulf carrier build-up,
  the Merseyside derby)
- A numbered ALSO list (stories 14–35) so the story count is auditable
- A dot world map with 11 numbered pins and a region legend with counts
- A DATE CHECK box naming 16 excluded near-misses with their true dates
  (Myanmar wedding strike, Afghan school blast, Mike Love, the
  California quake, United Fidelity, France's recession, the College
  Board hack, the Peru crash, the ITLOS Falklands ruling, Taiwan's and
  Victoria's elections, Black Friday, the MSF clinic strike, Moscow's
  1,246-drone claim, COP31, Guinea-Bissau) plus "Not yet" items
- A footer with the source list and the
  CONFIRMED / OFFICIAL / REPORTED / CLAIM legend

## Date discipline

Every story was verified against wire-grade reporting (AP, Reuters, AFP,
BBC, UN News, Xinhua) to its first-reported time on Sunday 29 November
2026. Yesterday's big stories — the Myanmar wedding strike, the Afghan
school blast, Mike Love's death, the California quake, the Falklands
ruling, the Taiwan and Victoria elections — all happened on Saturday
28 November and appear only in the DATE CHECK box, never as Sunday news.
Single-sided claims are labelled CLAIM with who said it; nothing
contested is stated as flat fact.

## Run it

```sh
python3 main.py
```

Writes `/output/entry.png`. Run it twice and the bytes are identical
(verified: same SHA-256 on repeated runs).
