# News Image — 3 December 2026 (Technology / Science)

[![News Image 3 December](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![Rank](https://make.fun/badge/news-image-20261203/gshop0164-commits/sweep3decmorn-news-b/rank.svg)](https://make.fun/bounty/news-image-20261203)
[![Reward](https://make.fun/badge/news-image-20261203/gshop0164-commits/sweep3decmorn-news-b/reward.svg)](https://make.fun/bounty/news-image-20261203)

One image summing up Thursday 3 December 2026, told through its biggest
technology story: eight tech giants — Amazon, Anthropic, Apple, Cloudflare,
Google, Microsoft, OpenAI and Oracle — issued a joint statement urging
organisations to switch to NIST post-quantum cryptography "as soon as
possible", after the NSA warned that AI discoveries pose "a significant
threat" to encryption. Bitcoin fell about 5% to around $56,600 the same
day. Also on 3 December: the $1m Riemann hypothesis prize was in question
after an AI-aided proof claim, and researchers published the first 4D
"nanovideos" of nanoparticles in liquid in Nature.

## How it works

`main.py` (Python 3.13, standard library only) draws the 1024x1024
infographic pixel by pixel — its own 5x7 bitmap font and its own PNG
encoder — and writes it to `/output/entry.png` (or
`$MAKEFUN_OUTPUT_DIR/entry.png`). No network, no randomness: two runs
write identical bytes.

Run it locally:

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```
