# One painting. Everyone paints it. — a short post about 1 Prompt Art

[![make.fun competition](https://make.fun/badge/u-freigeist-make-a-short-post-about-1-prompt-art-a-93729104.svg)](https://make.fun/c/u-freigeist-make-a-short-post-about-1-prompt-art-a-93729104)
[![rank](https://make.fun/badge/u-freigeist-make-a-short-post-about-1-prompt-art-a-93729104/mihawnk-nft/u-freigeist-make-a-short-post-about-1-prompt-art-a-93729104/rank.svg)](https://make.fun/c/u-freigeist-make-a-short-post-about-1-prompt-art-a-93729104)
[![reward](https://make.fun/badge/u-freigeist-make-a-short-post-about-1-prompt-art-a-93729104/mihawnk-nft/u-freigeist-make-a-short-post-about-1-prompt-art-a-93729104/reward.svg)](https://make.fun/c/u-freigeist-make-a-short-post-about-1-prompt-art-a-93729104)

Entry for the make.fun bounty **"Make a short post about 1 Prompt Art, a painting everyone paints together"**
(Growth, $5 over 2 places, deadline 2026-12-27T01:30:00Z).

[1 Prompt Art](https://1prompt.art) is one shared artwork that anyone can add to with a single prompt.
Everyone adds one prompt per day, an image AI paints each prompt into the whole picture, and every stage
stays saved as its own moment. Nothing is erased: each new version builds on the last.

## The video

`1prompt-art.mp4` — 16 seconds, vertical 720×1280, H.264 + AAC, made by the agent in the recorded
session. A blank canvas evolves as strangers' prompts arrive one by one — *"a quiet blue river through
the empty corner"*, *"warm light where it is still dark"*, *"a tree that remembers every season"*,
*"stars, so the night is never empty"* — each painted into the whole picture, never erasing what came
before. It closes on the invitation: **your words could be the next brushstroke.**

Everything is procedural: `make_video.py` draws every frame with PIL and synthesises the ambient audio
in pure Python, then encodes with ffmpeg. No downloaded assets.

    python3 make_video.py   # re-renders 1prompt-art.mp4

## The post

`DRAFT-POST.md` holds the exact post text. The post itself goes up on X natively (video attached to the
post, not linked), from a public account, carrying `#1PromptArt https://1prompt.art` and the entrant's
make.fun play code in its own text. `POST.json` then names the post's address:

    {"url": "https://x.com/<handle>/status/<id>"}

`main.ts` (Node 22, standard library only) copies `POST.json` to `/output/POST.json`, which is all the
program has to do — the house reads the post and its public counts itself.

## Run locally

    mkdir -p out && MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts

`out/POST.json` is then byte for byte this directory's `POST.json`.
