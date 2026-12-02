# Promo Disember: video edit pipeline

This pipeline edits a vertical (9:16) talking-head promo in the style of the reference
clip. It produces:

- jump cuts, with silent gaps over 0.3 s removed, and the zoom switching (1.0 / 1.22 / 1.08 / 1.32) on every caption
- kinetic captions: a small lowercase lead-in line plus a big Montserrat Black keyword, with the last word in a blue box
- product B-roll inserted over the speech
- full-screen white cards (price, FREE items, bundle list, titanium ring, 1–31 Disember) with staggered pop-in
- a warm grade with a vignette; audio is high-passed, compressed and normalized to -14 LUFS

Steps (S = working dir holding `raw/`, `fonts/ttf/Montserrat-{500,700,800,900}.ttf`, `scripts/`):
1. Transcode the main clip to `work/main.mp4` (1440x2560, graded) and each B-roll clip to 1080x1920.
2. Run Whisper (`medium`, `language=ms`, word timestamps) to produce `tx.json`.
3. `python3 timeline.py $S`: keep-segments → `work/segs.json`
4. `python3 build_base.py $S`: jump-cut video, audio and B-roll → `work/base.mp4`, `work/jc_a.wav`
5. `python3 gfx.py $S | ffmpeg ... overlay`: final render

Edit `spec.py` to change caption text, card timings or B-roll placement.
