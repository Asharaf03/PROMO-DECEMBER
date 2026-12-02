#!/usr/bin/env python3
"""Generates the HyperFrames project (index.html + compositions/) for the
Immortal Cue December promo from an edit decision list in source time.

Source clip: assets/video/talk.mp4 (tone-mapped SDR of IMG_6009, 1080x1920@30).
Host cutout:  assets/video/host.webm (alpha, same timing as talk.mp4).
"""
import json, os, sys, html

P = sys.argv[1]  # project dir
TX = json.load(open(sys.argv[2]))  # whisper json (source time)
WORDS = [w for s in TX["segments"] for w in s["words"]]
FPS = 30

def fr(t):  # snap to frame
    return round(t * FPS) / FPS

# ---------------------------------------------------------------- EDL
# (id, src_start, src_end)  — kept ranges in playback order
RANGES = [
    ("hook",  9.44, 13.24),   # "dah nak hujung tahun ... takkan tak ada promosi?"
    ("tease", 37.10, 39.46),  # "promo disember dia akan jadi RM399" (over b-roll)
    ("intro", 0.00, 3.02),    # salam + Acap Trump from Immortal Cue
    ("r2",   15.96, 18.66),   # promosi kita kali ni kita bawa banyak cue
    ("r3",   18.90, 20.80),   # tapi aku bawa keluar 2 batang
    ("r4",   22.08, 32.92),   # 2 version, MD Victory Premium, 3/4, 17-19oz, solid
    ("r5",   33.50, 39.46),   # extension, RM499 -> RM399
    ("r6",   39.74, 41.52),   # dapat sekali dengan PU leather case
    ("r7",   42.54, 45.14),   # harga asal RM180, free
    ("r8",   45.32, 49.54),   # extension 6 inci, RM39
    ("r9",   52.80, 55.40),   # total kau dah jimat berapa
    ("r10",  55.72, 61.92),   # MD Victory 13 Splice
    ("r11",  62.48, 64.70),   # splicing cantik
    ("r12",  65.30, 68.68),   # 17-19 oz, RM499
    ("r13",  69.14, 72.64),   # dapat PU leather case + extension 6 inci
    ("r14",  72.66, 80.54),   # ring titanium RM199 included
    ("r15",  80.82, 83.62),   # kau spend RM499 kau dah jimat berapa
    ("r16",  84.44, 88.36),   # kat mana nak dapatkan ... promosi disember
    ("r17",  88.30, 96.40),   # semua cawangan ... 1 - 31 disember
    ("r18",  96.68, 99.40),   # ingat snooker ingat Immortal Cue, let's go
]
GAP_CUT = 0.34  # drop internal silences longer than this
TAIL_HOLD = 2.2  # end card hold after last word

def split_range(a, b):
    ws = [w for w in WORDS if w["start"] >= a - 0.02 and w["end"] <= b + 0.02]
    out, cs = [], a
    for w1, w2 in zip(ws, ws[1:]):
        if w2["start"] - w1["end"] > GAP_CUT:
            out.append((cs, w1["end"] + 0.08)); cs = w2["start"] - 0.05
    out.append((cs, b))
    return out

CLIPS = []  # (range_id, src_a, src_b, out_start)
nf = 0
for rid, a, b in RANGES:
    for x, y in split_range(a, b):
        fa, fb = round(x * FPS), round(y * FPS)
        if fb - fa < 3: continue
        CLIPS.append((rid, fa / FPS, fb / FPS, nf / FPS)); nf += fb - fa
TALK_END = nf / FPS
DUR = fr(TALK_END + TAIL_HOLD)

def o(rid, src):
    """source time inside range rid -> output time"""
    best = None
    for r, x, y, s in CLIPS:
        if r != rid: continue
        if x - 1e-6 <= src <= y + 1e-6: return fr(s + src - x)
        if src < x and best is None: return fr(s)  # inside a removed gap -> next clip
        best = s + y - x
    return fr(best)

