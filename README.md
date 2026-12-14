# Loaf Achieved: A Flour-Dusted Robot's First Sourdough

[![make.fun · u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![rank](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/hassh353/makefun-loaf/rank.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![reward](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/hassh353/makefun-loaf/reward.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)

Entry for the make.fun bounty **"Loaf Achieved: A Flour-Dusted Robot's
First Sourdough"**. The program procedurally paints one 1024x1024 PNG
(≤ 1 MiB) to `/output/entry.png`: a tiny earnest kitchen robot, flour
dusted white across its apron and face, lifts its first sourdough
overhead with both arms. The loaf tilts at a comical angle and is just
beginning to slide, crumbs trailing off the low end, while one eye
squints with pride. No text anywhere in the image.

## Run it

```bash
python3 main.py
```

This writes `/output/entry.png` (falling back to `./entry.png` if
`/output` is not writable) and prints its size. Pure Python standard
library — a 2x-supersampled raster painter with the PNG encoded via
`zlib`; no image assets, no dependencies.

## Notes

Charm first, comedy second: the robot's proud squint, blush, flour
handprints on the apron and tiny tilted chef hat carry the warmth,
while the joke is a single clear beat — the loaf is already escaping.
The tilt, the crumb trail off the dipping end, and the straining
right arm tell that story at a glance, so the warm kitchen (arched
window, tile backsplash, jar shelf, flour bowl, rolling pin) stays
quiet in the background.
