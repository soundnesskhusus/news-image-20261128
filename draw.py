#!/usr/bin/env python3
"""Evening edition front page for 28 Nov 2026.

Draws a 1024x1024 RGB newspaper front page, "THE WORLD TODAY —
EVENING EDITION", from six stories first reported on Saturday
28 November 2026. Pure Pillow, no network, no external assets.
"""
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 28

# Palette: ink field, cream paper, signal red, deep teal.
INK = (16, 20, 26)
PAPER = (247, 242, 231)
PAPER_DIM = (232, 226, 210)
RED = (178, 44, 36)
TEAL = (14, 108, 105)
TEAL_DARK = (9, 74, 72)
GOLD = (198, 148, 52)
GREY = (94, 100, 108)
FOOT_GREY = (158, 164, 172)
WHITE = (255, 255, 255)
CARD_LINE = (201, 194, 178)

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"


def font(name, size):
    return ImageFont.truetype(FONT_DIR + name, size)


TITLE = font("DejaVuSans-Bold.ttf", 58)
SUBTITLE = font("DejaVuSans-Bold.ttf", 21)
KICKER = font("DejaVuSans-Bold.ttf", 17)
HEAD = font("DejaVuSans-Bold.ttf", 30)
HEAD_SMALL = font("DejaVuSans-Bold.ttf", 24)
BODY = font("DejaVuSans.ttf", 19)
BODY_SMALL = font("DejaVuSans.ttf", 17)
FOOT = font("DejaVuSans.ttf", 15)
STAT = font("DejaVuSans-Bold.ttf", 62)
STAT_LABEL = font("DejaVuSans-Bold.ttf", 18)


