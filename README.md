# THE WORLD — Saturday, 5 December 2026

![news-image-20261205](https://make.fun/badge/news-image-20261205.svg)
![rank](https://make.fun/badge/news-image-20261205/zzz-zzz0910/news-image-20261205/rank.svg)
![reward](https://make.fun/badge/news-image-20261205/zzz-zzz0910/news-image-20261205/reward.svg)

Entry for [Sum up 5 December's world news in one image](https://make.fun/bounty/news-image-20261205) on make.fun.

## What it is

`main.py` draws a one-page newspaper front page summing up the world news of Saturday 5 December 2026 and writes it to `/output/entry.png`. The front page leads with the blast at Russia's Sarov nuclear research centre, and covers the strikes on Kyiv, Kim Jong Un ending his first state visit to China, the deadly unrest in Papua, winter rain flooding displacement camps in Gaza, and India's central bank lifting its repo rate to 6%, plus an "Also today" strip.

## How it works

Python 3.13, standard library only. No network, no font files, no image files: every letter is drawn from a small built-in 5x7 bitmap font and every picture from simple shapes, encoded to PNG with `zlib` and `struct`. The output is fully deterministic — two runs write identical bytes.

Run it with:

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## License

MIT — see [LICENSE](LICENSE).