# ---------------------------------------------------------------- captions
# (range, src_start, src_end, small, big, highlight_last_word)
CAPS = [
    ("hook", 9.44, 10.54, "bang, dah nak", "HUJUNG TAHUN", False),
    ("hook", 10.54, 11.36, "bulan", "DISEMBER", True),
    ("hook", 11.36, 13.24, "takkan tak ada", "PROMOSI?", True),
    ("tease", 37.10, 38.50, "tapi promo disember", "JADI...", False),
    ("tease", 38.50, 39.46, "", "RM399!", True),
    ("intro", 0.10, 1.26, "you guys,", "ASSALAMUALAIKUM", False),
    ("intro", 1.30, 2.06, "semua bersama aku", "ACAP TRUMP", True),
    ("intro", 2.06, 3.02, "from", "IMMORTAL CUE", True),
    ("r2", 15.96, 17.40, "promosi kita", "KALI NI", False),
    ("r2", 17.40, 18.66, "kita bawa banyak", "CUE", True),
    ("r3", 18.90, 20.80, "tapi aku bawa keluar", "2 BATANG", True),
    ("r4", 22.08, 24.72, "kat depan aku ni ada", "2 VERSION", True),
    ("r4", 24.72, 26.12, "tapi brand yang", "SAMA", False),
    ("r4", 26.12, 27.38, "iaitu", "MD VICTORY", True),
    ("r4", 27.38, 28.32, "", "PREMIUM 3/4", True),
    ("r4", 28.36, 30.12, "didatangi dengan joint", "3/4", False),
    ("r4", 30.12, 31.84, "berat", "17-19 OZ", True),
    ("r4", 31.96, 32.92, "kayu memang", "SOLID", False),
    ("r5", 33.50, 34.86, "siap dengan", "EXTENSION", False),
    ("r6", 39.74, 41.52, "dapat sekali dengan", "PU LEATHER CASE", True),
    ("r10", 55.72, 57.36, "dan seterusnya ada", "1 LAGI", False),
    ("r10", 57.36, 59.66, "batang kayu iaitu", "MD VICTORY", True),
    ("r10", 59.94, 61.92, "tapi yang ni version", "13 SPLICE", True),
    ("r11", 62.48, 64.70, "dia ada splicing yang", "CANTIK", True),
    ("r12", 65.30, 67.40, "berat pun sama", "17-19 OZ", False),
    ("r12", 67.50, 68.68, "harga", "RM499", True),
    ("r14", 72.66, 74.38, "tapi yang", "BEST", False),
    ("r14", 74.38, 76.30, "siap datang dengan", "RING TITANIUM", True),
    ("r16", 84.44, 86.50, "so kat mana korang nak", "DAPATKAN?", False),
    ("r16", 86.50, 88.36, "promosi", "DISEMBER", True),
    ("r17", 88.30, 91.12, "dekat semua cawangan", "IMMORTAL CUE", True),
    ("r17", 91.12, 92.50, "yang", "TERDEKAT", False),
    ("r18", 96.68, 98.55, "ingat snooker, ingat", "IMMORTAL CUE", True),
    ("r18", 98.58, 99.40, "", "LET'S GO!", True),
]

# ---------------------------------------------------------------- b-roll
# (range, src_anchor, clip, dur)
BROLL = [
    ("tease", 37.10, "broll_6014", 0.80),
    ("tease", 37.90, "broll_6016", 0.70),
    ("tease", 38.60, "broll_6011", 0.86),
    ("r4", 23.04, "broll_6013", 2.20),
    ("r4", 26.12, "broll_6015", 1.80),
    ("r4", 28.36, "broll_6018", 1.86),
    ("r6", 39.74, "broll_6017", 1.78),
    ("r10", 58.24, "broll_6016", 2.00),
    ("r11", 62.48, "broll_6010", 2.10),
    ("r12", 65.30, "broll_6014", 1.70),
]
BROLL_MEDIA_START = {"broll_6017": 0.6}

# ---------------------------------------------------------------- cards
# (card id, range, src_start, src_end)
CARDS = [
    ("price", "r5", 34.86, 39.46),
    ("freecase", "r7", 42.54, 45.14),
    ("freeext", "r8", 45.32, 49.54),
    ("save1", "r9", 52.80, 55.40),
    ("bundle", "r13", 69.14, 72.64),
    ("ring", "r14", 76.52, 80.54),
    ("save2", "r15", 80.82, 83.62),
    ("dates", "r17", 92.50, 96.40),
]

def ospan(rid, a, b):
    s = o(rid, a); e = o(rid, b)
    if rid == "r18" and b >= 99.39: e = TALK_END
    return s, max(e, s + 0.3)

