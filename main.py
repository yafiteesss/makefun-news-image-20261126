#!/usr/bin/env python3
"""The World in One Image — Thursday 26 November 2026.

Draws a one-page newspaper front page summing up the world's news of
26 November 2026 in a single 1024x1024 PNG. No network, no clock, no
randomness: two runs write byte-identical output.

Six stories, verified against wire reports of 26 November 2026:
  1. U.S. proposes tariffs of up to 25% on India (17% if a trade deal
     is signed) — 14 economies targeted over "excess capacity".
  2. Israeli judges urge prosecutors to drop the bribery case against
     Prime Minister Benjamin Netanyahu (Case 4000).
  3. Ukraine says it struck the Savasleyka airbase in Russia, damaging
     five warplanes (three MiG-31s, two Su-34s).
  4. A fuel tanker overturns and catches fire on Cairo's Ring Road;
     at least 30 people killed.
  5. North Korea's Kim Jong Un calls for wider deployment of tactical
     nuclear weapons, KCNA reports.
  6. Houthis claim a strike on Saudi Arabia's largest refinery as
     tankers are reported hit by mines near Hormuz.

Layout: masthead, one wide lead panel, a row of two panels, a row of
three panels, and an "also today" footer strip. Every picture is drawn
here with Pillow primitives — no external images, no fonts shipped in.
"""

import math
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

PAGE = 1024
MARGIN = 28
PAPER = (248, 244, 233)      # warm newsprint
PAPER_DARK = (238, 231, 210)
INK = (24, 22, 18)           # near-black
NAVY = (22, 48, 74)          # deep navy, masthead rule + panels
NAVY_DARK = (14, 32, 52)
RED = (176, 44, 32)          # headline red, kickers
RUST = (196, 84, 32)         # flame orange
GOLD = (198, 148, 44)        # ochre gold
CREAM = (253, 251, 244)
SAND = (233, 224, 198)
SKY = (206, 224, 232)
SEA = (28, 96, 110)
GREY = (112, 108, 96)
STEEL = (88, 102, 116)

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")


def serif_bold(size):
    return ImageFont.truetype(str(FONT_DIR / "DejaVuSerif-Bold.ttf"), size)


def serif(size):
    return ImageFont.truetype(str(FONT_DIR / "DejaVuSerif.ttf"), size)


def sans(size):
    return ImageFont.truetype(str(FONT_DIR / "DejaVuSans.ttf"), size)


def sans_bold(size):
    return ImageFont.truetype(str(FONT_DIR / "DejaVuSans-Bold.ttf"), size)


def wrap_text(draw, text, font, max_width):
    """Greedy word wrap returning a list of lines that fit max_width."""
    words = text.split()
    lines, current = [], ""
    for word in words:
        trial = word if not current else current + " " + word
        if draw.textlength(trial, font=font) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_para(draw, x, y, text, font, max_width, fill, leading=None):
    """Draw wrapped paragraph; return y just below the last line."""
    if leading is None:
        leading = int(font.size * 1.30)
    for line in wrap_text(draw, text, font, max_width):
        draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def panel_frame(draw, x, y, w, h, fill=CREAM):
    draw.rectangle([x, y, x + w, y + h], fill=fill, outline=INK, width=2)
    draw.rectangle([x + 3, y + 3, x + w - 3, y + h - 3], outline=GREY, width=1)


def kicker_headline(draw, x, y, w, kick, headline, deck,
                    head_size=27, deck_size=17, head_font=None):
    """Kicker + headline + deck inside a text column of width w."""
    kf = sans_bold(16)
    draw.text((x, y), kick, font=kf, fill=RED)
    y += 24
    hf = head_font or serif_bold(head_size)
    y = draw_para(draw, x, y, headline, hf, w, INK, leading=head_size + 6)
    y += 4
    df = sans(deck_size)
    y = draw_para(draw, x, y, deck, df, w, (52, 48, 40))
    return y


# ---------------------------------------------------------------- scenes

