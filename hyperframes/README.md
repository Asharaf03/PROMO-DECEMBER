# Promo Disember 2026 (Immortal Cue): HyperFrames edit

This is a vertical 1080x1920 edit at 30 fps. It is built in [HyperFrames](https://hyperframes.heygen.com) 0.9.64.

## What it does

- **Hook:** opens on "dah nak hujung tahun… takkan tak ada promosi?", then cuts to a fast B-roll teaser ending on "RM399!".
- **Cuts:** silences over 0.34 s and filler lines are removed. The 100 s source becomes about 82 s of talk plus the end card.
- **Text behind the host:** big keywords sit between the footage (`talk.mp4`) and a cutout of the host (`host.webm`, made with `hyperframes remove-background`).
- **Punch-ins:** hard-cut zoom changes (1.0, 1.12, 1.04 and 1.18), switching on every caption.
- **Motion-graphic cards:** price strike-through, FREE items, savings counters, the 13 Splice bundle, Ring Titanium, the 1 Dis 2026 – 31 Dis 2026 calendar, and an end card.
- **Sound effects:** whoosh, pop, impact, sparkle and click from the bundled Pixabay set (see `assets/sfx/CREDITS.md`).
- **Colour:** the iPhone HLG HDR source is tone-mapped to SDR with zscale and hable, keeping the original colours. No grade and no vignette are applied.

## Rebuild

1. Put the source clips in `assets/video/`:
   - `talk.mp4` and `broll_*.mp4`, tone-mapped with
     `zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p`
   - `host.webm`, made with `npx hyperframes remove-background assets/video/talk.mp4 -o assets/video/host.webm --quality best`
2. `python3 build.py . transcript.whisper.json` regenerates `index.html` and `compositions/` from the edit list.
3. `npx hyperframes@0.9.64 check`, then `npx hyperframes@0.9.64 render -o out/promo.mp4 --quality delivery`.

The edit decisions all live at the top of `build.py`: `RANGES`, `CAPS`, `BROLL` and `CARDS`.