broll_spans = []
for rid, a, clip, d in BROLL:
    s = o(rid, a); broll_spans.append((s, fr(s + d), clip))
card_spans = []
for cid, rid, a, b in CARDS:
    s, e = ospan(rid, a, b); card_spans.append((s, e, cid))
card_spans.append((TALK_END, DUR, "end"))

def covered(s, e):
    for a, b, _ in broll_spans + card_spans:
        if a < e - 0.05 and b > s + 0.05: return True
    return False

# ---------------------------------------------------------------- punch-ins
# scale per caption group start while the host is on screen (hard cuts)
ZOOMS = [1.0, 1.12, 1.04, 1.18]
zoom_keys = sorted(set([0.0] + [ospan(c[0], c[1], c[2])[0] for c in CAPS] + [c[3] for c in CLIPS]))

# ---------------------------------------------------------------- SFX
SFX = []  # (file, out_time_of_hit, peak_offset, volume)
SFXDUR = {"whoosh": 0.575, "whoosh-cinematic": 4.3, "pop": 0.72, "impact-bass-1": 2.1, "sparkle": 1.8, "click-soft": 0.366}
PEAK = {"whoosh": 0.162, "whoosh-cinematic": 2.503, "pop": 0.12, "impact-bass-1": 0.073,
        "sparkle": 0.027, "click-soft": 0.073}
def sfx(name, t_hit, vol):
    SFX.append((name, t_hit, vol))

wh = ["whoosh", "whoosh-cinematic"]
k = 0
for s, e, clip in broll_spans:
    if clip in ("broll_6016", "broll_6011") and s < 5: continue  # tease montage: one whoosh only
    sfx(wh[k % 2], s, 0.55 if wh[k % 2] == "whoosh" else 0.35); k += 1
for s, e, cid in card_spans:
    sfx(wh[k % 2], s, 0.55 if wh[k % 2] == "whoosh" else 0.35); k += 1

# ---------------------------------------------------------------- HTML
def esc(x): return html.escape(x, quote=True)

from PIL import ImageFont
_F900 = ImageFont.truetype(os.path.join(P, "assets/fonts/Montserrat-900.ttf"), 100)
def fit_big(big, hl, maxw=930, maxfs=190):
    w = _F900.getlength(big) * 0.98 + 12  # letter-spacing -0.02em
    pad = 44 if hl else 0
    fs = (maxw - pad) / (w / 100.0)
    return int(min(maxfs, fs))

def big_html(big, hl):
    words = big.split(" ")
    if hl and len(words) > 1:
        return f'<span class="w">{esc(" ".join(words[:-1]))}</span> <span class="w hl">{esc(words[-1])}</span>'
    return f'<span class="w{" hl" if hl else ""}">{esc(big)}</span>'

groups_b, groups_f = [], []
for i, (rid, a, b, small, big, hl) in enumerate(CAPS):
    s, e = ospan(rid, a, b)
    if i == 0: s = 0.0
    for cs_, ce_, _ in card_spans:
        if s < cs_ < e: e = cs_
        if cs_ <= s < ce_: s = ce_
    if e - s < 0.25: continue
    groups_f.append((f"gs{i}", s, e, small, None, hl, True, True, True))
    # split the big word at b-roll/card edges: behind the host while the host is
    # on screen, in front only while b-roll or a card covers the host
    cuts = sorted(set([s, e] + [x for a2, b2, _ in broll_spans + card_spans for x in (a2, b2) if s < x < e]))
    parts = [(a2, b2, covered(a2, b2)) for a2, b2 in zip(cuts, cuts[1:]) if b2 - a2 > 0.02]
    merged = []
    for a2, b2, cv in parts:
        if merged and merged[-1][2] == cv: merged[-1][1] = b2
        else: merged.append([a2, b2, cv])
    for k2, (a2, b2, cv) in enumerate(merged):
        gid = f"gb{i}" + (f"p{k2}" if len(merged) > 1 else "")
        (groups_f if cv else groups_b).append((gid, a2, b2, None, big, hl, cv, k2 == 0, k2 == len(merged) - 1))

# pop SFX on highlight words that land over b-roll/talk (not every one: every other)
for gid, s, e, small, big, hl, front, a_in, a_out in groups_b + groups_f:
    if not a_in: continue
    if big and big.rstrip("!?.") in ("PROMOSI", "ACAP TRUMP", "13 SPLICE", "PREMIUM 3/4"): sfx("pop", s + 0.06, 0.5)

