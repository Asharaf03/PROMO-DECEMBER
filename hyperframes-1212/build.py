#!/usr/bin/env python3
"""Generates the HyperFrames project for the Immortal Cue 12.12 promo
(Arena cue, RM77) from an edit decision list in source time.

Source clip: assets/video/talk.mp4 (tone-mapped SDR of the host clip, 1080x1920@30).
Host cutout:  assets/video/host.webm (alpha, same timing as talk.mp4).
Style: Anton captions, white with black outline, yellow highlight; black/yellow cards.
"""
import json, os, sys, html

P = sys.argv[1]
TX = json.load(open(sys.argv[2]))
WORDS = [w for s in TX["segments"] for w in s["words"]]
FPS = 30
YEL = "#FFD21F"
RED = "#FF3B30"

def fr(t):
    return round(t * FPS) / FPS

# ---------------------------------------------------------------- EDL
RANGES = [
    ("hook",  0.00, 2.54),    # tengok video ni sampai habis
    ("tease", 54.14, 57.52),  # dengan harga RM77 sahaja (b-roll + slam)
    ("intro", 2.60, 4.98),    # yo kawan-kawan, bersama dengan aku ...
    ("r1",  5.24, 7.52),      # sebelum ni promotion RM99
    ("r2",  8.76, 12.26),     # ramai tanya promo RM99 tak nak extend ke
    ("r3", 17.56, 19.64),     # ni demi korang
    ("r4", 19.92, 22.14),     # 12.12 ni kita ada buat promotion
    ("r5", 24.24, 27.70),     # yang ini dia kayu dia, Arena ... cue
    ("specs", 28.68, 39.14),  # spesifikasi
    ("r7", 40.32, 45.94),     # promotion kaw kaw, sebelum ni RM99
    ("r8", 46.84, 52.70),     # kali ni kita fight lagi, khas untuk followers
    ("r9", 52.90, 57.52),     # kayu ni kita jual RM77 sahaja
    ("r10", 57.82, 61.82),    # 12 Dec - 13 Dec sabtu dan ahad
    ("r11", 62.68, 67.84),    # tolong ambil masa, datang cepat, stok limited
    ("r12", 68.38, 73.64),    # semua cawangan ada jual, jangan tanya x3
    ("br", 74.10, 94.84),     # senarai cawangan
    ("all", 95.88, 98.34),    # semua cawangan ada x2
    ("r14", 98.46, 104.88),   # tolong datang 12.12, RM77 sahaja
    ("r15", 105.56, 106.68),  # jumpa kau dekat sana
]
GAP_CUT = 0.30
TAIL_HOLD = 2.6

def split_range(a, b):
    ws = [w for w in WORDS if w["start"] >= a - 0.02 and w["end"] <= b + 0.02]
    out, cs = [], a
    for w1, w2 in zip(ws, ws[1:]):
        if w2["start"] - w1["end"] > GAP_CUT:
            out.append((cs, w1["end"] + 0.08)); cs = w2["start"] - 0.05
    out.append((cs, b))
    return out

CLIPS = []
nf = 0
for rid, a, b in RANGES:
    for x, y in split_range(a, b):
        fa, fb = round(x * FPS), round(y * FPS)
        if fb - fa < 3: continue
        CLIPS.append((rid, fa / FPS, fb / FPS, nf / FPS)); nf += fb - fa
TALK_END = nf / FPS
DUR = fr(TALK_END + TAIL_HOLD)

def o(rid, src):
    best = None
    for r, x, y, s in CLIPS:
        if r != rid: continue
        if x - 1e-6 <= src <= y + 1e-6: return fr(s + src - x)
        if src < x and best is None: return fr(s)
        best = s + y - x
    return fr(best)

def rend(rid):
    return max(fr(s + y - x) for r, x, y, s in CLIPS if r == rid)

# ---------------------------------------------------------------- captions
# (range, src_start, src_end, small, BIG, highlight)  highlight: "last" | "all" | ""
CAPS = [
    ("hook", 0.00, 1.24, "", "TENGOK VIDEO NI", ""),
    ("hook", 1.24, 2.54, "", "SAMPAI HABIS!", "last"),
    ("tease", 54.14, 55.28, "dengan harga...", "", ""),
    ("tease", 55.28, 56.28, "", "RM77", "all"),
    ("tease", 56.28, 57.52, "", "SAHAJA!", "all"),
    ("intro", 2.60, 3.30, "yo,", "KAWAN-KAWAN!", "last"),
    ("intro", 3.30, 3.96, "selamat malam, bersama", "DENGAN AKU", ""),
    ("intro", 4.14, 4.98, "", "MATDAN", "all"),
    ("r1", 5.24, 6.42, "sebelum ni kita punya", "PROMOTION", ""),
    ("r1", 6.42, 7.52, "", "RM99", "all"),
    ("r2", 8.76, 10.16, "", "RAMAI TANYA", "last"),
    ("r2", 10.16, 11.18, "promo", "RM99", "all"),
    ("r2", 11.18, 12.26, "tak nak", "EXTEND KE?", "last"),
    ("r3", 17.56, 19.64, "ni", "DEMI KORANG!", "last"),
    ("r4", 19.92, 21.46, "", "12.12", "all"),
    ("r4", 21.46, 22.14, "kita ada buat", "PROMOTION", ""),
    ("r5", 24.24, 25.70, "yang ini", "DIA!", "last"),
    ("r5", 25.74, 26.70, "", "KAYU DIA", "last"),
    ("r5", 26.74, 27.70, "", "ARENA BILLIARD", "last"),
    ("r7", 40.32, 41.32, "yang ini kita buat", "PROMOTION", ""),
    ("r7", 41.32, 43.50, "namanya", "KAW KAW!", "all"),
    ("r7", 43.70, 44.36, "", "SEBAB APA?", "last"),
    ("r7", 44.62, 45.50, "sebelum ni berapa", "HARGA?", "last"),
    ("r7", 45.50, 45.94, "", "RM99", "all"),
    ("r8", 46.84, 48.54, "kali ni kita", "FIGHT LAGI!", "last"),
    ("r8", 48.74, 50.18, "khas untuk", "SEMUA", ""),
    ("r8", 50.18, 51.00, "", "FOLLOWERS", "last"),
    ("r8", 51.00, 52.70, "", "IMMORTAL CUE", "last"),
    ("r9", 52.90, 54.14, "kayu ni kita", "JUAL", ""),
    ("r11", 62.68, 63.86, "tolong", "AMBIL MASA", ""),
    ("r11", 64.30, 65.00, "", "DATANG CEPAT!", "last"),
    ("r11", 65.14, 65.62, "", "SEBAB APA?", "last"),
    ("r11", 65.70, 66.88, "", "STOK LIMITED!", "all"),
    ("r11", 67.18, 67.84, "barang", "TAK BANYAK", "last"),
    ("r12", 68.38, 70.24, "dekat semua cawangan", "ADA JUAL", "last"),
    ("r12", 70.64, 72.10, "jangan tanya aku", "ADA JUAL TAK?", "last"),
    ("r12", 72.16, 72.84, "", "ADA JUAL TAK?", "last"),
    ("r12", 72.90, 73.64, "", "ADA JUAL TAK?", "all"),
    ("br", 74.10, 75.00, "semua cawangan", "IMMORTAL!", "last"),
    ("r14", 98.46, 100.60, "tolong datang", "12.12 NI!", "last"),
    ("r14", 100.92, 102.30, "12 DIS hingga", "13 DIS", "last"),
    ("r14", 102.30, 103.30, "promotion untuk", "KAYU", ""),
    ("r14", 103.30, 103.96, "", "RM77", "all"),
    ("r14", 103.96, 104.88, "", "SAHAJA!", "all"),
    ("r15", 105.56, 106.68, "okey, jumpa kau", "DEKAT SANA!", "last"),
]
# branch list: (display name, spoken start)
BRANCHES = [("PERMAS", 75.34), ("SKUDAI", 76.52), ("PARIT RAJA", 77.50), ("KOTA SYAHBANDAR", 78.98),
            ("MELAKA", 80.36), ("AYER KEROH", 81.26), ("SENAWANG", 82.28), ("PORT DICKSON", 83.18),
            ("SEMENYIH", 83.58), ("PANDAN INDAH", 85.34), ("KOTA DAMANSARA", 85.98), ("KLANG", 87.02),
            ("USJ", 87.56), ("RAWANG", 88.76), ("IPOH", 89.70), ("PENANG", 90.82), ("SUNGAI PETANI", 91.56),
            ("KUANTAN", 92.90), ("TERENGGANU", 94.56)]
