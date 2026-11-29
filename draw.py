#!/usr/bin/env python3
"""Draw the 28 November 2026 world-news front page (1024x1024 PNG).

One image, six stories, all first reported Saturday 28 November 2026.
Layout: cream masthead, one wide lead card, a two-card row, a
three-card row, and a sources footer. Everything is drawn with PIL
primitives — no external assets, no network.
"""

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024

NAVY = (13, 27, 46)
NAVY_SOFT = (24, 44, 68)
CREAM = (247, 243, 232)
PAPER = (255, 252, 244)
INK = (20, 28, 40)
MUTED = (96, 104, 116)
GOLD = (198, 148, 52)
RED = (178, 34, 34)
BLUE = (31, 90, 160)
TEAL = (15, 120, 110)
AMBER = (176, 108, 16)
GREEN = (46, 125, 60)
SLATE = (84, 96, 112)

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"
BOLD = FONT_DIR + "DejaVuSans-Bold.ttf"
REG = FONT_DIR + "DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap_text(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, xy, lines, fnt, fill, leading):
    x, y = xy
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def story_card(draw, box, accent, kicker, headline, body, tag, head_size=29,
               body_size=18):
    """A cream story card: accent bar, kicker, headline, body, tag line."""
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(box, radius=10, fill=PAPER)
    draw.rounded_rectangle((x0, y0, x1, y0 + 7), radius=3, fill=accent)
    pad = 20
    cx = x0 + pad
    cw = (x1 - x0) - 2 * pad
    y = y0 + 22
    draw.text((cx, y), kicker, font=font(BOLD, 16), fill=accent)
    y += 30
    head_f = font(BOLD, head_size)
    lines = wrap_text(draw, headline, head_f, cw)
    y = draw_wrapped(draw, (cx, y), lines, head_f, INK, head_size + 7)
    y += 8
    body_f = font(REG, body_size)
    lines = wrap_text(draw, body, body_f, cw)
    y = draw_wrapped(draw, (cx, y), lines, body_f, (52, 60, 72),
                     body_size + 6)
    draw.text((cx, y1 - 30), tag, font=font(BOLD, 14), fill=MUTED)
    return y


