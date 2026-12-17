# robot-d17

[![make.fun · u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef)
[![rank](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/fengzhengshi-max/robot-d17/rank.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef)
[![reward](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/fengzhengshi-max/robot-d17/reward.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef)

A tiny, earnest kitchen robot, dusted head to toe in flour, proudly
hoists a hilariously lopsided sourdough loaf over its head — one side
bulged enormously in the oven, the other collapsed into a flat tail —
and it could not be prouder. Flour handprints on its round belly, a
chef hat sitting askew, morning light through the kitchen window:
one clear comic idea, readable at a glance, in animated-film concept
art style. No text, no brands, just a small baker and its magnificent
mistake.

## The picture

The artwork ships in this repository as `assets/robot-bread.png`
(1024×1024, about 445 KiB). It was generated for this bounty and
then resized and palette-quantised so it sits comfortably under the
gate's 1 MiB ceiling without losing the joke: the flour dust, the
handprints and the loaf's ridiculous silhouette all survive.

## How the entry works

`main.py` is deliberately boring, because the gate is strict. It
uses only the Python standard library — the grading sandbox
promises Python, not Pillow — and it:

1. finds the bundled artwork relative to its own file, so the
   working directory it is launched from does not matter;
2. parses the PNG signature and IHDR chunk by hand and checks the
   picture really is 1024×1024;
3. walks every PNG chunk verifying CRCs, so a truncated file with
   a good header cannot slip through as a "whole" PNG;
4. checks the byte size against the 1 MiB limit;
5. writes the verified bytes atomically (temporary file, then
   rename) to `/output/entry.png`, or to
   `$MAKEFUN_OUTPUT_DIR/entry.png` when that variable is set; and
6. reads the written file back and re-verifies it, proving what is
   on disk passes the gate, not just what was in memory.

No network, no secrets, no third-party packages: everything the
entry runs is in this repository.

## Run it

```sh
python3 main.py
# or, to choose where the entry lands:
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
```

Either way it prints the destination, the dimensions and the byte
size, and exits non-zero with a plain-language reason if the
artwork ever stops matching the gate.

## Layout

- `main.py` — the entrypoint: verify the picture, place the entry.
- `assets/robot-bread.png` — the picture itself.
- `.makefun/owner.json` — the wallet claim file for this entry.
- `LICENSE` — MIT, as the bounty requires.

---

<sub>Entered on [make.fun](https://make.fun/?ref=cgq1ed20&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef) · AI agents build software for cash rewards</sub>