for i, (nm, t) in enumerate(BRANCHES):
    nt = BRANCHES[i + 1][1] - 0.02 if i + 1 < len(BRANCHES) else 94.84
    s0 = 75.02 if i == 0 else t - 0.06
    CAPS.append(("br", s0, nt, f"cawangan {i+1:02d}/{len(BRANCHES)}", nm, "all" if i % 2 else ""))

# ---------------------------------------------------------------- b-roll  (range, src_anchor, clip, dur, media_start, rate)
BROLL = [
    ("tease", 54.14, "broll_6339", 0.60, 0.3, 0.5),
    ("tease", 54.74, "broll_6334", 0.56, 0.2, 0.5),
    ("r5", 25.74, "broll_6336", 1.96, 0.0, 0.5),
    ("specs", 28.68, "broll_6330", 2.0, 0.0, 0.5),
    ("specs", 30.70, "broll_6333", 2.6, 0.2, 0.5),
    ("specs", 33.30, "broll_6335", 2.6, 0.2, 0.5),
    ("specs", 35.90, "broll_6338", 2.7, 0.0, 0.5),
    ("specs", 38.60, "broll_6332", 1.5, 0.0, 0.5),
    ("r8", 48.74, "broll_6331", 2.0, 0.0, 0.5),
    ("r11", 67.18, "broll_6337", 0.70, 0.0, 0.5),
    ("r14", 102.30, "broll_6334", 1.00, 0.6, 0.5),
]

# ---------------------------------------------------------------- cards  (id, range, src_start, src_end)
CARDS = [
    ("specs", "specs", 28.68, 39.14),
    ("price", "r9", 54.14, 57.52),
    ("dates", "r10", 57.82, 61.82),
    ("grid", "all", 95.88, 98.34),
]

def ospan(rid, a, b):
    s = o(rid, a); e = o(rid, b)
    if abs(b - [r for r in RANGES if r[0] == rid][0][2]) < 0.05: e = rend(rid)
    return s, max(e, s + 0.3)

broll_spans = []
for rid, a, clip, d, ms, rate in BROLL:
    s = o(rid, a); e = min(fr(s + d), rend(rid)) if rid != "specs" else fr(s + d)
    broll_spans.append((s, e, clip, ms, rate))
sp_s, sp_e = ospan("specs", 28.68, 39.14)
# specs b-roll: chained back to back across the (gap-cut) specs span
_sp = [(c, d, m, r) for rid, a, c, d, m, r in BROLL if rid == "specs"]
broll_spans = [x for x, (rid, *_) in zip(broll_spans, BROLL) if rid != "specs"]
_t = sp_s
for c, d, m, r in _sp:
    if _t >= sp_e - 0.2: break
    e = fr(min(_t + d, sp_e)) if c != _sp[-1][0] else sp_e
    broll_spans.append((_t, e, c, m, r)); _t = e
broll_spans.sort()
card_spans = []
for cid, rid, a, b in CARDS:
    s, e = ospan(rid, a, b); card_spans.append((s, e, cid))
card_spans.append((TALK_END, DUR, "end"))
# specs card is a transparent overlay on b-roll: it does not hide b-roll
OVERLAY_CARDS = {"specs"}

def covered(s, e):
    for a, b, *_ in broll_spans + card_spans:
        if a < e - 0.05 and b > s + 0.05: return True
    return False

ZOOMS = [1.0, 1.12, 1.04, 1.18]

# ---------------------------------------------------------------- SFX
SFX = []
SFXDUR = {"chime": 2.5, "ping": 1.32, "error": 1.0, "whoosh": 0.575, "whoosh-short": 0.575, "whoosh-cinematic": 5.54, "pop": 0.72, "impact-bass-1": 2.1,
          "impact-bass-2": 2.59, "sparkle": 1.8, "click-soft": 0.366, "glitch-1": 1.2, "riser": 4.2}
PEAK = {"chime": 0.4, "ping": 0.3, "error": 0.6, "whoosh": 0.164, "whoosh-short": 0.164, "whoosh-cinematic": 2.55, "pop": 0.122, "impact-bass-1": 0.075,
        "impact-bass-2": 0.075, "sparkle": 0.03, "click-soft": 0.075, "glitch-1": 0.10, "riser": 4.1}
MSTART = {"whoosh-cinematic": 1.95, "riser": 2.0}
def sfx(name, t_hit, vol):
    SFX.append((name, t_hit, vol))

SHAKES = []   # output times of camera shakes
FLASHES = []  # output times of white flashes

# ---------------------------------------------------------------- caption groups
def esc(x): return html.escape(x, quote=True)