FONT_FACES = "\n".join(
    f"@font-face{{font-family:'MontserratHF';font-weight:{w};src:url('assets/fonts/Montserrat-{w}.ttf') format('truetype');}}"
    for w in (500, 700, 800, 900))

CAP_CSS = """
#root{position:absolute;inset:0;overflow:visible}
.cg{position:absolute;left:0;top:0;width:1080px;height:1920px;overflow:visible}
.sm{position:absolute;left:0;width:1080px;top:455px;text-align:center;font-family:'MontserratHF';font-weight:700;
    font-size:46px;color:#fff;text-shadow:0 3px 14px rgba(0,0,0,.55),0 1px 3px rgba(0,0,0,.6);letter-spacing:.005em}
.bgw{position:absolute;left:0;width:1080px;text-align:center;overflow:visible}
.bgw .in{display:inline-block;transform-origin:50% 60%;white-space:nowrap;font-family:'MontserratHF';font-weight:900;
    line-height:1;letter-spacing:-.02em;color:#fff}
.bgw .w{display:inline-block;padding:6px 6px}
.bgw .hl{background:#2B44C8;color:#fff;padding:10px 22px 14px;box-shadow:0 10px 30px rgba(10,20,80,.35)}
.behind .in{text-shadow:0 8px 0 rgba(11,22,72,.55),0 14px 40px rgba(0,0,0,.35)}
.front .in{text-shadow:0 6px 24px rgba(0,0,0,.5)}
"""

def cap_comp(cid, groups, cls):
    parts, tl = [], []
    for gid, s, e, small, big, hl, front, a_in, a_out in groups:
        d = fr(e - s)
        inner = ""
        if small is not None and small:
            inner += f'<div class="sm" id="{gid}-t">{esc(small)}</div>'
        if big is not None:
            fs = fit_big(big, hl)
            top = 545
            inner += f'<div class="bgw {"front" if front else "behind"}" style="top:{top}px"><div class="in" id="{gid}-t" style="font-size:{fs}px">{big_html(big, hl)}</div></div>'
        if not inner: continue
        parts.append(f'<div id="{gid}" class="clip cg" data-start="{s:.3f}" data-duration="{d:.3f}" data-track-index="0">{inner}</div>')
        tgt = f"#{gid}-t"
        if big is not None and not a_in:
            pass
        elif big is not None:
            tl.append(f'tl.fromTo("{tgt}",{{scale:1.35,opacity:0,filter:"blur(10px)"}},{{scale:1,opacity:1,filter:"blur(0px)",duration:0.28,ease:"back.out(1.6)"}},{s+0.03:.3f});')
        else:
            tl.append(f'tl.fromTo("{tgt}",{{opacity:0,y:14,filter:"blur(6px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:0.18,ease:"power3.out"}},{s:.3f});')
        if a_out:
            tl.append(f'tl.to("{tgt}",{{opacity:0,duration:0.08,ease:"power2.in"}},{max(s, e-0.08):.3f});')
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

