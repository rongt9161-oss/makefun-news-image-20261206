[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/rongt9161-oss/makefun-news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/rongt9161-oss/makefun-news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

# The World on 6 December 2026 — in one image

An entry for the make.fun bounty competition `news-image-20261206`: sum up
6 December 2026's world news in a single image. The poster (`entry.png`) is
a 1024×1024 front-page style summary of the day's six biggest verified
stories, each first reported on 6 December 2026:

1. Ukraine hits a cruise-missile fuel plant in Tver — Ukrainian missiles
   and drones strike the Redkino plant in Tver Oblast overnight, hitting a
   site that makes fuel for Russian cruise missiles. — Kyiv Independent,
   6 Dec 2026
2. A shark attack kills a surfer off the NSW south coast — human remains
   and part of a surfboard are found after a man in his 20s is attacked at
   Handkerchief Beach, south of Narooma. — The Guardian, 6 Dec 2026
3. Sam Short and Jenna Forrester strike world gold in Beijing — Short wins
   the 800m freestyle and Forrester the 400m medley on another golden night
   for Australia at the Beijing world titles. — ABC News, 6 Dec 2026
4. Anthony Albanese vows to fight the 2028 election as PM — he says he
   will "definitely" lead Labor into the 2028 federal election, brushing
   aside leadership talk after Victoria's wipeout. — The Guardian,
   6 Dec 2026
5. Isack Hadjar takes his maiden F1 pole in Abu Dhabi — fastest in every
   session, with Australia's Oscar Piastri fifth for McLaren. — ABC News,
   6 Dec 2026
6. Jess Wilson orders a review of the Suburban Rail Loop — the new
   Victorian premier orders a review of the first stage, led by transport
   expert Sir Rod Eddington. — ABC News, 6 Dec 2026

Stories first reported on 5 December were deliberately excluded, including
the Reko Diq hostage deaths, the MI6 chief's AI speech, the Saudi
coalition's "decisive response", the Fujian tunnel fire, Russian strikes
killing 12 in Ukraine, the Gaza storm tent figures, the Nidal Hasan
execution and the FIFA World Cup draw. The verification evidence behind
each story — source, publication timestamp in the source's own timezone,
and evidence link — is recorded in the research notes kept with the
entry's build files.

## How it works

`main.py` (standard library only, no network, deterministic) reads
`MAKEFUN_OUTPUT_DIR` from the environment, strictly validates `entry.png` —
PNG signature, IHDR first, 1024×1024, bit depth 8, colour type 2 or 6, no
interlace, a full chunk walk with CRC checks, IEND present with no trailing
bytes, and an IDAT payload of at least 10,000 bytes — then copies it
through a temp file in the output directory (chmod 0644 before the atomic
rename, flush + fsync, byte-compare against the source) and renames it to
`entry.png`, the file the bounty judges at `/output/entry.png`.