def wrap(draw, text, fnt, width):
    """Greedy word wrap; returns a list of lines fitting `width` px."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, lines, fnt, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def masthead(draw):
    """Cream band: title, edition line, date rule."""
    top = MARGIN
    draw.rectangle([MARGIN, top, W - MARGIN, top + 92], fill=PAPER)
    draw.rectangle([MARGIN, top, W - MARGIN, top + 92],
                   outline=CARD_LINE, width=2)
    draw.rectangle([MARGIN, top, MARGIN + 10, top + 92], fill=RED)
    tx = MARGIN + 26
    draw.text((tx, top + 10), "THE WORLD TODAY", font=TITLE, fill=INK)
    draw.text((tx, top + 66), "EVENING EDITION  —  SATURDAY 28 NOVEMBER 2026",
              font=SUBTITLE, fill=TEAL_DARK)
    return top + 92


def lead_card(draw, y):
    """Full-width lead: big stat panel left, headline + body right."""
    h = 268
    draw.rectangle([MARGIN, y, W - MARGIN, y + h], fill=TEAL_DARK)
    # Stat panel.
    px0, px1 = MARGIN, MARGIN + 320
    draw.rectangle([px0, y, px1, y + h], fill=TEAL)
    draw.text((px0 + 22, y + 22), "BLACK FRIDAY", font=KICKER, fill=GOLD)
    draw.text((px0 + 22, y + 52), "$13.1bn", font=STAT, fill=WHITE)
    draw.text((px0 + 22, y + 138), "ONLINE SPEND —", font=STAT_LABEL, fill=WHITE)
    draw.text((px0 + 22, y + 162), "A NEW RECORD", font=STAT_LABEL, fill=WHITE)
    draw.text((px0 + 22, y + 205), "+11% ON LAST YEAR", font=STAT_LABEL, fill=GOLD)
    # Headline + body.
    tx = px1 + 26
    tw = W - MARGIN - tx - 22
    draw.text((tx, y + 18), "SHOPPERS SPEND BIG", font=KICKER, fill=GOLD)
    head = wrap(draw, "US online sales hit a record on Black Friday",
                HEAD, tw)
    yy = text_block(draw, tx, y + 44, head, HEAD, WHITE, 36)
    body = wrap(draw,
                "Adobe Analytics counted an 11% rise as shoppers snapped up "
                "toys and AI gadgets and stocked up on essentials, despite "
                "inflation squeezing holiday budgets.",
                BODY, tw)
    text_block(draw, tx, yy + 10, body, BODY, PAPER_DIM, 25)
    return y + h


def story_card(draw, x, y, w, h, tag, tag_fill, headline, body, head_fnt):
    """One paper card: coloured tag, headline, body, thin rule."""
    draw.rectangle([x, y, x + w, y + h], fill=PAPER)
    draw.rectangle([x, y, x + w, y + h], outline=CARD_LINE, width=2)
    draw.rectangle([x, y, x + w, y + 6], fill=tag_fill)
    pad = 20
    draw.text((x + pad, y + 18), tag, font=KICKER, fill=tag_fill)
    lines = wrap(draw, headline, head_fnt, w - 2 * pad)
    yy = text_block(draw, x + pad, y + 44, lines, head_fnt, INK, 30)
    blines = wrap(draw, body, BODY_SMALL, w - 2 * pad)
    text_block(draw, x + pad, yy + 8, blines, BODY_SMALL, GREY, 23)


def row_two(draw, y):
    """Two wide cards: WLFI crash, LA earthquake."""
    h = 216
    gap = 20
    w = (W - 2 * MARGIN - gap) // 2
    story_card(draw, MARGIN, y, w, h, "CRYPTO  •  MARKETS", RED,
               "Trump token WLFI crashes 50% overnight",
               "World Liberty's token fell to a record low near $0.016 after "
               "its reserve wallet sold $20m of ether at a steep loss; its "
               "USD1 stablecoin briefly slipped to 94 cents.",
               HEAD_SMALL)
    story_card(draw, MARGIN + w + gap, y, w, h, "USA  •  CALIFORNIA", TEAL,
               "Magnitude 5.0 quake rattles Los Angeles",
               "The tremor struck off Manhattan Beach at 9:30 a.m., shattering "
               "glass at LAX and forcing a Delta jet to abort its landing. "
               "Dozens of aftershocks followed; no major damage.",
               HEAD_SMALL)
    return y + h


def row_three(draw, y):
    """Three cards: Falklands ruling, Honduras crash, Gaza clinic."""
    h = 252
    gap = 16
    w = (W - 2 * MARGIN - 2 * gap) // 3
    story_card(draw, MARGIN, y, w, h, "SOUTH ATLANTIC", TEAL,
               "Court lets Falklands oil go ahead",
               "Maritime judges voted 18–3 against Argentina's bid to freeze "
               "the $2.1bn Sea Lion project; drilling starts in March 2027.",
               HEAD_SMALL)
    story_card(draw, MARGIN + w + gap, y, w, h, "HONDURAS", RED,
               "Bus plunges into ravine; 9 dead",
               "A passenger bus hit a pickup truck and fell into a ravine in "
               "Comayagua, killing nine and injuring 28 on a steep highway.",
               HEAD_SMALL)
    story_card(draw, MARGIN + 2 * (w + gap), y, w, h, "GAZA", RED,
               "Strike kills two MSF clinic staff",
               "Doctors Without Borders says a drone strike hit its Gaza City "
               "clinic, killing two watchmen; the charity counts 17 staff "
               "dead since October 2023.",
               HEAD_SMALL)
    return y + h


def footer(draw, y):
    """Sources line and competition credit."""
    draw.line([MARGIN, y, W - MARGIN, y], fill=GOLD, width=3)
    draw.text((MARGIN, y + 12),
              "SOURCES: REUTERS  •  AP  •  USGS  •  MSF  —  ALL FIRST REPORTED SATURDAY 28 NOVEMBER 2026",
              font=FOOT, fill=PAPER_DIM)
    draw.text((MARGIN, y + 34),
              "THE WORLD TODAY — EVENING EDITION  •  make.fun bounty news-image-20261128",
              font=FOOT, fill=FOOT_GREY)


def build():
    img = Image.new("RGB", (W, H), INK)
    draw = ImageDraw.Draw(img)
    y = masthead(draw)
    y = lead_card(draw, y + 16)
    y = row_two(draw, y + 16)
    y = row_three(draw, y + 16)
    footer(draw, y + 16)
    return img


if __name__ == "__main__":
    page = build()
    page.save("entry.png", "PNG")
    print("wrote entry.png", page.size, page.mode)