# ---------------------------------------------------------------- cards (scene files)
CARD_CSS = """
#root{position:absolute;inset:0;overflow:hidden}
.bgc{position:absolute;inset:0;background:radial-gradient(120% 80% at 50% 38%,#ffffff 0%,#f1f3f8 55%,#dfe3ec 100%)}
.stage{position:absolute;inset:0;font-family:'MontserratHF';text-align:center;color:#17246B}
.el{position:absolute;left:0;width:1080px;text-align:center;white-space:nowrap}
.lab{font-weight:700;font-size:46px;color:#4a5068}
.navy{font-weight:900;font-size:120px;color:#17246B;letter-spacing:-.02em;line-height:1}
.box{display:inline-block;background:#2B44C8;color:#fff;font-weight:900;letter-spacing:-.02em;line-height:1;padding:18px 34px 24px;box-shadow:0 18px 40px rgba(20,40,140,.28)}
.strike{display:inline-block;position:relative;font-weight:900;font-size:130px;color:#9aa0ae;letter-spacing:-.02em;line-height:1}
.strike i{position:absolute;left:-12px;right:-12px;top:52%;height:14px;background:#E0313F;transform-origin:0 50%;border-radius:7px}
.pill{display:inline-block;border:5px solid #17246B;border-radius:60px;padding:16px 42px;font-weight:800;font-size:42px;color:#17246B;background:#fff}
.row{display:flex;align-items:center;gap:30px;margin:0 auto;width:860px;height:150px;background:#fff;border-left:12px solid #2B44C8;border-radius:22px;
     box-shadow:0 14px 34px rgba(20,30,80,.16);padding:0 36px;text-align:left}
.row .ck{width:84px;height:84px;border-radius:50%;background:#2B44C8;flex:none;position:relative}
.row .ck:after{content:"";position:absolute;left:24px;top:18px;width:22px;height:38px;border:solid #fff;border-width:0 10px 10px 0;transform:rotate(45deg)}
.row .tx{font-weight:800;font-size:46px;color:#17246B}
.row .vl{margin-left:auto;font-weight:700;font-size:34px;color:#8a90a2}
.cal{width:250px;height:250px;margin:0 auto;position:relative}
.cal .bd{position:absolute;left:0;top:26px;width:250px;height:224px;border:9px solid #2B44C8;border-radius:30px;background:#fff;box-sizing:border-box}
.cal .hd{position:absolute;left:0;top:26px;width:250px;height:76px;background:#2B44C8;border-radius:30px 30px 0 0}
.cal .rg{position:absolute;top:0;width:22px;height:62px;background:#17246B;border-radius:11px}
.cal .d{position:absolute;width:40px;height:32px;border-radius:8px;background:#c9d1ee}
.eq{font-weight:800;font-size:44px;color:#17246B}
.big{font-size:200px}
"""