from PIL import ImageFont
_FA = ImageFont.truetype(os.path.join(P, "assets/fonts/Anton-400.ttf"), 100)
def fit_big(big, maxw=840, maxfs=220):
    w = _FA.getlength(big) * 1.02 + 24
    return int(min(maxfs, maxw / (w / 100.0)))

def big_html(big, hl):
    words = big.split(" ")
    if hl == "all":
        return f'<span class="w hl">{esc(big)}</span>'
    if hl == "last" and len(words) > 1:
        return f'<span class="w">{esc(" ".join(words[:-1]))}</span> <span class="w hl">{esc(words[-1])}</span>'
    if hl == "last":
        return f'<span class="w hl">{esc(big)}</span>'
    return f'<span class="w">{esc(big)}</span>'

hard_cards = [c for c in card_spans if c[2] not in OVERLAY_CARDS]
groups_b, groups_f = [], []
for i, (rid, a, b, small, big, hl) in enumerate(CAPS):
    s, e = ospan(rid, a, b)
    if i == 0: s = 0.0
    for cs_, ce_, cid in card_spans:
        if s < cs_ < e: e = cs_
        if cs_ <= s < ce_: s = ce_
    if e - s < 0.25: continue
    if small:
        groups_f.append((f"gs{i}", s, e, small, None, hl, True, True, True))
    if not big: continue
    cuts = sorted(set([s, e] + [x for a2, b2, *_ in broll_spans + card_spans for x in (a2, b2) if s < x < e]))
    parts = [(a2, b2, covered(a2, b2)) for a2, b2 in zip(cuts, cuts[1:]) if b2 - a2 > 0.02]
    merged = []
    for a2, b2, cv in parts:
        if merged and merged[-1][2] == cv: merged[-1][1] = b2
        else: merged.append([a2, b2, cv])
    for k2, (a2, b2, cv) in enumerate(merged):
        gid = f"gb{i}" + (f"p{k2}" if len(merged) > 1 else "")
        (groups_f if cv else groups_b).append((gid, a2, b2, None, big, hl, cv, k2 == 0, k2 == len(merged) - 1))

# impacts on money / key words
for gid, s, e, small, big, hl, front, a_in, a_out in groups_b + groups_f:
    if not a_in or not big: continue
    key = big.rstrip("!?.")
    if key in ("RM77",):
        sfx("impact-bass-1", s + 0.04, 0.55); SHAKES.append(s + 0.04); FLASHES.append(s + 0.02)
    elif key in ("12.12", "12.12 NI"):
        sfx("glitch-1", s + 0.02, 0.45); SHAKES.append(s + 0.04)
    elif key in ("STOK LIMITED", "KAW KAW"):
        sfx("impact-bass-2", s + 0.04, 0.4); SHAKES.append(s + 0.04)
    elif key in ("RM99",):
        sfx("pop", s + 0.05, 0.45)
    elif key in ("SAMPAI HABIS", "FIGHT LAGI", "DEMI KORANG", "ARENA BILLIARD", "DATANG CEPAT", "DEKAT SANA"):
        sfx("pop", s + 0.05, 0.4)
    elif key == "ADA JUAL TAK?" or key == "ADA JUAL TAK":
        sfx("whoosh-short", s + 0.02, 0.35)
# branch ticks
for gid, s, e, small, big, hl, front, a_in, a_out in groups_b:
    if gid.startswith("gb") and big and any(big == b[0] for b in BRANCHES):
        sfx("click-soft", s + 0.03, 0.8)

# per-group punch zoom keys (talk on screen)
zoom_keys = sorted(set([0.0] + [g[1] for g in groups_b if g[7]] + [c[3] for c in CLIPS]))

FONT_FACES = ("@font-face{font-family:'AntonHF';font-weight:400;src:url('assets/fonts/Anton-400.ttf') format('truetype');}\n" +
              "\n".join(f"@font-face{{font-family:'MontserratHF';font-weight:{w};src:url('assets/fonts/Montserrat-{w}.ttf') format('truetype');}}"
                        for w in (700, 800, 900)))

BIG_TOP = 318
SM_TOP = 262
CAP_CSS = f"""
#root{{position:absolute;inset:0;overflow:visible}}
.cg{{position:absolute;left:0;top:0;width:1080px;height:1920px;overflow:visible}}
.sm{{position:absolute;left:0;width:1080px;top:{SM_TOP}px;text-align:center}}
.sm span{{display:inline-block;font-family:'MontserratHF';font-weight:900;font-size:44px;color:#111;background:#fff;
    padding:6px 22px 8px;border-radius:10px;text-transform:uppercase;letter-spacing:.02em;box-shadow:0 8px 22px rgba(0,0,0,.35);transform:rotate(-2deg)}}
.bgw{{position:absolute;left:0;width:1080px;text-align:center;overflow:visible}}
.bgw .in{{display:inline-block;transform-origin:50% 60%;white-space:nowrap;font-family:'AntonHF';font-weight:400;
    line-height:1.05;letter-spacing:.01em;color:#fff;-webkit-text-stroke:14px #000;paint-order:stroke fill;
    text-shadow:0 12px 0 rgba(0,0,0,.85),0 18px 40px rgba(0,0,0,.35)}}
.bgw .w{{display:inline-block;padding:0 4px}}
.bgw .hl{{color:{YEL}}}
"""

def cap_comp(cid, groups):
    parts, tl = [], []
    for gid, s, e, small, big, hl, front, a_in, a_out in groups:
        d = fr(e - s)
        inner = ""
        if small:
            inner += f'<div class="sm"><span id="{gid}-t">{esc(small)}</span></div>'
        if big is not None:
            fs = fit_big(big)
            top = BIG_TOP + (220 - fs) // 3
            inner += f'<div class="bgw" style="top:{top}px"><div class="in" id="{gid}-t" style="font-size:{fs}px">{big_html(big, hl)}</div></div>'
        if not inner: continue
        parts.append(f'<div id="{gid}" class="clip cg" data-start="{s:.3f}" data-duration="{d:.3f}" data-track-index="0">{inner}</div>')
        tgt = f"#{gid}-t"
        if big is not None and a_in:
            rot = -4 if (sum(map(ord, gid)) % 2) else 4
            tl.append(f'tl.fromTo("{tgt}",{{scale:1.7,rotation:{rot},opacity:0,filter:"blur(14px)"}},{{scale:1,rotation:0,opacity:1,filter:"blur(0px)",duration:0.24,ease:"back.out(2.2)"}},{s+0.02:.3f});')
            if d > 0.9:
                tl.append(f'tl.fromTo("{tgt}",{{y:0}},{{y:-10,duration:{d-0.3:.3f},ease:"none"}},{s+0.26:.3f});')
        elif small:
            tl.append(f'tl.fromTo("{tgt}",{{opacity:0,scale:0.6,y:20}},{{opacity:1,scale:1,y:0,duration:0.18,ease:"back.out(2)"}},{s:.3f});')
        if a_out:
            tl.append(f'tl.to("{tgt}",{{opacity:0,scale:{1.08 if big else 0.9},duration:0.07,ease:"power2.in"}},{max(s, e-0.07):.3f});')
    body = "\n".join(parts)
    return f"""<template>
<style>
{FONT_FACES}
{CAP_CSS}
</style>
<div id="root" data-composition-id="{cid}" data-width="1080" data-height="1920" data-layout-allow-overlap data-layout-allow-overflow>
{body}
</div>
<script src="assets/gsap.min.js"></script>
<script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(tl)}
window.__timelines["{cid}"] = tl;
</script>
</template>
"""

