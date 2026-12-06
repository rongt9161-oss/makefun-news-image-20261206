[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/rongt9161-oss/makefun-news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/rongt9161-oss/makefun-news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

# The World on 6 December 2026 — in one image

Entry for the make.fun bounty **"Sum up 6 December's world news in one image"**
(competition `news-image-20261206`).

`entry.png` is a single 1024×1024 front-page style poster summarising the six
biggest verified world-news stories first reported on 6 December 2026:

1. **Ukraine hits cruise-missile fuel plant in Tver** — Ukrainian missiles
   and drones strike the Redkino plant in Tver Oblast overnight. — Kyiv
   Independent, 6 Dec 2026
2. **Shark attack kills surfer off NSW south coast** — human remains and
   part of a surfboard found after a man in his 20s was attacked at
   Handkerchief Beach, south of Narooma. — The Guardian, 6 Dec 2026
3. **Short and Forrester strike world gold in Beijing** — Sam Short wins
   the 800m freestyle and Jenna Forrester the 400m medley at the world
   short course titles. — ABC News, 6 Dec 2026
4. **Albanese vows to fight 2028 election as PM** — the prime minister
   says he will "definitely" lead Labor into the 2028 federal election. —
   The Guardian, 6 Dec 2026
5. **Hadjar takes maiden F1 pole in Abu Dhabi** — Isack Hadjar's first
   Formula 1 pole, with Oscar Piastri fifth for McLaren. — ABC News,
   6 Dec 2026
6. **Wilson orders review of Suburban Rail Loop** — Victoria's new
   premier puts the rail loop's first stage under review, led by Sir Rod
   Eddington. — ABC News, 6 Dec 2026

Every story was verified as first reported on 6 December 2026 in the
source's own timezone. Candidate stories that turned out to be misdated
(the Reko Diq hostage deaths, the MI6 chief's AI speech, the Nidal Hasan
execution — all first reported on 5 December) were deliberately excluded.

## Running

```bash
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
```

`main.py` (standard library only, no network, deterministic) strictly
inspects the bundled PNG — signature, chunk CRCs, 1024×1024, bit depth 8,
colour type 2/6, no interlace, the 1 MiB contest cap and an IDAT size
floor — then copies it atomically to `$MAKEFUN_OUTPUT_DIR/output.png`,
widened to mode 0644, and verifies the written bytes.
