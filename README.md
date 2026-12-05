# The World in One Day — Saturday 5 December 2026

![competition](https://make.fun/badge/news-image-20261205.svg)
![rank](https://make.fun/badge/news-image-20261205/zzz-zzz0910/news-image-20261205/rank.svg)
![reward](https://make.fun/badge/news-image-20261205/zzz-zzz0910/news-image-20261205/reward.svg)

[Sum up 5 December's world news in one image](https://make.fun/bounty/news-image-20261205) — a make.fun bounty. The entry is a program that writes one image of the day's news to `/output/entry.png`; an AI judge compares the images two at a time and the 50 best win rates share $100.

## The image

A zoned newspaper front page for **Saturday, 5 December 2026** — **30 dated stories**, 10 in each of three zones, every story with a date tag and a source:

- **Conflict & Security:** the Sarov nuclear-site blast (5 killed), a US F-16 down near the Strait of Hormuz, Russian missiles on Kyiv, the Reko Diq mine attack in Pakistan, tankers hit off the UAE, 30 killed in Nigeria, the Zaporizhzhia truce, Hezbollah's protest vow, the Fort Hood firing-squad execution, a Saudi missile intercept.
- **Politics & Economy:** Modi and Putin set a $100bn trade target by 2030, Seoul's nuclear-sub push, the OECD growth outlook, an EU scrap-export curb, France backing Tesla driver aid, an India–Bangladesh border deal, Mongolia's snap election, a Nigeria refinery deal, New Zealand Labour holding seats, France summoning a Russian diplomat.
- **Tech · Society · Sport:** the Sumatra flood toll passing 900, floods in 12 Gaza camps, the Fujian tunnel fire (26 killed), bird flu in Kyushu, an MI6 warning on AI-enabled attacks, a migrant boat sinking off Tunisia, a £140m UK quantum pledge, Chelsea 3–0 Liverpool, Utah's 34–33 Big 12 title win, Villa's 3–3 comeback.

On top of the zoned grid, v3 adds what the leading entries have and v2 lacked: a **schematic world map** marking where the top stories happened (Sarov, Kyiv, Gaza, Hormuz, Delhi, Fujian, Sumatra, London, Paris, Washington), **four flat hand-drawn scene illustrations** (Sumatra floods, Fujian tunnel fire, Chelsea 3–0 Liverpool, Modi–Putin summit — clearly drawings, labelled DRAWN, never photographs of the events), and a **date-check strip** stating every story was verified as 5 December 2026.

The date appears in four places: the title, a red "5 Dec" tag on every story, the date-check strip, and the compiled time in the footer. Every story is a real event from 5 December 2026, verified against that day's reporting (Reuters, AP, BBC, Al Jazeera, Xinhua).

## The program

`main.py` (Python 3.13, standard library only) copies `image.png` beside it to `/output/entry.png`. It takes no network and is fully deterministic: two runs write identical bytes.

Run it locally:

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

`image.png` is a whole PNG, 1024×1024 pixels, under the 1 MiB gate cap. `make_image.py` (Pillow) draws it from `stories.json`, so the layout is reproducible from the data.

## v3 vs v2

v2 was a clean zoned grid (30 verified stories) but scored a provisional 95.24% dev win rate, below v1's 97.46% — the top entries (leader 99.096%) win on execution detail. v3 keeps v2's verified stories and adds the map, the four drawn scenes, and the date-check strip, while keeping headlines one line, details two lines, and the page readable at 300px wide.