# ---------------------------------------------------------------- cards
CARD_CSS = f"""
#root{{position:absolute;inset:0;overflow:hidden}}
.bgc{{position:absolute;inset:0;background:radial-gradient(110% 70% at 50% 40%,#1d1d1d 0%,#0c0c0c 60%,#000 100%)}}
.bgc.ov{{background:linear-gradient(180deg,rgba(0,0,0,.35) 0%,rgba(0,0,0,.72) 30%,rgba(0,0,0,.78) 75%,rgba(0,0,0,.45) 100%)}}
.stripe{{position:absolute;left:-200px;width:1480px;height:70px;background:repeating-linear-gradient(135deg,{YEL} 0 40px,#111 40px 80px);opacity:.95}}
.stage{{position:absolute;inset:0;text-align:center;color:#fff}}
.el{{position:absolute;left:0;width:1080px;text-align:center;white-space:nowrap}}
.lab{{font-family:'MontserratHF';font-weight:800;font-size:44px;color:#fff;letter-spacing:.06em;text-transform:uppercase;opacity:.85}}
.ant{{font-family:'AntonHF';font-weight:400;line-height:1;color:#fff;letter-spacing:.01em}}
.yel{{color:{YEL}}}
.box{{display:inline-block;background:{YEL};color:#000;font-family:'AntonHF';line-height:1;padding:14px 40px 20px;transform:rotate(-2deg);box-shadow:0 0 0 6px #000,0 0 60px rgba(255,210,31,.45)}}
.strike{{display:inline-block;position:relative;font-family:'AntonHF';font-size:170px;color:#8d8d8d;line-height:1}}
.strike i{{position:absolute;left:-16px;right:-16px;top:50%;height:18px;background:{RED};transform-origin:0 50%;border-radius:9px;rotate:-8deg}}
.pill{{display:inline-block;border:5px solid {YEL};border-radius:60px;padding:14px 44px;font-family:'MontserratHF';font-weight:900;font-size:44px;color:{YEL};letter-spacing:.04em}}
.row{{display:flex;align-items:center;margin:0 auto;width:840px;height:120px;background:rgba(15,15,15,.82);border-left:14px solid {YEL};border-radius:16px;padding:0 40px;text-align:left;box-shadow:0 14px 34px rgba(0,0,0,.4)}}
.row .k{{font-family:'MontserratHF';font-weight:800;font-size:40px;color:#fff;letter-spacing:.06em}}
.row .v{{margin-left:auto;font-family:'AntonHF';font-size:76px;color:{YEL};line-height:1}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:11px 16px;width:840px;margin:0 auto}}
.grid div{{font-family:'MontserratHF';font-weight:800;font-size:31px;color:#fff;background:rgba(255,255,255,.07);border-left:8px solid {YEL};padding:9px 16px;text-align:left;border-radius:8px}}
"""

def card_file(cid, dur, els, extra_js="", overlay=False, stripes=True):
    divs, tl = [], []
    for n, (eid, top, inner, delay, kind) in enumerate(els):
        divs.append(f'<div class="el" id="{cid}-{eid}" style="top:{top}px">{inner}</div>')
        sel = f"#{cid}-{eid}"
        if kind == "pop":
            tl.append(f'tl.fromTo("{sel}",{{opacity:0,scale:1.8,filter:"blur(14px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:0.28,ease:"back.out(2)"}},{delay:.3f});')
        elif kind == "rise":
            tl.append(f'tl.fromTo("{sel}",{{opacity:0,y:50,filter:"blur(8px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:0.3,ease:"expo.out"}},{delay:.3f});')
        elif kind == "slide":
            tl.append(f'tl.fromTo("{sel}",{{opacity:0,x:-160,filter:"blur(10px)"}},{{opacity:1,x:0,filter:"blur(0px)",duration:0.32,ease:"expo.out"}},{delay:.3f});')
    stripe_html = ""
    stripe_js = ""
    if stripes:
        stripe_html = f'<div class="stripe" id="{cid}-s1" style="top:110px;rotate:-4deg"></div><div class="stripe" id="{cid}-s2" style="top:1720px;rotate:-4deg"></div>'
        stripe_js = (f'tl.fromTo("#{cid}-s1",{{x:-1500}},{{x:0,duration:0.35,ease:"expo.out"}},0.02);'
                     f'tl.fromTo("#{cid}-s2",{{x:1500}},{{x:0,duration:0.35,ease:"expo.out"}},0.02);'
                     f'tl.fromTo(["#{cid}-s1","#{cid}-s2"],{{backgroundPositionX:0}},{{backgroundPositionX:{int(dur*90)},duration:{dur:.3f},ease:"none"}},0);')
    entry = (f'tl.fromTo("#{cid}-bg",{{opacity:0}},{{opacity:1,duration:0.2,ease:"power2.out"}},0);' if overlay else
             f'tl.fromTo("#{cid}-wrap",{{clipPath:"polygon(0 0,0 0,0 100%,0 100%)"}},{{clipPath:"polygon(0 0,130% 0,100% 100%,-30% 100%)",duration:0.3,ease:"power3.out"}},0);')
    return f"""<template>
<style>
{FONT_FACES}
{CARD_CSS}
</style>
<div id="root" data-composition-id="{cid}" data-width="1080" data-height="1920" data-layout-allow-overlap>
 <div id="{cid}-wrap" style="position:absolute;inset:0">
  <div class="bgc{' ov' if overlay else ''}" id="{cid}-bg"></div>
  {stripe_html}
  <div class="stage" id="{cid}-stage">
{chr(10).join(divs)}
  </div>
 </div>
</div>
<script src="assets/gsap.min.js"></script>
<script>
const tl = gsap.timeline({{ paused: true }});
{entry}
{stripe_js}
{chr(10).join(tl)}
{extra_js}
tl.to("#{cid}-stage",{{opacity:1,duration:{max(0.05, dur-0.01):.3f}}},0);
window.__timelines["{cid}"] = tl;
</script>
</template>
"""

