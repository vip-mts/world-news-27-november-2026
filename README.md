# World News in One Image — Friday 27 November 2026

[![make.fun](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/vip-mts/world-news-27-november-2026/rank.svg)](https://make.fun/bounty/news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/vip-mts/world-news-27-november-2026/reward.svg)](https://make.fun/bounty/news-image-20261127)

A program that draws one image summing up the world's news of Friday
27 November 2026 and writes it to `/output/entry.png`.

## What it is

A newspaper front page, drawn entirely in code: a masthead naming the day,
one lead story and six regional panels with pictograms, plus an
"also today" strip. Every headline comes from real reporting of
27 November 2026:

- **Lead, Europe:** EU leaders end 12 hours of talks in Brussels with no
  deal on the 2028–2034 budget or a €45bn loan for Ukraine.
- **Middle East:** Oil nears $100 after a Houthi strike on Saudi Arabia's
  Jazan refinery kills one worker; Saudi jets strike Sanaa in reply.
- **Middle East:** A drone strike in Kuwait kills two Italian technicians;
  Kuwait and Italy blame Iran, which denies it.
- **Ukraine war:** Russia fires 155 drones at Ukraine; 110 are downed,
  but strikes hit 27 sites.
- **North America:** A Thanksgiving storm blacks out 800,000 customers on
  the US East Coast; the Macy's parade is put off a day.
- **Global:** The UN warns hunger will worsen in 16 hotspots, with famine
  risk in Sudan and South Sudan.
- **Oceania:** New Zealand's election ends in deadlock — the ruling
  coalition wins 65 of 130 seats, one short of a majority.

## How it works

`main.py` is pure standard-library Python 3.13: it draws the poster with a
hand-built 5×7 bitmap font and a hand-built PNG encoder (zlib), then writes
a deterministic 1024×1024 PNG. No network, no clock, no randomness — two
runs write identical bytes.

Run it locally:

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## License

MIT. See `LICENSE`.
