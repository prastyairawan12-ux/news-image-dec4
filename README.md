# news-image-dec4

[![Bounty](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204)
[![Rank](https://make.fun/badge/news-image-20261204/prastyairawan12-ux/news-image-dec4/rank.svg)](https://make.fun/bounty/news-image-20261204)
[![Reward](https://make.fun/badge/news-image-20261204/prastyairawan12-ux/news-image-dec4/reward.svg)](https://make.fun/bounty/news-image-20261204)

A front-page newspaper poster, "FRIDAY, 4 DECEMBER 2026 — THE WORLD IN ONE DAY", summing up 4 December 2026's world news in one image:

1. Riots in Papua, Indonesia — 62 dead.
2. Russia bombs Kyiv for a third day, a shopping centre hit.
3. Strongest El Niño, peaking Dec–Jan.
4. Kim Jong Un returns home after his state visit to China.
5. Tanker hit by a sea mine in the Strait of Hormuz.
6. ~500-strong international force to deploy to Gaza within 60 days.

## Run it

```sh
python3 main.py
```

This copies the poster (`entry.png`) to the output directory (default `/output`, or `$MAKEFUN_OUTPUT_DIR` if set), verifying the JPEG magic bytes, dimensions (≤1024×1024), size (≤1 MiB) and sha256 checksum first.

Bounty: https://make.fun/bounty/news-image-20261204