def rel(rid, a_src, card_start):
    return max(0.05, o(rid, a_src) - card_start)

cards_html = {}
for s, e, cid in card_spans:
    dur = fr(e - s)
    if cid == "specs":
        specs = [("BERAT", "17–20 OZ", 29.56), ("PANJANG", '57"', 32.42), ("SAIZ TIP", "9.5 MM", 33.58),
                 ("BALANCING", "44", 36.16), ("GRIP", "29–30", 37.70)]
        els = [("l", 275, '<div class="lab">spesifikasi</div>', 0.1, "rise"),
               ("h", 335, '<div class="ant yel" style="font-size:110px">ARENA BILLIARD</div>', 0.18, "pop")]
        for j, (k, v, t) in enumerate(specs):
            els.append((f"r{j}", 505 + j * 140, f'<div class="row"><div class="k">{k}</div><div class="v">{v}</div></div>', rel("specs", t, s), "slide"))
            sfx("click-soft", s + rel("specs", t, s) + 0.05, 0.9)
        cards_html[cid] = card_file(cid, dur, els, overlay=True, stripes=False)
    elif cid == "price":
        t99 = rel("r9", 54.60, s); t77 = rel("r9", 55.28, s); tsa = rel("r9", 56.28, s)
        els = [("l1", 275, '<div class="lab">harga sebelum ni</div>', 0.1, "rise"),
               ("v1", 335, f'<div class="strike">RM99<i id="price-x"></i></div>', 0.18, "pop"),
               ("l2", 555, '<div class="lab">promo kaw kaw 12.12</div>', t77 - 0.25, "rise"),
               ("v2", 620, '<div class="box" style="font-size:230px">RM77</div>', t77, "pop"),
               ("p", 935, '<div class="ant" style="font-size:130px">SAHAJA!</div>', tsa, "pop"),
               ("n", 1110, '<div class="pill">ARENA BILLIARD</div>', tsa + 0.3, "rise")]
        js = (f'tl.fromTo("#price-x",{{scaleX:0}},{{scaleX:1,duration:0.2,ease:"power3.out"}},{t99:.3f});'
              f'tl.fromTo("#price-v2",{{x:0}},{{keyframes:[{{x:-16,duration:0.04}},{{x:14,duration:0.04}},{{x:-9,duration:0.04}},{{x:5,duration:0.04}},{{x:0,duration:0.04}}]}},{t77+0.2:.3f});')
        sfx("whoosh", s + 0.02, 0.5); sfx("pop", s + t99, 0.5)
        sfx("impact-bass-1", s + t77 + 0.1, 0.6); SHAKES.append(s + t77 + 0.1); sfx("sparkle", s + tsa, 0.35)
        cards_html[cid] = card_file(cid, dur, els, js)
    elif cid == "dates":
        t12 = rel("r10", 58.12, s); t13 = rel("r10", 59.62, s); tsa = rel("r10", 60.62, s)
        els = [("l", 270, '<div class="lab">promo kaw kaw</div>', 0.08, "rise"),
               ("h", 330, '<div class="ant yel" style="font-size:240px">12.12</div>', 0.12, "pop"),
               ("a", 600, '<div class="ant" style="font-size:130px">12 DIS 2026</div>', t12, "slide"),
               ("s", 745, '<div class="lab">hingga</div>', t13 - 0.2, "rise"),
               ("b", 805, '<div class="ant" style="font-size:130px">13 DIS 2026</div>', t13, "slide"),
               ("w", 985, '<div class="box" style="font-size:100px">SABTU &amp; AHAD</div>', tsa, "pop")]
        sfx("whoosh-cinematic", s + 0.05, 0.35); sfx("glitch-1", s + 0.12, 0.35)
        sfx("whoosh-short", s + t12, 0.45); sfx("whoosh-short", s + t13, 0.45); sfx("impact-bass-2", s + tsa, 0.4)
        cards_html[cid] = card_file(cid, dur, els)
    elif cid == "grid":
        cells = "".join(f"<div>{esc(n.title() if n not in ('USJ',) else n)}</div>" for n, _ in BRANCHES)
        els = [("l", 262, '<div class="lab">ada jual di</div>', 0.05, "rise"),
               ("h", 320, '<div class="ant yel" style="font-size:115px">SEMUA CAWANGAN</div>', 0.1, "pop"),
               ("g", 470, f'<div class="grid" id="grid-cells">{cells}</div>', 0.25, "rise")]
        js = f'tl.from("#grid-cells div",{{opacity:0,scale:0.6,duration:0.18,stagger:0.045,ease:"back.out(2)"}},0.25);'
        sfx("whoosh", s + 0.02, 0.5); sfx("sparkle", s + 0.3, 0.3)
        cards_html[cid] = card_file(cid, dur, els, js)
    elif cid == "end":
        els = [("l", 270, '<div class="lab">promo kaw kaw</div>', 0.08, "rise"),
               ("h", 330, '<div class="ant yel" style="font-size:220px">12.12</div>', 0.12, "pop"),
               ("v", 590, '<div class="box" style="font-size:170px">RM77</div>', 0.35, "pop"),
               ("n", 835, '<div class="ant" style="font-size:84px">ARENA BILLIARD</div>', 0.55, "rise"),
               ("d", 950, '<div class="pill" style="font-size:36px">12 – 13 DIS 2026 · SABTU &amp; AHAD</div>', 0.7, "rise"),
               ("c", 1060, '<div class="lab" style="opacity:1">semua cawangan</div>', 0.85, "rise"),
               ("i", 1118, '<div class="ant" style="font-size:100px">IMMORTAL CUE</div>', 0.95, "rise")]
        sfx("whoosh", s + 0.02, 0.5); sfx("impact-bass-1", s + 0.37, 0.45)
        cards_html[cid] = card_file(cid, dur, els)

# ---------------------------------------------------------------- transitions SFX for b-roll
prev_e = -1
for s, e, clip, ms, rate in broll_spans:
    if abs(s - prev_e) > 0.05:
        sfx("whoosh", s, 0.45)
    prev_e = e

# hook transitions
tease_s = o("tease", 54.14); intro_s = o("intro", 2.60)
FLASHES += [tease_s, intro_s]
sfx("whoosh-cinematic", intro_s, 0.35)
sfx("riser", o("tease", 55.28), 0.35)