def paint_tariff_scene(draw, x, y, w, h):
    """Shipping containers under a bar chart of proposed tariff rates."""
    draw.rectangle([x, y, x + w, y + h], fill=SKY)
    # sun
    draw.ellipse([x + w - 62, y + 14, x + w - 18, y + 58], fill=GOLD)
    # harbour water
    draw.rectangle([x, y + h - 46, x + w, y + h], fill=SEA)
    for i in range(5):
        wx = x + 14 + i * 84
        draw.line([wx, y + h - 30, wx + 44, y + h - 30], fill=CREAM, width=2)
    # container stacks
    stacks = [
        (x + 18, y + h - 118, RED, NAVY),
        (x + 128, y + h - 96, NAVY, GOLD),
        (x + 238, y + h - 118, GOLD, RED),
    ]
    for cx, cy, c1, c2 in stacks:
        draw.rectangle([cx, cy, cx + 96, cy + 36], fill=c1, outline=INK, width=2)
        draw.rectangle([cx, cy + 38, cx + 96, cy + 72], fill=c2, outline=INK, width=2)
        for k in range(1, 6):
            draw.line([cx + k * 16, cy, cx + k * 16, cy + 72], fill=INK, width=1)
    # bar chart: Vietnam 35%, India 25%, China 20%
    bx, by = x + 20, y + 16
    bars = [("VIETNAM 35%", 35, RED), ("INDIA 25%", 25, NAVY),
            ("CHINA 20%", 20, STEEL)]
    bf = sans_bold(13)
    for i, (label, pct, colour) in enumerate(bars):
        row = by + i * 26
        draw.text((bx, row), label, font=bf, fill=INK)
        bar_x = bx + 128
        bar_w = int(pct * 3.4)
        draw.rectangle([bar_x, row + 2, bar_x + bar_w, row + 15],
                       fill=colour)
        draw.text((bar_x + bar_w + 6, row), str(pct) + "%",
                  font=bf, fill=INK)


def paint_court_scene(draw, x, y, w, h):
    """A judge's gavel over scales of justice on a courtroom wall."""
    draw.rectangle([x, y, x + w, y + h], fill=SAND)
    draw.rectangle([x, y, x + w, y + 32], fill=NAVY)
    draw.text((x + 14, y + 8), "JERUSALEM DISTRICT COURT",
              font=sans_bold(13), fill=CREAM)
    # scales: pillar + beam + two pans, all inside the box
    cx = x + w // 2 - 40
    top = y + 40
    draw.rectangle([cx - 4, top, cx + 4, top + 34], fill=INK)
    draw.polygon([(cx - 62, top + 4), (cx + 62, top + 4),
                  (cx, top + 14)], fill=GOLD)
    draw.line([cx - 62, top + 4, cx - 62, top + 26], fill=INK, width=2)
    draw.line([cx + 62, top + 4, cx + 62, top + 26], fill=INK, width=2)
    draw.pieslice([cx - 82, top + 24, cx - 42, top + 40], 0, 180, fill=GOLD)
    draw.pieslice([cx + 42, top + 24, cx + 82, top + 40], 0, 180, fill=GOLD)
    draw.rectangle([cx - 40, top + 34, cx + 40, top + 38], fill=INK)
    # gavel, resting lower right
    gx, gy = x + w - 92, y + h - 34
    draw.rectangle([gx, gy, gx + 56, gy + 11], fill=RED, outline=INK, width=2)
    draw.line([gx + 28, gy + 11, gx + 28, gy + 28], fill=INK, width=4)
    draw.rectangle([gx - 8, gy + 26, gx + 64, gy + 31], fill=INK)


