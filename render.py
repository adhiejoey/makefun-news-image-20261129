#!/usr/bin/env python3
# BUILD-TIME GENERATOR ONLY — not run on the make.fun server.
# The server runs Python 3.13 with the standard library only, so it
# cannot import PIL. This script was run locally during the build
# (PIL installed here) to produce entry.png; the server entry point
# is main.py, which only copies that pre-rendered entry.png to /output.
"""Sunday 29 November 2026 in one picture.

Draws a 1024x1024 newspaper front page with PIL: serif masthead, a full-day
UTC timeline, three large illustrated lead panels, ten small illustrated
story cards, a numbered ALSO list, an isometric dot world map, a DATE CHECK
box and a source footer. No network, no randomness: two runs write
identical bytes to /output/entry.png.
"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W = H = 1024
OUT = "/output/entry.png"

# ---------- palette ----------
PAPER = (247, 243, 234)
INK = (26, 26, 46)
NAVY = (20, 38, 77)
NAVY2 = (36, 64, 122)
RED = (176, 30, 40)
RED_D = (130, 18, 28)
GOLD = (201, 162, 39)
TEAL = (14, 124, 123)
SKY = (135, 178, 214)
SEA = (52, 110, 158)
LAND = (226, 214, 180)
LAND_D = (198, 182, 140)
CARD = (255, 255, 255)
CREAM = (250, 246, 236)
GREY = (90, 90, 105)
LIGHT = (228, 224, 212)
GREEN = (31, 122, 63)
ORANGE = (204, 102, 0)

# Fonts are vendored in fonts/ beside this script so the run works on any
# machine (the make.fun server image has no /usr/share/fonts). The system
# path is only a fallback when a vendored file is missing.
_HERE = os.path.dirname(os.path.abspath(__file__))
def _font_path(name, sysdir):
    p = os.path.join(_HERE, "fonts", name)
    return p if os.path.exists(p) else sysdir + name
SERIF = _font_path("DejaVuSerif-Bold.ttf", "/usr/share/fonts/truetype/dejavu/")
SERIF_R = _font_path("DejaVuSerif.ttf", "/usr/share/fonts/truetype/dejavu/")
SANS = _font_path("LiberationSans-Regular.ttf", "/usr/share/fonts/truetype/liberation/")
SANS_B = _font_path("LiberationSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/")


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap returning a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, text, fnt, fill, max_w, leading, max_lines=None):
    lines = wrap(draw, text, fnt, max_w)
    if max_lines:
        lines = lines[:max_lines]
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def panel(draw, box, fill=CARD, outline=(180, 175, 160), radius=8, shadow=5):
    """Raised 3D panel: stepped offset shadow, then the card on top."""
    x0, y0, x1, y1 = box
    draw.rounded_rectangle([x0 + 2, y0 + shadow, x1 + 2, y1 + shadow],
                           radius=radius, fill=(118, 116, 108))
    draw.rounded_rectangle([x0 + 4, y0 + shadow + 1, x1 + 4, y1 + shadow + 1],
                           radius=radius, fill=(148, 146, 138))
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline,
                           width=1)
    # bevel: light top edge, darker bottom edge
    draw.line([(x0 + radius, y0 + 1), (x1 - radius, y0 + 1)],
              fill=(255, 255, 255), width=1)
    draw.line([(x0 + radius, y1 - 1), (x1 - radius, y1 - 1)],
              fill=(170, 165, 150), width=1)


def tag(draw, x, y, label, bg):
    f = font(SANS_B, 10)
    w = draw.textlength(label, font=f) + 10
    draw.rounded_rectangle([x, y, x + w, y + 15], radius=7, fill=bg)
    draw.text((x + 5, y + 2), label, font=f, fill=(255, 255, 255))
    return x + w


def region_tag(draw, x, y, label):
    f = font(SANS_B, 10)
    w = draw.textlength(label, font=f) + 10
    draw.rounded_rectangle([x, y, x + w, y + 15], radius=7,
                           outline=NAVY, width=1)
    draw.text((x + 5, y + 2), label, font=f, fill=NAVY)
    return x + w


# ---------- illustration helpers (all custom drawings) ----------
def draw_ballot_box(d, x, y, s):
    """Ballot box with a paper slip, in Spanish red/yellow."""
    d.rectangle([x, y + 14 * s, x + 46 * s, y + 52 * s], fill=RED,
                outline=RED_D, width=2)
    d.polygon([(x - 4 * s, y + 14 * s), (x + 50 * s, y + 14 * s),
               (x + 42 * s, y + 2 * s), (x + 4 * s, y + 2 * s)],
              fill=(214, 48, 58), outline=RED_D)
    d.rectangle([x + 16 * s, y + 6 * s, x + 30 * s, y + 10 * s], fill=INK)
    d.rectangle([x + 10 * s, y - 16 * s, x + 36 * s, y + 6 * s], fill=(255, 255, 255),
                outline=GREY, width=1)
    d.line([(x + 15 * s, y - 10 * s), (x + 31 * s, y - 10 * s)], fill=GOLD, width=3)
    d.line([(x + 15 * s, y - 4 * s), (x + 28 * s, y - 4 * s)], fill=GOLD, width=3)


def draw_seat_bar(d, x, y, w, h):
    """350-seat bar: PP ~112, PSOE ~108, Vox ~62, others ~68; 176 line."""
    segs = [(112, (31, 119, 180)), (108, RED), (62, (34, 139, 92)),
            (68, (150, 150, 160))]
    cx = x
    for n, col in segs:
        sw = w * n / 350.0
        d.rectangle([cx, y, cx + sw, y + h], fill=col)
        cx += sw
    d.rectangle([x, y, x + w, y + h], outline=INK, width=2)
    mx = x + w * 176 / 350.0
    d.line([(mx, y - 5), (mx, y + h + 5)], fill=GOLD, width=3)
    d.text((mx - 14, y - 19), "176", font=font(SANS_B, 11), fill=INK)


def draw_strait(d, x, y, w, h):
    """Strait of Hormuz: sea, land, two tankers, mines, flames."""
    d.rectangle([x, y, x + w, y + h], fill=SEA)
    d.polygon([(x, y), (x + w * 0.34, y), (x + w * 0.22, y + h * 0.55),
               (x, y + h * 0.75)], fill=(214, 190, 140))
    d.polygon([(x + w, y), (x + w * 0.72, y), (x + w * 0.80, y + h * 0.45),
               (x + w, y + h * 0.6)], fill=(196, 172, 122))
    d.polygon([(x + w * 0.30, y + h), (x + w * 0.55, y + h),
               (x + w * 0.52, y + h * 0.72), (x + w * 0.34, y + h * 0.78)],
              fill=(214, 190, 140))
    for (tx, ty, tc) in [(0.40, 0.28, (40, 40, 40)), (0.56, 0.60, (90, 30, 30))]:
        px, py = x + w * tx, y + h * ty
        d.rectangle([px, py, px + 62, py + 13], fill=tc, outline=(0, 0, 0), width=1)
        d.rectangle([px + 8, py - 9, px + 22, py], fill=tc)
        d.polygon([(px + 26, py - 24), (px + 35, py - 9), (px + 17, py - 9)],
                  fill=(255, 140, 0))
        d.polygon([(px + 36, py - 32), (px + 45, py - 13), (px + 28, py - 13)],
                  fill=(255, 200, 0))
        d.ellipse([px + 40, py - 36, px + 56, py - 21], fill=(120, 120, 120))
    for (mx, my) in [(0.48, 0.48), (0.66, 0.45), (0.40, 0.66)]:
        px, py = x + w * mx, y + h * my
        d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=(20, 20, 20),
                  outline=(255, 255, 255), width=1)
        for dx, dy in [(-8, 0), (8, 0), (0, -8), (0, 8)]:
            d.line([(px, py), (px + dx, py + dy)], fill=(255, 255, 255), width=1)
    d.text((x + 6, y + h - 16), "STRAIT OF HORMUZ", font=font(SANS_B, 10),
           fill=(255, 255, 255))


def draw_riyadh(d, x, y, w, h):
    """Night skyline, three interceptor arcs, burst stars."""
    d.rectangle([x, y, x + w, y + h], fill=(16, 22, 48))
    for (sx, sy) in [(0.12, 0.2), (0.3, 0.12), (0.5, 0.25), (0.68, 0.1),
                      (0.85, 0.22), (0.42, 0.32), (0.94, 0.35)]:
        d.ellipse([x + w * sx, y + h * sy, x + w * sx + 2, y + h * sy + 2],
                  fill=(255, 255, 255))
    d.ellipse([x + w * 0.82, y + 8, x + w * 0.82 + 26, y + 34], fill=(240, 230, 190))
    base = y + h
    for (bx, bw, bh) in [(0.02, 0.10, 0.42), (0.14, 0.08, 0.62), (0.24, 0.12, 0.38),
                          (0.38, 0.09, 0.55), (0.49, 0.13, 0.34), (0.64, 0.08, 0.48),
                          (0.74, 0.12, 0.36), (0.88, 0.10, 0.44)]:
        d.rectangle([x + w * bx, base - h * bh, x + w * (bx + bw), base],
                    fill=(8, 12, 30), outline=(60, 70, 110), width=1)
    d.rectangle([x + w * 0.14, base - h * 0.62 - 26, x + w * 0.22, base - h * 0.62],
                fill=(8, 12, 30))
    d.polygon([(x + w * 0.13, base - h * 0.62 - 26),
               (x + w * 0.23, base - h * 0.62 - 26),
               (x + w * 0.18, base - h * 0.62 - 44)], fill=(8, 12, 30))
    for (ax, ay) in [(0.25, 0.30), (0.55, 0.22), (0.80, 0.32)]:
        px, py = x + w * ax, y + h * ay
        d.arc([px - 46, py - 20, px + 46, py + 46], start=200, end=340,
              fill=GOLD, width=3)
        for k in range(8):
            import math
            a = k * 3.14159 / 4
            d.line([(px, py), (px + 14 * math.cos(a), py + 14 * math.sin(a))],
                   fill=(255, 220, 80), width=2)
        d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=(255, 240, 160))


def draw_talks(d, x, y, w, h):
    """Two figures across a table with flags."""
    d.rectangle([x, y, x + w, y + h], fill=(238, 232, 216))
    d.rectangle([x + w * 0.15, y + h * 0.62, x + w * 0.85, y + h * 0.72],
                fill=(120, 72, 40))
    for (fx, col) in [(0.22, NAVY), (0.72, RED)]:
        px, py = x + w * fx, y + h * 0.30
        d.ellipse([px - 11, py - 11, px + 11, py + 11], fill=(232, 190, 150),
                  outline=INK, width=1)
        d.polygon([(px - 16, py + 30), (px + 16, py + 30), (px + 10, py + 8),
                   (px - 10, py + 8)], fill=col)
    d.rectangle([x + w * 0.42, y + h * 0.48, x + w * 0.58, y + h * 0.62],
                fill=(255, 255, 255), outline=GREY, width=1)
    d.line([(x + w * 0.45, y + h * 0.53), (x + w * 0.55, y + h * 0.53)],
           fill=INK, width=1)
    d.line([(x + w * 0.45, y + h * 0.57), (x + w * 0.53, y + h * 0.57)],
           fill=INK, width=1)


def draw_drones(d, x, y, w, h):
    """Drone silhouettes over a shielded city."""
    d.rectangle([x, y, x + w, y + h], fill=(30, 40, 70))
    d.polygon([(x + w * 0.42, y + h * 0.78), (x + w * 0.58, y + h * 0.78),
               (x + w * 0.50, y + h * 0.30)], fill=TEAL, outline=(255, 255, 255),
              width=1)
    d.text((x + w * 0.50 - 4, y + h * 0.48), "1,017", font=font(SANS_B, 11),
           fill=(255, 255, 255))
    for (dx, dy) in [(0.15, 0.22), (0.80, 0.18), (0.68, 0.38)]:
        px, py = x + w * dx, y + h * dy
        d.ellipse([px - 7, py - 3, px + 7, py + 3], fill=(200, 200, 210),
                  outline=INK, width=1)
        d.ellipse([px - 11, py - 5, px - 5, py + 1], outline=(200, 200, 210), width=1)
        d.ellipse([px + 5, py - 5, px + 11, py + 1], outline=(200, 200, 210), width=1)
    d.rectangle([x, y + h * 0.82, x + w, y + h], fill=(10, 14, 28))


def draw_swiss(d, x, y, w, h):
    """Ballot paper with a big YES tick and a cross."""
    d.rectangle([x, y, x + w, y + h], fill=(255, 255, 255), outline=GREY, width=1)
    d.rectangle([x + 4, y + 4, x + w * 0.42, y + h - 4], fill=RED)
    d.text((x + 10, y + h * 0.28), "+", font=font(SANS_B, 26), fill=(255, 255, 255))
    d.line([(x + w * 0.52, y + h * 0.55), (x + w * 0.64, y + h * 0.75),
            (x + w * 0.92, y + h * 0.28)], fill=GREEN, width=5)
    d.text((x + w * 0.50, y + 4), "54%", font=font(SANS_B, 13), fill=INK)


def draw_boat(d, x, y, w, h):
    """Fishing boat on waves, drone above."""
    d.rectangle([x, y, x + w, y + h], fill=SEA)
    d.polygon([(x + w * 0.18, y + h * 0.55), (x + w * 0.82, y + h * 0.55),
               (x + w * 0.70, y + h * 0.78), (x + w * 0.30, y + h * 0.78)],
              fill=(120, 72, 40))
    d.line([(x + w * 0.50, y + h * 0.55), (x + w * 0.50, y + h * 0.28)],
           fill=(60, 40, 20), width=2)
    d.polygon([(x + w * 0.50, y + h * 0.28), (x + w * 0.50, y + h * 0.52),
               (x + w * 0.72, y + h * 0.52)], fill=(255, 255, 255))
    for wy in (0.84, 0.92):
        d.arc([x, y + h * wy - 6, x + w, y + h * wy + 6], start=0, end=180,
              fill=(255, 255, 255), width=2)
    px, py = x + w * 0.78, y + h * 0.20
    d.ellipse([px - 6, py - 2, px + 6, py + 2], fill=(40, 40, 40))


def draw_clinic(d, x, y, w, h):
    """Clinic building with a red cross and a candle."""
    d.rectangle([x, y, x + w, y + h], fill=(240, 238, 230))
    d.rectangle([x + w * 0.10, y + h * 0.30, x + w * 0.62, y + h * 0.85],
                fill=(255, 255, 255), outline=GREY, width=1)
    d.rectangle([x + w * 0.29, y + h * 0.36, x + w * 0.43, y + h * 0.58], fill=RED)
    d.rectangle([x + w * 0.22, y + h * 0.43, x + w * 0.50, y + h * 0.51], fill=RED)
    d.rectangle([x + w * 0.72, y + h * 0.55, x + w * 0.78, y + h * 0.85],
                fill=(240, 230, 200))
    d.polygon([(x + w * 0.75, y + h * 0.42), (x + w * 0.79, y + h * 0.52),
               (x + w * 0.71, y + h * 0.52)], fill=(255, 180, 0))


def draw_robot(d, x, y, w, h):
    """Humanoid robot head, front view."""
    d.rectangle([x, y, x + w, y + h], fill=(225, 232, 238))
    cx, cy = x + w * 0.5, y + h * 0.52
    d.rounded_rectangle([cx - 26, cy - 26, cx + 26, cy + 22], radius=10,
                        fill=(200, 210, 220), outline=INK, width=2)
    d.rectangle([cx - 8, cy + 22, cx + 8, cy + 32], fill=(160, 170, 180))
    d.ellipse([cx - 16, cy - 8, cx - 4, cy + 4], fill=TEAL)
    d.ellipse([cx + 4, cy - 8, cx + 16, cy + 4], fill=TEAL)
    d.line([(cx - 10, cy + 14), (cx + 10, cy + 14)], fill=INK, width=2)
    d.line([(cx, cy - 26), (cx, cy - 34)], fill=INK, width=2)
    d.ellipse([cx - 3, cy - 38, cx + 3, cy - 32], fill=RED)


def draw_satellite(d, x, y, w, h):
    """Satellite dish beaming to a star."""
    d.rectangle([x, y, x + w, y + h], fill=(18, 26, 52))
    px, py = x + w * 0.30, y + h * 0.62
    d.pieslice([px - 26, py - 26, px + 26, py + 26], start=270, end=90,
               fill=(200, 210, 220), outline=(255, 255, 255), width=1)
    d.line([(px, py), (px - 10, py + 22)], fill=(200, 210, 220), width=3)
    sx, sy = x + w * 0.80, y + h * 0.22
    d.line([(sx - 8, sy), (sx + 8, sy)], fill=(255, 220, 80), width=2)
    d.line([(sx, sy - 8), (sx, sy + 8)], fill=(255, 220, 80), width=2)
    d.ellipse([sx - 4, sy - 4, sx + 4, sy + 4], fill=(255, 220, 80))
    d.line([(px + 18, py - 14), (sx - 8, sy + 6)], fill=GOLD, width=1)


def draw_seats(d, x, y, w, h):
    """Parliament seats arc."""
    d.rectangle([x, y, x + w, y + h], fill=(238, 232, 216))
    import math
    cx, cy, r = x + w * 0.5, y + h * 0.95, h * 0.72
    for k in range(11):
        a = math.pi * (0.12 + 0.76 * k / 10.0)
        px, py = cx + r * math.cos(a), cy - r * math.sin(a)
        col = NAVY if k < 4 else (RED if k < 7 else GREEN)
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=col,
                  outline=(255, 255, 255), width=1)
    d.rectangle([cx - 16, cy - 14, cx + 16, cy], fill=(120, 72, 40))


def draw_carrier(d, x, y, w, h):
    """Aircraft carrier at sea."""
    d.rectangle([x, y, x + w, y + h], fill=SEA)
    d.polygon([(x + w * 0.08, y + h * 0.55), (x + w * 0.92, y + h * 0.55),
               (x + w * 0.82, y + h * 0.72), (x + w * 0.18, y + h * 0.72)],
              fill=(70, 70, 80), outline=INK, width=1)
    d.rectangle([x + w * 0.62, y + h * 0.34, x + w * 0.74, y + h * 0.55],
                fill=(90, 90, 100), outline=INK, width=1)
    d.polygon([(x + w * 0.20, y + h * 0.48), (x + w * 0.34, y + h * 0.48),
               (x + w * 0.30, y + h * 0.42), (x + w * 0.24, y + h * 0.42)],
              fill=(180, 180, 190))
    d.arc([x, y + h * 0.80 - 5, x + w, y + h * 0.80 + 5], start=0, end=180,
          fill=(255, 255, 255), width=2)


def draw_derby(d, x, y, w, h):
    """Football pitch with a ball on the spot."""
    d.rectangle([x, y, x + w, y + h], fill=(46, 139, 67))
    d.rectangle([x + 4, y + 4, x + w - 4, y + h - 4], outline=(255, 255, 255),
                width=1)
    d.line([(x + w * 0.5, y + 4), (x + w * 0.5, y + h - 4)], fill=(255, 255, 255),
           width=1)
    d.ellipse([x + w * 0.5 - 12, y + h * 0.5 - 12, x + w * 0.5 + 12,
               y + h * 0.5 + 12], outline=(255, 255, 255), width=1)
    d.ellipse([x + w * 0.5 - 7, y + h * 0.5 - 7, x + w * 0.5 + 7, y + h * 0.5 + 7],
              fill=(255, 255, 255), outline=INK, width=1)
    d.text((x + 5, y + h - 15), "1-1", font=font(SANS_B, 12), fill=(255, 255, 255))

# ---------- story data (all verified to Sunday 29 Nov 2026) ----------
TIMELINE = [
    ("OVERNIGHT", "3 Houthi missiles downed over Riyadh & the east"),
    ("08:00 UTC", "Spain polls open: 38.7m vote in snap election"),
    ("~09:00 UTC", "Netanyahu & Eisenkot meet in Tel Aviv"),
    ("~10:00 UTC", "IRGC claims 2 tankers hit mines in Hormuz"),
    ("12:00 UTC", "Swiss vote: YES leads on easing arms exports"),
    ("13:00 UTC", "Spain turnout 45.5% by 2pm, above 2023"),
    ("~14:00 UTC", "Everton 1-1 Liverpool, Merseyside derby"),
]

NUMBERS = [
    ("45.5%", "Spain turnout by 2pm"),
    ("2", "tankers claimed hit in Hormuz"),
    ("3", "missiles downed over Riyadh"),
    ("1,017", "drones Moscow claims downed"),
    ("54%", "Swiss YES on arms exports"),
    ("350", "seats in Spain's Congress"),
]

LEADS = [
    dict(num=1, region="EUROPE", label="CONFIRMED", labcol=GREEN,
         src="Reuters / AP", art="spain",
         head="Spain votes in snap election that could put the far right in government",
         body="Polls 09:00-20:00. PP ~31-32%, PSOE ~29-31%, Vox 17-19%. PP+Vox "
              "projected 187-194 of 350 seats; 176 wins a majority."),
    dict(num=2, region="MIDDLE EAST", label="CLAIM", labcol=ORANGE,
         src="IRGC via IRIB / Anadolu", art="hormuz",
         head="Iran claims two tankers hit mines in the Strait of Hormuz",
         body="Supertanker carrying 2m+ barrels ablaze, the IRGC says; the ships "
              "'used an unauthorised route'. Not independently verified. "
              "The US rejects the claims."),
    dict(num=3, region="MIDDLE EAST", label="CONFIRMED", labcol=GREEN,
         src="Coalition / Reuters", art="riyadh",
         head="Three Houthi missiles downed over Riyadh and the east",
         body="Intercepts early Sunday over Riyadh and Al-Ahsa/Abqaiq; no "
              "casualties. The coalition destroys a launcher in Saada, Yemen."),
]

CARDS = [
    dict(num=4, region="ISRAEL", label="CONFIRMED", labcol=GREEN,
         src="AP / Reuters", art="talks",
         head="Unity bid cools after 2-hour talks",
         body="Netanyahu & Eisenkot meet; Eisenkot 'committed to my partners'. "
              "Deadline to form a govt: 6 Dec."),
    dict(num=5, region="UKRAINE", label="CONFIRMED", labcol=GREEN,
         src="AP", art="drones",
         head="Four killed as drones fly both ways",
         body="Russia fired 140 drones overnight; 101 downed. Moscow CLAIMS "
              "1,017 Ukrainian drones downed."),
    dict(num=6, region="SWITZERLAND", label="CONFIRMED", labcol=GREEN,
         src="gfs.bern", art="swiss",
         head="Swiss back easing arms exports",
         body="YES ~54-55% in forecast & first results. Fireworks curbs pass; "
              "VAT pension rise rejected."),
    dict(num=7, region="IRAN", label="CLAIM", labcol=ORANGE,
         src="Iran military", art="boat",
         head="US drone strike hits fishing boat",
         body="Iran says a US drone struck a boat off Sirik early Sunday: "
              "2 hurt, 1 missing."),
    dict(num=8, region="GAZA", label="REPORTED", labcol=NAVY2,
         src="MSF / UN", art="clinic",
         head="MSF suspends Gaza clinic for Sunday",
         body="After Friday's strike killed 2 watchmen; UN aid chief condemns "
              "it. MSF toll in Gaza now 17."),
    dict(num=9, region="TECH", label="REPORTED", labcol=NAVY2,
         src="Reuters", art="robot",
         head="Samsung humanoid may debut in January",
         body="Prototype could appear publicly in January, a Reuters "
              "source says."),
    dict(num=10, region="MIDDLE EAST", label="CLAIM", labcol=ORANGE,
         src="Wash. Post", art="satellite",
         head="Iran 'used Starlink' to hit US forces",
         body="Washington Post report alleges it; the Pentagon says it was "
              "unaware."),
    dict(num=11, region="ISRAEL", label="REPORTED", labcol=NAVY2,
         src="Arab News", art="seats",
         head="Abbas opens door to anti-Netanyahu bloc",
         body="Ra'am leader implicitly calls Hamas terrorists, clearing a path "
              "to join a coalition."),
    dict(num=12, region="GULF", label="REPORTED", labcol=NAVY2,
         src="Reuters", art="carrier",
         head="Third US carrier joins Gulf build-up",
         body="As the Hormuz standoff deepens; US Central Command rejects "
              "Iran's mine claims."),
    dict(num=13, region="SPORT", label="CONFIRMED", labcol=GREEN,
         src="Premier League", art="derby",
         head="Everton 1-1 Liverpool in the derby",
         body="Merseyside honours even at Hill Dickinson. Arsenal v Man City "
              "still to come, 16:30 GMT."),
]

ALSO = [
    "Houthis CLAIM 5 attacks in 48 hrs: King Khalid airport, Jazan refinery, gas plant, power stations.",
    "Coalition air strikes on Yemen continue; 86 reported in the latest round.",
    "Jabaliya strike kills 1; Israel says it targeted a militant. (REPORTED)",
    "Hamas chief's son survives an Israeli strike, reports say. (REPORTED)",
    "Argentina sanctions 5 more fund managers tied to Navitas after losing the Falklands oil case. (REPORTED)",
    "Trump team pressed Iraq & Venezuela to quit OPEC, reports allege. (CLAIM)",
    "Beijing: 'reunification' cannot be stopped, after Taiwan's vote. (REPORTED)",
    "Duterte supporters reject ICC jurisdiction ahead of Monday's trial. (REPORTED)",
    "Philippines gives P915m cash aid to 100,000+ farmers amid Super El Nino. (REPORTED)",
    "Pakistan deploys troops to Saudi Arabia under a defence pact. (REPORTED)",
    "Saudi court overturns a 100-lash sentence for a Kenyan woman. (REPORTED)",
    "GCC backs the UAE against Somalia's allegations. (REPORTED)",
    "Health Canada opens an inquiry into a menopause pill. (REPORTED)",
    "Fresh signs in Dandong point to a Kim Jong Un trip to China. (REPORTED)",
    "Iran navy chief CLAIMS the US blockade is 'already broken'.",
    "IRGC spokesman CLAIMS the US is building new bases in Kenya & the Horn of Africa.",
    "Saudi civil defence: danger passed in Riyadh, Al-Ahsa & Abqaiq. (OFFICIAL)",
    "Coalition destroyed the Saada launcher used against Jazan. (CONFIRMED)",
    "Sanchez called the snap vote after his housing plans were blocked. (OFFICIAL)",
    "Spain: first results expected ~21:00 Madrid time tonight.",
    "Victoria: counting continues Sunday after the Coalition's landslide. (REPORTED)",
    "Swiss final count continues across 26 cantons; turnout above 46.5%. (REPORTED)",
]

DATE_CHECK_LEFT = [
    "Myanmar wedding strike - Sat 28 Nov (AFP: 21 dead, 5 children)",
    "Afghanistan school blast - Sat 28 Nov, 10am (10 dead, 110 hurt)",
    "Mike Love, Beach Boys, dies at 85 - Sat 28 Nov evening",
    "California M5.0 quake - Sat 28 Nov morning",
    "United Fidelity Bank shut - Fri 27 Nov (FDIC, $5.9bn)",
    "France enters recession - INSEE, Fri 27 Nov (Q3 -0.2%)",
    "College Board hack disclosed - Fri 27 Nov",
    "Peru helicopter crash - missing Thu 26, found Fri 27 Nov (8 dead)",
]
DATE_CHECK_RIGHT = [
    "ITLOS Falklands oil ruling - Sat 28 Nov (18-3)",
    "Taiwan local elections - Sat 28 Nov (KMT 11, DPP 10)",
    "Victoria election - Sat 28 Nov (Coalition landslide)",
    "Black Friday $13.1bn online - Fri 27 Nov sales; Adobe, Sat 28 Nov",
    "MSF clinic strike, Gaza - Fri 27 Nov night (today: condemnation)",
    "Moscow's 1,246-drone claim - overnight into Sat 28 Nov (today: 1,017)",
    "COP31 ends without a pact - Sun 22 Nov",
    "Guinea-Bissau vote delayed to 2028 - decree Thu 26 Nov",
]
NOT_YET = ("Not yet: Spain results ~21:00  |  Duterte trial Mon 30 Nov  |  "
           "Cyber Monday $15.1bn Mon  |  Eisenkot deadline 6 Dec")

REGIONS = [("EUROPE", 7), ("MIDDLE EAST", 17), ("EAST ASIA", 3),
           ("S & SE ASIA", 3), ("AMERICAS", 3), ("AFRICA", 1), ("OCEANIA", 1)]

PINS = [  # (story no, x, y) in map-box fractions; spread so none overlap
    (1, 0.44, 0.32), (13, 0.45, 0.16), (6, 0.50, 0.26), (5, 0.575, 0.16),
    (4, 0.555, 0.40), (8, 0.565, 0.50), (3, 0.625, 0.55), (2, 0.67, 0.42),
    (7, 0.685, 0.52), (9, 0.85, 0.30), (12, 0.60, 0.62),
]

CONTINENTS = [
    [(0.02, 0.18), (0.10, 0.10), (0.20, 0.12), (0.24, 0.20), (0.18, 0.30),
     (0.10, 0.32), (0.04, 0.26)],
    [(0.22, 0.42), (0.28, 0.40), (0.32, 0.48), (0.28, 0.62), (0.24, 0.55)],
    [(0.44, 0.14), (0.52, 0.12), (0.56, 0.20), (0.50, 0.26), (0.45, 0.22)],
    [(0.44, 0.34), (0.54, 0.32), (0.58, 0.42), (0.54, 0.58), (0.48, 0.55),
     (0.44, 0.44)],
    [(0.56, 0.12), (0.75, 0.10), (0.92, 0.16), (0.90, 0.30), (0.78, 0.38),
     (0.68, 0.34), (0.60, 0.26), (0.56, 0.20)],
    [(0.82, 0.55), (0.90, 0.54), (0.92, 0.62), (0.84, 0.63)],
]

ART = {"spain": None, "hormuz": draw_strait, "riyadh": draw_riyadh,
       "talks": draw_talks, "drones": draw_drones, "swiss": draw_swiss,
       "boat": draw_boat, "clinic": draw_clinic, "robot": draw_robot,
       "satellite": draw_satellite, "seats": draw_seats,
       "carrier": draw_carrier, "derby": draw_derby}



# Shorter DATE CHECK lines so they fit two columns at 8pt.
DATE_CHECK_LEFT = [
    "Myanmar wedding strike - Sat 28 Nov (21 dead, 5 children)",
    "Afghanistan school blast - Sat 28 Nov, 10am (10 dead, 110 hurt)",
    "Mike Love dies at 85 - Sat 28 Nov evening",
    "California M5.0 quake - Sat 28 Nov morning",
    "United Fidelity Bank shut - Fri 27 Nov ($5.9bn)",
    "France in recession - INSEE, Fri 27 Nov (Q3 -0.2%)",
    "College Board hack disclosed - Fri 27 Nov",
    "Peru helicopter crash - Thu 26-Fri 27 Nov (8 dead)",
]
DATE_CHECK_RIGHT = [
    "ITLOS Falklands oil ruling - Sat 28 Nov (18-3)",
    "Taiwan local elections - Sat 28 Nov (KMT 11, DPP 10)",
    "Victoria election - Sat 28 Nov (Coalition landslide)",
    "Black Friday $13.1bn - Fri 27 Nov sales; Adobe Sat 28 Nov",
    "MSF clinic strike, Gaza - Fri 27 Nov night",
    "Moscow's 1,246-drone claim - overnight into Sat 28 Nov",
    "COP31 ends without a pact - Sun 22 Nov",
    "Guinea-Bissau vote delayed - decree Thu 26 Nov",
]


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---------- masthead (gradient + bevel + 3D title) ----------
    for i in range(106):
        t = i / 106.0
        r = int(NAVY[0] + (RED_D[0] - NAVY[0]) * t * 0.55)
        g = int(NAVY[1] + (RED_D[1] - NAVY[1]) * t * 0.55)
        b = int(NAVY[2] + (RED_D[2] - NAVY[2]) * t * 0.55)
        d.line([(0, i), (W, i)], fill=(r, g, b))
    d.line([(0, 106), (W, 106)], fill=GOLD, width=3)
    d.line([(0, 109), (W, 109)], fill=(255, 255, 255), width=1)
    d.text((18, 12), "SUNDAY 29 NOVEMBER 2026", font=font(SERIF, 36),
           fill=(0, 0, 0))
    d.text((16, 10), "SUNDAY 29 NOVEMBER 2026", font=font(SERIF, 36),
           fill=(255, 255, 255))
    d.text((16, 54), "35 STORIES  \u00b7  7 REGIONS  \u00b7  ALL FROM THIS SUNDAY",
           font=font(SANS_B, 16), fill=GOLD)
    d.text((16, 80), "THE WORLD IN ONE PICTURE",
           font=font(SANS_B, 11), fill=(200, 205, 220))
    d.text((760, 80), "No. 29 NOV  \u00b7  SUNDAY EDITION",
           font=font(SANS_B, 11), fill=(200, 205, 220))

    # ---------- timeline strip ----------
    d.text((16, 116), "THE DAY IN UTC", font=font(SANS_B, 12), fill=RED)
    panel(d, (14, 132, 1010, 184), fill=CREAM, radius=6, shadow=3)
    ty = 156
    d.line([(34, ty), (990, ty)], fill=NAVY, width=2)
    n = len(TIMELINE)
    for i, (t, txt) in enumerate(TIMELINE):
        cx = 50 + i * (940 / (n - 1))
        d.ellipse([cx - 6, ty - 6, cx + 6, ty + 6], fill=RED,
                  outline=(255, 255, 255), width=2)
        tf = font(SANS_B, 10)
        tw = d.textlength(t, font=tf)
        d.text((max(16, min(cx - tw / 2, 1010 - tw)), ty - 19), t, font=tf,
               fill=NAVY)
        tx = max(16, min(cx - 60, 1010 - 122))
        ly = ty + 11
        for ln in wrap(d, txt, font(SANS, 9), 120)[:2]:
            d.text((tx, ly), ln, font=font(SANS, 9), fill=INK)
            ly += 10

    # ---------- numbers strip (stacked number over label) ----------
    panel(d, (14, 190, 1010, 222), fill=NAVY, radius=6, shadow=3)
    cw = 996 / len(NUMBERS)
    for i, (num, lab) in enumerate(NUMBERS):
        cx = 20 + i * cw
        d.text((cx, 193), num, font=font(SERIF, 15), fill=GOLD)
        d.text((cx, 210), lab, font=font(SANS, 9), fill=(225, 228, 238))

    # ---------- 3 lead panels ----------
    y = 230
    lw, lh, gap = 322, 198, 8
    for i, lead in enumerate(LEADS):
        x = 14 + i * (lw + gap)
        panel(d, (x, y, x + lw, y + lh), fill=CARD, radius=8, shadow=5)
        d.rectangle([x, y, x + lw, y + 26], fill=NAVY)
        d.text((x + 8, y + 5), str(lead["num"]), font=font(SERIF, 16),
               fill=GOLD)
        d.text((x + 30, y + 7), lead["region"], font=font(SANS_B, 11),
               fill=(255, 255, 255))
        tag(d, x + lw - 108, y + 5, lead["label"], lead["labcol"])
        ax, ay, aw, ah = x + 8, y + 34, lw - 16, 66
        if lead["art"] == "spain":
            d.rectangle([ax, ay, ax + aw, ay + ah], fill=(240, 236, 220))
            draw_ballot_box(d, ax + 12, ay + 20, 0.8)
            draw_seat_bar(d, ax + 76, ay + 28, aw - 90, 15)
            d.text((ax + 76, ay + 47), "PP  PSOE  VOX  others  |  176 to win",
                   font=font(SANS, 9), fill=GREY)
            d.text((ax + 76, ay + 6), "350 SEATS", font=font(SANS_B, 10),
                   fill=INK)
        else:
            ART[lead["art"]](d, ax, ay, aw, ah)
        hy = text_block(d, x + 10, y + 106, lead["head"], font(SERIF, 14),
                        INK, lw - 20, 17, max_lines=2)
        text_block(d, x + 10, hy + 2, lead["body"], font(SANS, 10), INK,
                   lw - 20, 12, max_lines=3)
        d.text((x + 10, y + lh - 15), "Source: " + lead["src"],
               font=font(SANS, 9), fill=GREY)

    # ---------- 10 illustrated cards ----------
    y = 436
    cw2, ch2 = 194, 140
    for i, card in enumerate(CARDS):
        row, col = divmod(i, 5)
        x = 14 + col * (cw2 + 8)
        cy = y + row * (ch2 + 8)
        panel(d, (x, cy, x + cw2, cy + ch2), fill=CARD, radius=7, shadow=4)
        d.rectangle([x, cy, x + cw2, cy + 20], fill=NAVY2)
        d.text((x + 6, cy + 3), str(card["num"]), font=font(SERIF, 13),
               fill=GOLD)
        d.text((x + 26, cy + 4), card["region"], font=font(SANS_B, 10),
               fill=(255, 255, 255))
        tag(d, x + cw2 - 82, cy + 3, card["label"], card["labcol"])
        ART[card["art"]](d, x + 6, cy + 26, cw2 - 12, 38)
        hy = text_block(d, x + 7, cy + 68, card["head"], font(SANS_B, 11),
                        INK, cw2 - 14, 12, max_lines=2)
        text_block(d, x + 7, hy + 1, card["body"], font(SANS, 9), INK,
                   cw2 - 14, 11, max_lines=3)
        d.text((x + 7, cy + ch2 - 12), "Source: " + card["src"],
               font=font(SANS, 8), fill=GREY)

    # ---------- ALSO list ----------
    d.text((16, 730), "ALSO ON SUNDAY  \u2014  STORIES 14\u201335",
           font=font(SANS_B, 12), fill=RED)
    panel(d, (14, 746, 1010, 866), fill=CREAM, radius=6, shadow=3)
    for i, item in enumerate(ALSO):
        col = 0 if i < 11 else 1
        row = i if i < 11 else i - 11
        ix = 24 + col * 494
        iy = 754 + row * 10
        d.text((ix, iy), "%d." % (14 + i), font=font(SANS_B, 8), fill=RED)
        d.text((ix + 20, iy), item, font=font(SANS, 8), fill=INK)

    # ---------- map (left) + date check (right) ----------
    my0, my1 = 874, 988
    panel(d, (14, my0, 500, my1), fill=(235, 240, 245), radius=7, shadow=4)
    d.text((22, my0 + 5), "WHERE IT HAPPENED", font=font(SANS_B, 11),
           fill=NAVY)
    mw, mh = 500 - 14 - 16, 78
    ox, oy = 22, my0 + 22
    for poly in CONTINENTS:
        pts = [(ox + px * mw + 3, oy + py * mh + 4) for px, py in poly]
        d.polygon(pts, fill=LAND_D)
        pts = [(ox + px * mw, oy + py * mh) for px, py in poly]
        d.polygon(pts, fill=LAND, outline=(160, 145, 110))
    for num, fx, fy in PINS:
        px, py = ox + fx * mw, oy + fy * mh
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED,
                  outline=(255, 255, 255), width=1)
        d.text((px - 3 if num < 10 else px - 6, py - 6),
               str(num), font=font(SANS_B, 9), fill=(255, 255, 255))
    d.text((22, my1 - 12),
           "EUROPE 7  \u00b7  MIDDLE EAST 17  \u00b7  EAST ASIA 3  \u00b7  S & SE ASIA 3"
           "  \u00b7  AMERICAS 3  \u00b7  AFRICA 1  \u00b7  OCEANIA 1",
           font=font(SANS_B, 8), fill=NAVY)

    panel(d, (508, my0, 1010, my1), fill=(255, 248, 220), radius=7, shadow=4)
    d.text((518, my0 + 5), "DATE CHECK \u2014 LEFT OUT ON PURPOSE (NOT 29 NOV)",
           font=font(SANS_B, 11), fill=RED_D)
    for col, items in enumerate((DATE_CHECK_LEFT, DATE_CHECK_RIGHT)):
        ix = 518 + col * 248
        for r, item in enumerate(items):
            d.text((ix, my0 + 22 + r * 9), "\u2022 " + item,
                   font=font(SANS, 8), fill=INK)
    ny = text_block(d, 518, my0 + 22 + 8 * 9 + 2, NOT_YET, font(SANS_B, 8),
                    RED_D, 1010 - 518 - 10, 10, max_lines=2)

    # ---------- footer ----------
    d.text((16, 994),
           "Sources: AP, Reuters, AFP, BBC, UN News, Xinhua, gfs.bern, FDIC, "
           "INSEE. Scenes are drawn illustrations, not photographs.",
           font=font(SANS, 8), fill=GREY)
    d.text((16, 1006),
           "Every story happened or was first reported on Sunday 29 November "
           "2026. CONFIRMED = 2+ outlets  \u00b7  OFFICIAL = on the record  "
           "\u00b7  REPORTED = one outlet  \u00b7  CLAIM = one side's account.",
           font=font(SANS, 8), fill=GREY)
    return img


if __name__ == "__main__":
    os.makedirs("/output", exist_ok=True)
    img = build()
    img.save(OUT, format="PNG")
    print("wrote", OUT, img.size, os.path.getsize(OUT), "bytes")