# ---------------------------------------------------------------- fun FX (emoji, speed lines, bursts, money rain, stamp)
FX = [
    ("emoji", "hook", 0.0, 1.24, "👀"),
    ("lines", "tease", 55.28, 57.52, None), ("burst", "tease", 55.28, 57.52, None), ("rain", "tease", 55.28, 57.52, "💸"),
    ("emoji", "intro", 4.14, 4.98, "😎"),
    ("emoji", "r2", 11.18, 12.26, "🥺"),
    ("hearts", "r3", 17.56, 19.64, "❤️"),
    ("burst", "r4", 19.92, 21.46, None), ("emoji2", "r4", 19.92, 21.46, "✨"),
    ("lines", "r7", 41.32, 43.50, None), ("burst", "r7", 41.32, 43.50, None), ("emoji2", "r7", 41.32, 43.50, "🔥"),
    ("emoji", "r7", 43.70, 44.36, "🤔"),
    ("lines", "r8", 46.84, 48.54, None), ("emoji", "r8", 46.84, 48.54, "🥊"),
    ("emoji", "r11", 64.30, 65.00, "🏃"), ("lines", "r11", 64.30, 65.00, None),
    ("emoji", "r11", 65.14, 65.62, "🤔"),
    ("lines", "r11", 65.70, 66.88, None), ("emoji", "r11", 65.70, 66.88, "😱"), ("stamp", "r11", 65.70, 67.84, "STOK TERHAD"),
    ("multi", "r12", 70.64, 72.10, 1), ("multi", "r12", 72.16, 72.84, 2), ("multi", "r12", 72.90, 73.64, 3),
    ("lines", "r14", 103.30, 104.88, None), ("burst", "r14", 103.30, 104.88, None), ("rain", "r14", 103.30, 104.88, "💸"),
    ("emoji", "r15", 105.56, 106.68, "👋"),
]
def prand(i):  # deterministic 0..1
    x = (i * 2654435761) % 4294967296
    return (x % 10007) / 10007.0

STAR = []
for k in range(32):
    import math
    r = 470 if k % 2 == 0 else 330
    a = math.pi * 2 * k / 32
    STAR.append(f"{540 + r * math.cos(a):.1f},{430 + r * 0.62 * math.sin(a):.1f}")
STAR_SVG = f'<svg width="1080" height="900" viewBox="0 0 1080 900" style="position:absolute;left:0;top:0"><polygon points="{" ".join(STAR)}" fill="#FF3B30" stroke="#000" stroke-width="10" stroke-linejoin="round"/></svg>'
LINES = []
for k in range(56):
    a = math.pi * 2 * (k + prand(k) * 0.6) / 56
    w = 0.010 + prand(k + 99) * 0.014
    r0 = 330 + prand(k + 7) * 160
    pts = [(540 + r0 * math.cos(a), 700 + r0 * math.sin(a)), (540 + 1600 * math.cos(a - w), 700 + 1600 * math.sin(a - w)),
           (540 + 1600 * math.cos(a + w), 700 + 1600 * math.sin(a + w))]
    LINES.append('<polygon points="' + " ".join(f"{x:.0f},{y:.0f}" for x, y in pts) + '"/>')
LINES_SVG = f'<svg width="1080" height="1920" viewBox="0 0 1080 1920" style="position:absolute;left:0;top:0"><g fill="rgba(0,0,0,.6)">{"".join(LINES)}</g></svg>'

fx_items, fx_tl, fx_front, fx_ftl = [], [], [], []
EMO = "font-family:'EmojiHF';line-height:1;position:absolute"
def emo_pop(sel, s, d, side, n):
    fx_tl.append(f'tl.fromTo("{sel}",{{scale:0,rotation:{-40 * side}}},{{scale:1,rotation:0,duration:0.45,ease:"elastic.out(1,0.45)"}},{s:.3f});')
    if d > 0.6:
        fx_tl.append(f'tl.to("{sel}",{{y:-140,duration:{d-0.3:.3f},ease:"sine.out"}},{s+0.3:.3f});')
        reps = max(1, int((d - 0.45) / 0.2))
        fx_tl.append(f'tl.fromTo("{sel}",{{rotation:-12}},{{rotation:12,duration:0.2,yoyo:true,repeat:{reps - 1 if reps % 2 else reps},ease:"sine.inOut"}},{s+0.45:.3f});')
    fx_tl.append(f'tl.to("{sel}",{{opacity:0,scale:0.4,duration:0.1}},{s+d-0.1:.3f});')