def paint_airbase_scene(draw, x, y, w, h):
    """A runway at dawn with two jets and a column of smoke."""
    draw.rectangle([x, y, x + w, y + h], fill=(226, 214, 190))
    # dawn sky band
    draw.rectangle([x, y, x + w, y + 40], fill=(232, 178, 120))
    draw.ellipse([x + w - 52, y + 8, x + w - 20, y + 40], fill=(250, 226, 160))
    draw.text((x + 12, y + 10), "5 JETS DAMAGED", font=sans_bold(14),
              fill=RED)
    # runway
    draw.polygon([(x, y + h), (x + w, y + h), (x + w - 30, y + 48),
                  (x + 30, y + 48)], fill=(64, 64, 66))
    for i in range(3):
        ry = y + 56 + i * 12
        rw = 6 + i * 4
        draw.rectangle([x + w // 2 - rw // 2, ry, x + w // 2 + rw // 2, ry + 5],
                       fill=CREAM)
    # two jets on the runway, large enough to read at a glance
    for jx, jy, s in [(x + 46, y + h - 40, 0.85), (x + w - 168, y + h - 46, 0.68)]:
        draw.polygon([(jx, jy), (jx + int(86 * s), jy + int(6 * s)),
                      (jx + int(86 * s), jy + int(11 * s)), (jx, jy + int(16 * s))],
                     fill=NAVY, outline=INK)
        draw.polygon([(jx + int(30 * s), jy - int(10 * s)),
                      (jx + int(50 * s), jy), (jx + int(30 * s), jy)],
                     fill=NAVY, outline=INK)
        draw.polygon([(jx + int(20 * s), jy + int(16 * s)),
                      (jx + int(42 * s), jy + int(16 * s)),
                      (jx + int(30 * s), jy + int(25 * s))],
                     fill=NAVY, outline=INK)


def paint_fire_scene(draw, x, y, w, h):
    """An overturned fuel tanker with flames on a highway at night."""
    draw.rectangle([x, y, x + w, y + h], fill=(38, 36, 44))
    draw.rectangle([x, y, x + w, y + h - 20], fill=(58, 54, 66))
    # stars
    for sx, sy in [(20, 10), (64, 20), (140, 8), (200, 18), (240, 10)]:
        draw.ellipse([x + sx, y + sy, x + sx + 4, y + sy + 4], fill=CREAM)
    # road
    draw.rectangle([x, y + h - 20, x + w, y + h], fill=(30, 30, 32))
    draw.line([x, y + h - 10, x + w, y + h - 10], fill=GOLD, width=2)
    # tanker on its side; everything measured from the box bottom
    tx, ty = x + 24, y + h - 46
    draw.rounded_rectangle([tx, ty, tx + 132, ty + 28], radius=13,
                           fill=(200, 200, 198), outline=INK, width=2)
    draw.ellipse([tx + 132, ty + 4, tx + 160, ty + 24], fill=RUST,
                 outline=INK, width=2)
    draw.ellipse([tx + 10, ty + 28, tx + 30, ty + 44], fill=INK)
    draw.ellipse([tx + 104, ty + 28, tx + 124, ty + 44], fill=INK)
    # flames rising from the tanker, tips stay inside the box
    for fx, fy, fs in [(tx + 22, ty - 26, 26), (tx + 54, ty - 34, 32),
                       (tx + 92, ty - 24, 24), (tx + 122, ty - 16, 18)]:
        draw.polygon([(fx, fy + fs), (fx + fs // 2, fy),
                      (fx + fs, fy + fs)], fill=RUST)
        draw.polygon([(fx + 6, fy + fs), (fx + fs // 2, fy + 9),
                      (fx + fs - 6, fy + fs)], fill=GOLD)
    draw.text((x + w - 148, y + 8), "CAIRO RING ROAD", font=sans_bold(12),
              fill=CREAM)


def paint_missile_scene(draw, x, y, w, h):
    """A missile on its launcher against a dark sky with a red star."""
    draw.rectangle([x, y, x + w, y + h], fill=(20, 26, 44))
    draw.ellipse([x + w - 58, y + 14, x + w - 18, y + 54], fill=(240, 236, 210))
    # red star
    sx, sy, r = x + 40, y + 34, 16
    pts = []
    for i in range(10):
        ang = math.radians(-90 + i * 36)
        rad = r if i % 2 == 0 else r * 0.45
        pts.append((sx + rad * math.cos(ang), sy + rad * math.sin(ang)))
    draw.polygon(pts, fill=RED)
    # ground and launcher, measured from the box bottom
    draw.rectangle([x, y + h - 18, x + w, y + h], fill=(44, 40, 34))
    draw.rectangle([x + 26, y + h - 34, x + w - 26, y + h - 18],
                   fill=(70, 78, 70), outline=INK, width=2)
    for wx in range(4):
        draw.ellipse([x + 40 + wx * 52, y + h - 18, x + 58 + wx * 52, y + h - 4],
                     fill=INK)
    # missile, nose to flame all inside the box
    mx, my = x + w // 2 - 11, y + 22
    draw.polygon([(mx, my), (mx + 22, my), (mx + 22, my + 30),
                  (mx, my + 30)], fill=(210, 210, 205), outline=INK)
    draw.polygon([(mx, my), (mx + 11, my - 12), (mx + 22, my)], fill=RED)
    draw.polygon([(mx, my + 30), (mx - 10, my + 40), (mx, my + 30)],
                 fill=RED)
    draw.polygon([(mx + 22, my + 30), (mx + 32, my + 40), (mx + 22, my + 30)],
                 fill=RED)
    # exhaust flame, ending just above the launcher
    draw.polygon([(mx + 2, my + 40), (mx + 11, my + 56), (mx + 20, my + 40)],
                 fill=GOLD)


def paint_refinery_scene(draw, x, y, w, h):
    """Oil refinery towers and a tanker at sea under a hazy sky."""
    draw.rectangle([x, y, x + w, y + h], fill=(228, 206, 164))
    draw.ellipse([x + w - 52, y + 8, x + w - 20, y + 40], fill=(250, 232, 180))
    # sea
    draw.rectangle([x, y + h - 22, x + w, y + h], fill=SEA)
    for i in range(4):
        wx = x + 10 + i * 66
        draw.line([wx, y + h - 12, wx + 34, y + h - 12], fill=CREAM, width=2)
    # refinery towers, measured from the sea line
    for tx in [x + 18, x + 66, x + 114]:
        draw.rectangle([tx, y + h - 56, tx + 28, y + h - 22],
                       fill=(120, 116, 104), outline=INK, width=2)
        draw.rectangle([tx - 5, y + h - 64, tx + 33, y + h - 56],
                       fill=(96, 92, 84), outline=INK, width=2)
    # flare stack with flame, tip stays inside the box
    draw.rectangle([x + w - 46, y + h - 66, x + w - 36, y + h - 22],
                   fill=(96, 92, 84), outline=INK, width=2)
    draw.polygon([(x + w - 50, y + h - 66), (x + w - 32, y + h - 66),
                  (x + w - 41, y + h - 78)], fill=GOLD)
    # tanker hull
    draw.polygon([(x + 24, y + h - 22), (x + w - 52, y + h - 22),
                  (x + w - 66, y + h - 8), (x + 38, y + h - 8)],
                 fill=RED, outline=INK)
    draw.rectangle([x + 52, y + h - 36, x + 96, y + h - 22],
                   fill=CREAM, outline=INK, width=2)
    # sea mine
    draw.ellipse([x + w - 88, y + h - 20, x + w - 68, y + h - 4],
                 fill=INK)
    for dx, dy in [(-7, 0), (7, 0), (0, -7), (0, 7)]:
        draw.line([x + w - 78 + dx, y + h - 12 + dy,
                   x + w - 78 + dx * 2, y + h - 12 + dy * 2],
                  fill=INK, width=3)


# ---------------------------------------------------------------- layout

def draw_masthead(draw):
    y = 20
    draw.line([MARGIN, y, PAGE - MARGIN, y], fill=INK, width=3)
    y += 8
    tag = "ONE DAY  ·  SIX STORIES  ·  FROM THE WORLD'S WIRES"
    tf = sans_bold(15)
    tw = draw.textlength(tag, font=tf)
    draw.text(((PAGE - tw) / 2, y), tag, font=tf, fill=GREY)
    y += 26
    title = "THE WORLD TODAY"
    mf = serif_bold(60)
    mw = draw.textlength(title, font=mf)
    draw.text(((PAGE - mw) / 2, y), title, font=mf, fill=NAVY_DARK)
    y += 76
    date = "THURSDAY  26  NOVEMBER  2026"
    df = serif_bold(30)
    dw = draw.textlength(date, font=df)
    draw.text(((PAGE - dw) / 2, y), date, font=df, fill=RED)
    y += 42
    draw.line([MARGIN, y, PAGE - MARGIN, y], fill=INK, width=4)
    draw.line([MARGIN, y + 6, PAGE - MARGIN, y + 6], fill=INK, width=1)
    return y + 12


def draw_lead(draw, y):
    h = 240
    x, w = MARGIN, PAGE - 2 * MARGIN
    panel_frame(draw, x, y, w, h)
    art_w = 430
    paint_tariff_scene(draw, x + 8, y + 8, art_w, h - 16)
    tx = x + 8 + art_w + 22
    tw = w - art_w - 22 - 16
    kicker_headline(
        draw, tx, y + 16, tw,
        "TRADE  ·  LEAD STORY",
        "U.S. PROPOSES 25% TARIFFS ON INDIA",
        "Washington targets 14 economies over "
        "\u201cexcess capacity\u201d. Delhi rejects the finding; "
        "the rate falls to 17% if a trade deal is signed.",
        head_size=37, deck_size=19)
    return y + h


def draw_pair_row(draw, y, stories):
    h = 230
    gap = 16
    w = (PAGE - 2 * MARGIN - gap) // 2
    for i, (paint, kick, head, deck) in enumerate(stories):
        x = MARGIN + i * (w + gap)
        panel_frame(draw, x, y, w, h)
        paint(draw, x + 8, y + 8, w - 16, 88)
        kicker_headline(draw, x + 14, y + 102, w - 28,
                        kick, head, deck, head_size=24, deck_size=16)
    return y + h


def draw_trio_row(draw, y, stories):
    h = 220
    gap = 14
    w = (PAGE - 2 * MARGIN - 2 * gap) // 3
    for i, (paint, kick, head, deck) in enumerate(stories):
        x = MARGIN + i * (w + gap)
        panel_frame(draw, x, y, w, h)
        paint(draw, x + 8, y + 8, w - 16, 80)
        kicker_headline(draw, x + 12, y + 96, w - 24,
                        kick, head, deck, head_size=20, deck_size=14)
    return y + h


def draw_footer(draw, y):
    h = 60
    x, w = MARGIN, PAGE - 2 * MARGIN
    draw.rectangle([x, y, x + w, y + h], fill=NAVY_DARK)
    label = "ALSO TODAY  —  "
    lf = sans_bold(15)
    draw.text((x + 14, y + 10), label, font=lf, fill=GOLD)
    lw = draw.textlength(label, font=lf)
    items = ("Puerto Rico court cancels Luma contract 5\u20134  ·  "
             "2nd judge blocks Trump\u2019s birthright order  ·  "
             "Macy\u2019s parade postponed by weather  ·  "
             "U.S. stocks fall on AI fears")
    ff = sans(15)
    draw_para(draw, x + 14 + lw, y + 10, items, ff, w - 28 - lw, CREAM)
    return y + h


def build_front_page():
    img = Image.new("RGB", (PAGE, PAGE), PAPER)
    draw = ImageDraw.Draw(img)
    draw.rectangle([8, 8, PAGE - 8, PAGE - 8], outline=INK, width=2)
    y = draw_masthead(draw)
    y = draw_lead(draw, y + 6)
    y = draw_pair_row(draw, y + 12, [
        (paint_court_scene, "ISRAEL  ·  COURTS",
         "JUDGES URGE NETANYAHU BRIBERY CASE DROPPED",
         "Court says a conviction is unlikely in Case 4000; "
         "the PM demands his trial end at once."),
        (paint_airbase_scene, "UKRAINE  ·  WAR",
         "UKRAINE STRIKES RUSSIAN AIRBASE",
         "Five warplanes damaged at Savasleyka, east of Moscow, "
         "Kyiv says."),
    ])
    y = draw_trio_row(draw, y + 12, [
        (paint_fire_scene, "EGYPT  ·  DISASTER",
         "30 KILLED IN CAIRO TANKER FIRE",
         "Fuel truck overturns on the Ring Road and bursts into flames."),
        (paint_missile_scene, "NORTH KOREA",
         "KIM: DEPLOY MORE TACTICAL NUKES",
         "Pyongyang to widen its nuclear arsenal, KCNA reports."),
        (paint_refinery_scene, "GULF  ·  ENERGY",
         "HOUTHIS CLAIM SAUDI REFINERY HIT",
         "Tankers said hit by mines near Hormuz; oil steadies."),
    ])
    draw_footer(draw, y + 12)
    return img


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    out = Path(out_dir) / "entry.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    img = build_front_page()
    img.save(out, format="PNG")


if __name__ == "__main__":
    main()