def lead_visual(draw, box):
    """Left panel of the lead card: big 22, posts count, plane glyphs."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=NAVY_SOFT)
    draw.text((x0 + 26, y0 + 14), "22", font=font(BOLD, 100),
              fill=CREAM)
    draw.text((x0 + 26, y0 + 132), "CITIES & COUNTIES",
              font=font(BOLD, 21), fill=GOLD)
    draw.text((x0 + 26, y0 + 160), "VOTE IN ONE DAY",
              font=font(BOLD, 21), fill=CREAM)
    draw.text((x0 + 26, y0 + 200), "11,000+ local posts decided",
              font=font(REG, 18), fill=(196, 206, 218))
    # three small jet silhouettes, nose right, inside the panel
    for i, yy in enumerate((y0 + 228, y0 + 240, y0 + 252)):
        px = x0 + 28 + i * 52
        draw.polygon([(px, yy), (px + 34, yy + 5), (px, yy + 10),
                      (px + 8, yy + 5)], fill=GOLD)
        draw.line([(px - 8, yy + 5), (px, yy + 5)], fill=GOLD, width=2)


def masthead(draw):
    draw.rectangle((0, 0, W, 116), fill=NAVY)
    draw.text((24, 14), "THE WORLD TODAY", font=font(BOLD, 62),
              fill=CREAM)
    draw.text((24, 80), "28 NOV 2026  —  SATURDAY EDITION",
              font=font(BOLD, 23), fill=GOLD)
    draw.text((W - 24, 88), "SIX STORIES", font=font(BOLD, 20),
              fill=(196, 206, 218), anchor="ra")
    draw.line((24, 116, W - 24, 116), fill=GOLD, width=3)


def footer(draw):
    draw.text((24, 958),
              "Sources: Reuters · AP · ABC · BBC — all stories first "
              "reported 28 Nov 2026",
              font=font(REG, 17), fill=(196, 206, 218))
    draw.text((W - 24, 958), "news-image-20261128",
              font=font(REG, 17), fill=(150, 162, 178), anchor="ra")


def build():
    img = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(img)
    masthead(d)

    # LEAD — Taiwan votes (full-width card, visual panel + text)
    d.rounded_rectangle((24, 128, 1000, 404), radius=10, fill=PAPER)
    d.rounded_rectangle((24, 128, 1000, 135), radius=3, fill=BLUE)
    lead_visual(d, (24, 135, 400, 404))
    tx = 424
    tw = 1000 - 24 - tx
    y = 148
    d.text((tx, y), "TAIWAN  •  LOCAL ELECTIONS", font=font(BOLD, 16),
           fill=BLUE)
    y += 30
    hf = font(BOLD, 33)
    y = draw_wrapped(d, (tx, y),
                     wrap_text(d, "TAIWAN VOTES AS CHINA SENDS WARPLANES",
                               hf, tw), hf, INK, 40)
    y += 10
    bf = font(REG, 19)
    y = draw_wrapped(d, (tx, y),
                     wrap_text(d, "Voters pick mayors in all 22 cities and "
                               "counties and back nuclear power in a "
                               "referendum. The KMT holds Taipei; the DPP "
                               "gains elsewhere — as 33 Chinese warplanes "
                               "circle the island.", bf, tw),
                     bf, (52, 60, 72), 25)
    d.text((tx, 376), "TAIPEI — 28 NOV 2026", font=font(BOLD, 14),
           fill=MUTED)

    # ROW 2 — two cards
    story_card(d, (24, 416, 500, 652), RED,
               "AUSTRALIA  •  VICTORIA",
               "LANDSLIDE ENDS 12 YEARS OF LABOR RULE",
               "Wilson's Liberal–National coalition sweeps Victoria. "
               "Labor falls from 54 seats to about five; Premier "
               "Carroll loses his own seat.",
               "MELBOURNE — 28 NOV 2026", head_size=28)
    story_card(d, (524, 416, 1000, 652), AMBER,
               "UKRAINE WAR  •  DRONES",
               "RUSSIA CLAIMS RECORD 1,246 DRONES DOWNED",
               "Moscow claims a record 1,246 Ukrainian drones downed "
               "overnight — unverified. Kyiv floats a Black Sea "
               "ceasefire for food exports.",
               "MOSCOW — 28 NOV 2026", head_size=28)

    # ROW 3 — three cards
    story_card(d, (24, 664, 344, 944), TEAL,
               "AFGHANISTAN  •  BLAST",
               "BLAST BY SCHOOL KILLS 10, WOUNDS 110",
               "An explosives depot blows up beside a school in "
               "Asadabad, Kunar. Most of the wounded are children.",
               "ASADABAD — 28 NOV 2026", head_size=24, body_size=17)
    story_card(d, (352, 664, 672, 944), SLATE,
               "UNITED STATES  •  CYBER",
               "HACKERS BREACH AIR FORCE CLOUD",
               "Hackers got into Cloud One, the Air Force's cloud "
               "platform. Cyber Command is assessing the damage.",
               "WASHINGTON — 28 NOV 2026", head_size=24, body_size=17)
    story_card(d, (680, 664, 1000, 944), GREEN,
               "ISRAEL  •  UNITY DEAL",
               "NETANYAHU OFFERS RIVAL FIRST TURN AS PM",
               "Netanyahu proposes a rotating premiership with "
               "Eisenkot serving first. Talks open Sunday.",
               "JERUSALEM — 28 NOV 2026", head_size=24, body_size=17)

    footer(d)
    return img


if __name__ == "__main__":
    import os
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", ".")
    os.makedirs(out, exist_ok=True)
    build().save(os.path.join(out, "entry.png"))
    print("wrote", os.path.join(out, "entry.png"))