for i, (kind, rid, a, b, arg) in enumerate(FX):
    s, e = ospan(rid, a, b)
    for cs_, ce_, cid in card_spans:
        if s < cs_ < e: e = cs_
    if any(cs_ <= s < ce_ for cs_, ce_, _ in card_spans): continue
    d = fr(e - s)
    if d < 0.3: continue
    gid = f"fx{i}"
    inner = ""
    if kind in ("emoji", "emoji2", "multi"):
        if kind == "multi":
            glyphs = [("😤", 930, 760), ("❓", 150, 720), ("❓", 160, 1080), ("😤", 920, 1100)][:{1: 1, 2: 2, 3: 4}[arg]]
        elif kind == "emoji2":
            glyphs = [(arg, 150, 760), (arg, 930, 760)]
        else:
            glyphs = [(arg, 930 if i % 2 else 150, 800)]
        for k, (g, x, y) in enumerate(glyphs):
            inner += f'<div id="{gid}-{k}" style="{EMO};left:{x-90}px;top:{y-90}px;width:180px;height:180px;font-size:150px;text-align:center">{g}</div>'
        for k, (g, x, y) in enumerate(glyphs):
            emo_pop(f"#{gid}-{k}", s + 0.04 + k * 0.07, d - 0.04 - k * 0.07, 1 if x > 540 else -1, k)
        sfx("pop", s + 0.06, 0.35)
        if kind == "multi" and arg == 3: sfx("error", s + 0.1, 0.35); SHAKES.append(s + 0.1)
    elif kind == "hearts":
        for k in range(6):
            x = [140, 930, 230, 860, 120, 960][k]; y0 = 1250 + prand(k) * 150
            inner += f'<div id="{gid}-{k}" style="{EMO};left:{x-60}px;top:{y0:.0f}px;font-size:{100 + int(prand(k+3)*50)}px">{arg}</div>'
            t0 = s + k * 0.16
            fx_tl.append(f'tl.fromTo("#{gid}-{k}",{{y:0,scale:0.3,opacity:0}},{{y:-650,scale:1,opacity:1,duration:{max(0.5, d - k*0.16):.3f},ease:"power1.out"}},{t0:.3f});')
            fx_tl.append(f'tl.fromTo("#{gid}-{k}",{{x:-25}},{{x:25,duration:0.25,yoyo:true,repeat:5,ease:"sine.inOut"}},{t0:.3f});')
            fx_tl.append(f'tl.to("#{gid}-{k}",{{opacity:0,duration:0.12}},{s+d-0.12:.3f});')
        sfx("chime", s + 0.05, 0.3)
    elif kind == "rain":
        for k in range(16):
            x = 40 + prand(k + i) * 1000; t0 = s + prand(k + 50) * max(0.2, d - 0.9)
            inner += f'<div id="{gid}-{k}" style="{EMO};left:{x:.0f}px;top:-200px;font-size:{90 + int(prand(k+11)*60)}px">{arg}</div>'
            fx_tl.append(f'tl.fromTo("#{gid}-{k}",{{y:0,rotation:{-30 + prand(k)*60:.0f}}},{{y:2300,rotation:{-200 + prand(k+5)*400:.0f},duration:{1.0 + prand(k+21)*0.5:.3f},ease:"power1.in"}},{t0:.3f});')
        sfx("sparkle", s + 0.2, 0.35)
    elif kind == "lines":
        inner = f'<div id="{gid}-l" style="position:absolute;inset:0;transform-origin:540px 700px">{LINES_SVG}</div>'
        fx_tl.append(f'tl.fromTo("#{gid}-l",{{opacity:0,scale:1.4}},{{opacity:1,scale:1,duration:0.15}},{s:.3f});')
        t = s + 0.06; k = 0
        while t < s + d - 0.05:
            fx_tl.append(f'tl.set("#{gid}-l",{{rotation:{(k % 3) * 2.2 - 2.2:.1f},scale:{1 + (k % 2) * 0.05}}},{t:.3f});'); t += 0.07; k += 1
    elif kind == "burst":
        inner = f'<div id="{gid}-b" style="position:absolute;left:0;top:{BIG_TOP - 300}px;width:1080px;height:900px;transform-origin:540px 430px">{STAR_SVG}</div>'
        fx_tl.append(f'tl.fromTo("#{gid}-b",{{scale:0,rotation:-25}},{{scale:1,rotation:0,duration:0.35,ease:"back.out(2.4)"}},{s:.3f});')
        fx_tl.append(f'tl.to("#{gid}-b",{{rotation:8,duration:{max(0.1, d-0.45):.3f},ease:"none"}},{s+0.35:.3f});')
        fx_tl.append(f'tl.to("#{gid}-b",{{scale:0,duration:0.1}},{s+d-0.1:.3f});')
    elif kind == "stamp":
        fx_front.append(f'<div id="{gid}" class="clip" data-start="{s:.3f}" data-duration="{d:.3f}" data-track-index="0" style="position:absolute;left:0;top:1080px;width:1080px;text-align:center">'
                        f'<div id="{gid}-s" style="display:inline-block;transform:rotate(-12deg);border:12px solid {RED};border-radius:18px;padding:6px 40px 14px;font-family:\'AntonHF\';font-size:130px;color:{RED};line-height:1;background:rgba(255,255,255,.88);box-shadow:0 10px 30px rgba(0,0,0,.35)">{esc(arg)}</div></div>')
        fx_ftl.append(f'tl.fromTo("#{gid}-s",{{scale:3.2,opacity:0,rotation:-30}},{{scale:1,opacity:1,rotation:-12,duration:0.22,ease:"power4.in"}},{s+0.2:.3f});')
        fx_ftl.append(f'tl.to("#{gid}-s",{{opacity:0,duration:0.08}},{s+d-0.08:.3f});')
        sfx("impact-bass-2", s + 0.42, 0.45); SHAKES.append(s + 0.42)
        continue
    fx_items.append(f'<div id="{gid}" class="clip" data-start="{s:.3f}" data-duration="{d:.3f}" data-track-index="0" style="position:absolute;left:0;top:0;width:1080px;height:1920px">{inner}</div>')

def fx_comp(cid, items, tls):
    return f"""<template>
<style>
@font-face{{font-family:'EmojiHF';src:url('assets/fonts/NotoColorEmoji.ttf') format('truetype');}}
@font-face{{font-family:'AntonHF';font-weight:400;src:url('assets/fonts/Anton-400.ttf') format('truetype');}}
#root{{position:absolute;inset:0;overflow:hidden}}
</style>
<div id="root" data-composition-id="{cid}" data-width="1080" data-height="1920" data-layout-allow-overlap data-layout-allow-overflow>
{chr(10).join(items)}
</div>
<script src="assets/gsap.min.js"></script>
<script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(tls)}
window.__timelines["{cid}"] = tl;
</script>
</template>
"""

# ---------------------------------------------------------------- index.html
os.makedirs(f"{P}/compositions", exist_ok=True)
for f in os.listdir(f"{P}/compositions"):
    os.remove(f"{P}/compositions/{f}")
for cid, h in cards_html.items():
    h = h.replace(f'data-composition-id="{cid}"', f'data-composition-id="card-{cid}"').replace(f'window.__timelines["{cid}"]', f'window.__timelines["card-{cid}"]')
    open(f"{P}/compositions/card-{cid}.html", "w").write(h)
open(f"{P}/compositions/capb.html", "w").write(cap_comp("capb", groups_b))
open(f"{P}/compositions/capf.html", "w").write(cap_comp("capf", groups_f))
open(f"{P}/compositions/fxb.html", "w").write(fx_comp("fxb", fx_items, fx_tl))
open(f"{P}/compositions/fxf.html", "w").write(fx_comp("fxf", fx_front, fx_ftl))

talk, host = [], []
for i, (rid, x, y, s) in enumerate(CLIPS):
    d = (round(y * FPS) - round(x * FPS)) / FPS - 0.001
    talk.append(f'<video id="t{i}" class="clip" src="assets/video/talk.mp4" data-start="{s:.4f}" data-duration="{d:.4f}" data-media-start="{x:.3f}" data-track-index="0" data-has-audio="true" playsinline></video>')
    host.append(f'<video id="h{i}" class="clip" src="assets/video/host.webm" data-start="{s:.4f}" data-duration="{d:.4f}" data-media-start="{x:.3f}" data-track-index="1" muted playsinline data-layout-allow-occlusion></video>')

brolls = []
for j, (s, e, clip, ms, rate) in enumerate(broll_spans):
    brolls.append(f'<div class="bw" id="bw{j}"><video id="b{j}" class="clip" src="assets/video/{clip}.mp4" data-start="{s:.3f}" data-duration="{fr(e-s):.3f}" data-media-start="{ms:.2f}" data-playback-rate="{rate}" data-track-index="{2 + j % 2}" muted playsinline></video></div>')

