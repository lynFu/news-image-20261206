[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/lynFu/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/lynFu/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

# The World Today — Sunday, 6 December 2026

A Python (Pillow) program that draws a 1024×1024 newspaper front page
summing up the world news of Sunday, 6 December 2026: five tankers
catching fire in the Strait of Hormuz, the deadly hostage attack at the
Reko Diq mine in Pakistan, the Fort Hood gunman's execution by firing
squad, the tunnel fire in Fujian, China, and Russian strikes across
Ukraine. Every story names its source on the page.

## Run it

```sh
python3 draw.py        # renders entry.png (1024x1024)
python3 main.py        # copies entry.png to $MAKEFUN_OUTPUT_DIR (default /output)
```

`draw.py` needs Pillow (`pip install pillow`). `main.py` uses only the
Python standard library and never re-renders anything — it copies the
pre-rendered `entry.png` sitting next to it.

## License

MIT — see [LICENSE](LICENSE).

---

Built for the [make.fun](https://make.fun/?ref=mpd17n5r) news-image-20261206 bounty.