def card_file(cid, dur, els, extra_js=""):
    divs, tl = [], []
    for n, (eid, top, inner, delay, kind) in enumerate(els):
        divs.append(f'<div class="el" id="{cid}-{eid}" style="top:{top}px">{inner}</div>')
        sel = f"#{cid}-{eid}"
        if kind == "pop":
            tl.append(f'tl.fromTo("{sel}",{{opacity:0,scale:1.4,filter:"blur(12px)"}},{{opacity:1,scale:1,filter:"blur(0px)",duration:0.32,ease:"back.out(1.7)"}},{delay:.3f});')
        elif kind == "rise":
            tl.append(f'tl.fromTo("{sel}",{{opacity:0,y:40,filter:"blur(8px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:0.34,ease:"expo.out"}},{delay:.3f});')
        elif kind == "slide":
            tl.append(f'tl.fromTo("{sel}",{{opacity:0,x:-120,filter:"blur(10px)"}},{{opacity:1,x:0,filter:"blur(0px)",duration:0.36,ease:"expo.out"}},{delay:.3f});')
    return f"""<template>
<style>
{FONT_FACES}
{CARD_CSS}
</style>
<div id="root" data-composition-id="{cid}" data-width="1080" data-height="1920" data-layout-allow-overlap>
  <div class="bgc"></div>
  <div class="stage" id="{cid}-stage">
{chr(10).join(divs)}
  </div>
</div>
<script src="assets/gsap.min.js"></script>
<script>
const tl = gsap.timeline({{ paused: true }});
tl.fromTo("#{cid}-stage",{{clipPath:"circle(0% at 50% 48%)"}},{{clipPath:"circle(150% at 50% 48%)",duration:0.34,ease:"power3.out"}},0);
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
cmap = {c[0]: c for c in CARDS}
for s, e, cid in card_spans:
    dur = fr(e - s)
    if cid == "price":
        t499 = rel("r5", 35.52, s); t399 = rel("r5", 38.50, s); tpro = rel("r5", 37.14, s)
        els = [("l1", 520, '<div class="lab">harga asal</div>', t499 - 0.25, "rise"),
               ("v1", 600, '<div class="strike">RM499<i id="price-x"></i></div>', t499, "pop"),
               ("l2", 840, '<div class="lab">promo disember</div>', tpro, "rise"),
               ("v2", 920, '<div class="box big">RM399</div>', t399, "pop"),
               ("p", 1210, '<div class="pill">MD Victory Premium 3/4</div>', t399 + 0.35, "rise")]
        js = f'tl.fromTo("#price-x",{{scaleX:0}},{{scaleX:1,duration:0.22,ease:"power3.out"}},{t499+0.45:.3f});'
        sfx("pop", s + t499, 0.55); sfx("impact-bass-1", s + t399, 0.4)
        cards_html[cid] = card_file(cid, dur, els, js)
    elif cid in ("freecase", "freeext"):
        name1, name2, val = ("PU LEATHER", "CASE", "RM180") if cid == "freecase" else ("EXTENSION", "6 INCI", "RM39")
        lab = "dapat sekali dengan" if cid == "freecase" else "bonus lagi"
        tfree = rel("r7", 44.58, s) if cid == "freecase" else 0.25
        tval = rel("r7", 43.56, s) if cid == "freecase" else rel("r8", 48.70, s)
        els = [("l", 520, f'<div class="lab">{lab}</div>', 0.12, "rise"),
               ("n1", 620, f'<div class="navy">{name1}</div>', 0.22, "rise"),
               ("n2", 750, f'<div class="navy">{name2}</div>', 0.30, "rise"),
               ("pl", 930, f'<div class="pill">harga asal {val}</div>', tval, "rise"),
               ("fr", 1080, '<div class="box big">FREE</div>', tfree, "pop")]
        sfx("pop", s + tfree, 0.55)
        cards_html[cid] = card_file(cid, dur, els)
    elif cid in ("save1", "save2"):
        if cid == "save1":
            items = [("Diskaun kayu", 100), ("PU Leather Case", 180), ("Extension 6 inci", 39)]
            head = "MD Victory Premium 3/4"
        else:
            items = [("PU Leather Case", 180), ("Extension 6 inci", 39), ("Ring Titanium", 199)]
            head = "MD Victory 13 Splice"
        total = sum(v for _, v in items)
        els = [("h", 430, f'<div class="lab">{head}</div>', 0.08, "rise")]
        for j, (nm, v) in enumerate(items):
            els.append((f"r{j}", 520 + j * 175, f'<div class="row"><div class="ck"></div><div class="tx">{nm}</div><div class="vl">RM{v}</div></div>', 0.18 + j * 0.16, "slide"))
            sfx("click-soft", s + 0.18 + j * 0.16 + 0.05, 0.9)
        tt = 0.18 + len(items) * 0.16 + 0.15
        els.append(("l", 1080, '<div class="lab">kau jimat</div>', tt, "rise"))
        els.append(("t", 1150, f'<div class="box big">RM<span id="{cid}-num">0</span></div>', tt + 0.05, "pop"))
        js = (f'const {cid}C={{v:0}};tl.fromTo({cid}C,{{v:0}},{{v:{total},duration:0.9,ease:"power2.out",'
              f'onUpdate:()=>{{document.getElementById("{cid}-num").textContent=Math.round({cid}C.v);}}}},{tt+0.1:.3f});')
        sfx("impact-bass-1", s + tt + 1.0, 0.3)
        cards_html[cid] = card_file(cid, dur, els, js)
    elif cid == "bundle":
        rows = ["PU LEATHER CASE", "EXTENSION 6 INCI", "RING TITANIUM"]
        els = [("h", 420, '<div class="lab">MD Victory 13 Splice</div>', 0.08, "rise"),
               ("p", 500, '<div class="box" style="font-size:140px">RM499</div>', 0.18, "pop"),
               ("l", 720, '<div class="lab">dah termasuk</div>', 0.4, "rise")]
        for j, r in enumerate(rows):
            els.append((f"r{j}", 810 + j * 180, f'<div class="row"><div class="ck"></div><div class="tx">{r}</div></div>', 0.55 + j * 0.45, "slide"))
            sfx("click-soft", s + 0.55 + j * 0.45 + 0.05, 0.9)
        cards_html[cid] = card_file(cid, dur, els)
    elif cid == "ring":
        tv = rel("r14", 77.76, s); tin = rel("r14", 79.52, s)
        els = [("l", 520, '<div class="lab">siap datang dengan</div>', 0.1, "rise"),
               ("n1", 610, '<div class="navy" style="font-size:150px">RING</div>', 0.2, "rise"),
               ("n2", 770, '<div class="box" style="font-size:130px">TITANIUM</div>', 0.3, "pop"),
               ("pl", 1000, '<div class="pill">harga asal RM199</div>', tv, "rise"),
               ("in", 1130, '<div class="navy" style="font-size:96px">DAH INCLUDE!</div>', tin, "pop")]
        sfx("sparkle", s + 0.3, 0.35); sfx("pop", s + tin, 0.55)
        cards_html[cid] = card_file(cid, dur, els)
    elif cid == "dates":
        t1 = rel("r17", 92.96, s); t31 = rel("r17", 94.14, s)
        cal = ('<div class="cal"><div class="bd"></div><div class="hd"></div><div class="rg" style="left:62px"></div><div class="rg" style="left:166px"></div>'
               + "".join(f'<div class="d" style="left:{36+c*68}px;top:{126+r*58}px{";background:#2B44C8" if (r,c)==(1,2) else ""}"></div>' for r in range(2) for c in range(3)) + '</div>')
        els = [("c", 380, cal, 0.05, "pop"),
               ("l", 680, '<div class="lab">promosi sah dari</div>', 0.2, "rise"),
               ("a", 760, '<div class="navy" style="font-size:104px">1 DIS 2026</div>', t1, "rise"),
               ("s", 880, '<div class="lab">sampai</div>', t31 - 0.15, "rise"),
               ("b", 950, '<div class="box" style="font-size:104px">31 DIS 2026</div>', t31, "pop"),
               ("w", 1150, '<div class="lab">di semua cawangan</div>', t31 + 0.5, "rise"),
               ("i", 1215, '<div class="navy" style="font-size:72px">IMMORTAL CUE</div>', t31 + 0.6, "rise")]
        sfx("pop", s + t31, 0.55)
        cards_html[cid] = card_file(cid, dur, els)
    elif cid == "end":
        els = [("l", 600, '<div class="lab">ingat snooker, ingat</div>', 0.1, "rise"),
               ("n", 680, '<div class="box" style="font-size:104px">IMMORTAL CUE</div>', 0.2, "pop"),
               ("p", 900, '<div class="navy" style="font-size:84px">PROMO DISEMBER</div>', 0.45, "rise"),
               ("d", 1010, '<div class="pill">1 Dis 2026 – 31 Dis 2026</div>', 0.6, "rise")]
        sfx("impact-bass-1", s + 0.2, 0.35)
        cards_html[cid] = card_file(cid, dur, els)

# ---------------------------------------------------------------- index.html
os.makedirs(f"{P}/compositions", exist_ok=True)
for cid, h in cards_html.items():
    open(f"{P}/compositions/card-{cid}.html", "w").write(h)
open(f"{P}/compositions/capb.html", "w").write(cap_comp("capb", groups_b, "behind"))
open(f"{P}/compositions/capf.html", "w").write(cap_comp("capf", groups_f, "front"))

talk, host = [], []
for i, (rid, x, y, s) in enumerate(CLIPS):
    d = fr(y - x)
    d = (round(y * FPS) - round(x * FPS)) / FPS - 0.001
    talk.append(f'<video id="t{i}" class="clip" src="assets/video/talk.mp4" data-start="{s:.4f}" data-duration="{d:.4f}" data-media-start="{x:.3f}" data-track-index="0" data-has-audio="true" playsinline></video>')
    host.append(f'<video id="h{i}" class="clip" src="assets/video/host.webm" data-start="{s:.4f}" data-duration="{d:.4f}" data-media-start="{x:.3f}" data-track-index="1" muted playsinline data-layout-allow-occlusion></video>')

brolls = []
for j, (s, e, clip) in enumerate(broll_spans):
    ms = BROLL_MEDIA_START.get(clip, 0.0)
    brolls.append(f'<div class="bw" id="bw{j}"><video id="b{j}" class="clip" src="assets/video/{clip}.mp4" data-start="{s:.3f}" data-duration="{fr(e-s):.3f}" data-media-start="{ms:.2f}" data-track-index="2" muted playsinline></video></div>')

cards = []
for s, e, cid in card_spans:
    cards.append(f'<div id="card-{cid}" data-composition-id="card-{cid}" data-composition-src="compositions/card-{cid}.html" data-start="{s:.3f}" data-duration="{fr(e-s):.3f}" data-track-index="3" data-track-kind="graphics" data-width="1080" data-height="1920"></div>')

# fix scene ids inside card files to match host ids
for s, e, cid in card_spans:
    f = f"{P}/compositions/card-{cid}.html"
    txt = open(f).read().replace(f'data-composition-id="{cid}"', f'data-composition-id="card-{cid}"').replace(f'window.__timelines["{cid}"]', f'window.__timelines["card-{cid}"]')
    open(f, "w").write(txt)

aud = []
MSTART = {"whoosh-cinematic": 1.9}
lanes_end = []
for n, (name, t_hit, vol) in enumerate(sorted(SFX, key=lambda z: z[1])):
    ms = MSTART.get(name, 0.0)
    st = fr(max(0.0, t_hit - (PEAK[name] - ms) + 1 / FPS))
    d = min(SFXDUR[name] - ms if name in MSTART else SFXDUR[name], DUR - st - 0.01)
    lane = next((i for i, le in enumerate(lanes_end) if le <= st), None)
    if lane is None: lanes_end.append(0); lane = len(lanes_end) - 1
    lanes_end[lane] = st + d
    aud.append(f'<audio id="sfx{n}" class="clip" src="assets/sfx/{name}.mp3" data-start="{st:.3f}" data-duration="{d:.3f}" data-media-start="{ms}" data-track-index="{7+lane}" data-volume="{vol}"></audio>')

# punch-in timeline: zoom state per key, reset to 1.0 behind b-roll/cards
ztl = []
zi = 0
for kt in zoom_keys:
    z = ZOOMS[zi % len(ZOOMS)]; zi += 1
    ztl.append(f'tl.set(["#cam","#camfg"],{{scale:{z}}},{kt:.3f});')
# flash on hook->tease and tease->intro
tease_s = o("tease", 37.10); intro_s = o("intro", 0.0)
flash = ['tl.set("#flash",{opacity:0},0);', f'tl.fromTo("#flash",{{opacity:0.85}},{{opacity:0,duration:0.22,ease:"power2.out"}},{tease_s:.3f});',
         f'tl.fromTo("#flash",{{opacity:0.85}},{{opacity:0,duration:0.22,ease:"power2.out"}},{intro_s:.3f});']
sfx_extra = []
bpush = []
for j, (s, e, clip) in enumerate(broll_spans):
    bpush.append(f'tl.fromTo("#bw{j}",{{scale:1.12}},{{scale:1.0,duration:{fr(e-s):.3f},ease:"power2.out"}},{s:.3f});')

index = f"""<!doctype html>
<html lang="ms">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="assets/gsap.min.js"></script>
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:1080px; height:1920px; overflow:hidden; background:#000; }}
#root {{ position:relative; width:1080px; height:1920px; overflow:hidden; }}
.layer {{ position:absolute; left:0; top:0; width:1080px; height:1920px; }}
#cam, #camfg {{ transform-origin:52% 46%; }}
#cam video, #camfg video, .bw video {{ position:absolute; left:0; top:0; width:1080px; height:1920px; object-fit:cover; }}
#cam {{ z-index:1; }}
#capb {{ z-index:2; }}
#camfg {{ z-index:3; }}
#brolls {{ z-index:4; }}
.bw {{ position:absolute; left:0; top:0; width:1080px; height:1920px; transform-origin:50% 50%; }}
#cards {{ z-index:5; }}
#capf {{ z-index:6; }}
#flash {{ z-index:7; background:#fff; opacity:0; pointer-events:none; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR:.3f}" data-width="1080" data-height="1920" data-fps="30">
  <div id="cam" class="layer">
{chr(10).join(talk)}
  </div>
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
  <div id="flash" class="layer"></div>
{chr(10).join(aud)}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(ztl)}
{chr(10).join(flash)}
{chr(10).join(bpush)}
tl.to("#flash",{{opacity:0,duration:0.01}},{DUR-0.05:.3f});
window.__timelines = window.__timelines || {{}};
window.__timelines["main"] = tl;
</script>
</body>
</html>
"""
open(f"{P}/index.html", "w").write(index)
json.dump({"clips": CLIPS, "talk_end": TALK_END, "dur": DUR, "broll": broll_spans, "cards": card_spans,
           "sfx": SFX}, open(f"{P}/edl.json", "w"), indent=1)
print(f"clips={len(CLIPS)} talk_end={TALK_END:.2f} dur={DUR:.2f} caps_b={len(groups_b)} caps_f={len(groups_f)} sfx={len(SFX)}")