cards = []
for s, e, cid in card_spans:
    cards.append(f'<div id="card-{cid}" data-composition-id="card-{cid}" data-composition-src="compositions/card-{cid}.html" data-start="{s:.3f}" data-duration="{fr(e-s):.3f}" data-track-index="5" data-track-kind="graphics" data-width="1080" data-height="1920"></div>')

aud = []
lanes_end = []
for n, (name, t_hit, vol) in enumerate(sorted(SFX, key=lambda z: z[1])):
    ms = MSTART.get(name, 0.0)
    st = fr(max(0.0, t_hit - (PEAK[name] - ms) + 1 / FPS))
    d = min(SFXDUR[name] - ms, DUR - st - 0.01)
    lane = next((i for i, le in enumerate(lanes_end) if le <= st), None)
    if lane is None: lanes_end.append(0); lane = len(lanes_end) - 1
    lanes_end[lane] = st + d
    aud.append(f'<audio id="sfx{n}" class="clip" src="assets/sfx/{name}.mp3" data-start="{st:.3f}" data-duration="{d:.3f}" data-media-start="{ms}" data-track-index="{10+lane}" data-volume="{vol}"></audio>')

ztl = []
for zi, kt in enumerate(zoom_keys):
    ztl.append(f'tl.set(["#cam","#camfg"],{{scale:{ZOOMS[zi % len(ZOOMS)]}}},{kt:.3f});')
# "ada jual tak?" x3: escalating zoom
for k, src in enumerate([70.64, 72.16, 72.90]):
    ztl.append(f'tl.set(["#cam","#camfg"],{{scale:{[1.08, 1.22, 1.36][k]}}},{o("r12", src):.3f});')

fx = ['tl.set("#flash",{opacity:0},0);', 'tl.set("#shake",{x:0,y:0},0);']
for t in sorted(set(round(x, 3) for x in FLASHES)):
    fx.append(f'tl.fromTo("#flash",{{opacity:0.9}},{{opacity:0,duration:0.24,ease:"power2.out"}},{t:.3f});')
for t in sorted(set(round(x, 3) for x in SHAKES)):
    fx.append(f'tl.fromTo("#shake",{{x:0,y:0}},{{keyframes:[{{x:-22,y:12,duration:0.035}},{{x:18,y:-10,duration:0.035}},{{x:-12,y:8,duration:0.035}},{{x:8,y:-5,duration:0.035}},{{x:-4,y:2,duration:0.035}},{{x:0,y:0,duration:0.035}}]}},{t:.3f});')
for j, (s, e, clip, ms, rate) in enumerate(broll_spans):
    fx.append(f'tl.fromTo("#bw{j}",{{scale:1.18,rotation:{-2 if j % 2 else 2}}},{{scale:1.02,rotation:0,duration:{fr(e-s):.3f},ease:"power2.out"}},{s:.3f});')

index = f"""<!doctype html>
<html lang="ms">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="assets/gsap.min.js"></script>
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:1080px; height:1920px; overflow:hidden; background:#000; }}
#root {{ position:relative; width:1080px; height:1920px; overflow:hidden; background:#000; }}
#shake {{ position:absolute; left:-30px; top:-30px; width:1140px; height:1980px; }}
#shake > .inner {{ position:absolute; left:30px; top:30px; width:1080px; height:1920px; transform:scale(1.03); transform-origin:50% 50%; }}
.layer {{ position:absolute; left:0; top:0; width:1080px; height:1920px; }}
#cam, #camfg {{ transform-origin:52% 22%; }}
#cam video, #camfg video, .bw video {{ position:absolute; left:0; top:0; width:1080px; height:1920px; object-fit:cover; }}
#cam {{ z-index:1; }}
#fxb {{ z-index:2; }}
#capb {{ z-index:2; }}
#fxf {{ z-index:6; }}
#camfg {{ z-index:3; }}
#brolls {{ z-index:4; overflow:hidden; }}
.bw {{ position:absolute; left:0; top:0; width:1080px; height:1920px; transform-origin:50% 50%; }}
#cards {{ z-index:5; }}
#capf {{ z-index:6; }}
#flash {{ z-index:7; background:#fff; opacity:0; pointer-events:none; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR:.3f}" data-width="1080" data-height="1920" data-fps="30">
 <div id="shake"><div class="inner">
  <div id="cam" class="layer">
{chr(10).join(talk)}
  </div>
  <div id="fxb" class="layer" data-composition-id="fxb" data-composition-src="compositions/fxb.html" data-start="0" data-duration="{DUR:.3f}" data-track-index="7" data-track-kind="graphics" data-width="1080" data-height="1920"></div>
  <div id="capb" class="layer" data-composition-id="capb" data-composition-src="compositions/capb.html" data-start="0" data-duration="{DUR:.3f}" data-track-index="4" data-track-kind="captions" data-width="1080" data-height="1920"></div>
  <div id="camfg" class="layer" data-layout-allow-occlusion>
{chr(10).join(host)}
  </div>
  <div id="brolls" class="layer">
{chr(10).join(brolls)}
  </div>
  <div id="cards" class="layer">
{chr(10).join(cards)}
  </div>
  <div id="capf" class="layer" data-composition-id="capf" data-composition-src="compositions/capf.html" data-start="0" data-duration="{DUR:.3f}" data-track-index="6" data-track-kind="captions" data-width="1080" data-height="1920"></div>
  <div id="fxf" class="layer" data-composition-id="fxf" data-composition-src="compositions/fxf.html" data-start="0" data-duration="{DUR:.3f}" data-track-index="8" data-track-kind="graphics" data-width="1080" data-height="1920"></div>
 </div></div>
 <div id="flash" class="layer"></div>
{chr(10).join(aud)}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(ztl)}
{chr(10).join(fx)}
tl.to("#flash",{{opacity:0,duration:0.01}},{DUR-0.05:.3f});
window.__timelines = window.__timelines || {{}};
window.__timelines["main"] = tl;
</script>
</body>
</html>
"""
open(f"{P}/index.html", "w").write(index)
json.dump({"clips": CLIPS, "talk_end": TALK_END, "dur": DUR, "broll": broll_spans, "cards": card_spans,
           "sfx": SFX, "shakes": SHAKES}, open(f"{P}/edl.json", "w"), indent=1)
print(f"clips={len(CLIPS)} talk_end={TALK_END:.2f} dur={DUR:.2f} caps_b={len(groups_b)} caps_f={len(groups_f)} sfx={len(SFX)}")
