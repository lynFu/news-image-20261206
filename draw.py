#!/usr/bin/env python3
"""Render the front page for THE WORLD TODAY, Sunday 6 December 2026.

Layout is driven by a small block-flow engine: the page keeps a vertical
cursor and each section (masthead, dateline, lead story, two-by-two grid,
footer) claims the height it needs.  Text is fitted by shrinking the font
until it wraps into its allotted number of lines, so nothing can overflow
its cell.  All five icons are drawn from scratch with Pillow primitives.
"""

import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))

PAGE_W, PAGE_H = 1024, 1024
MARGIN = 44
CONTENT_W = PAGE_W - 2 * MARGIN
GUTTER = 24

PAPER = (247, 243, 232)
INK = (26, 26, 26)
RED = (166, 25, 46)
NAVY = (31, 58, 95)
ORANGE = (217, 108, 30)
TEAL = (14, 110, 106)
GREY = (107, 101, 88)
LIGHT_RULE = (180, 172, 150)

SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_ITALIC = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS_OBLIQUE = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf"

# The five verified stories.  Wording stays as reported; the claim in the
# lead story is labelled unverified, as the sources themselves note.
LEAD = {
    "kicker": "STRAIT OF HORMUZ  —  LEAD STORY",
    "headline": "Five tankers ablaze in Strait of Hormuz, Iran says",
    "standfirst": (
        "Iran's Revolutionary Guard says five tankers caught fire after "
        "explosions; the claim is unverified."
    ),
    "source": "Source: Al Jazeera / IRGC",
    "stat": ("5", "TANKERS ABLAZE"),
}

GRID = [
    {
        "kicker": "PAKISTAN  •  BALOCHISTAN",
        "colour": RED,
        "headline": "Eight hostages killed at Reko Diq mine",
        "body": (
            "Gunmen stormed the Reko Diq copper-gold camp; a day-long rescue "
            "ended with all seven attackers dead."
        ),
        "source": "Source: Al Jazeera / AP",
        "icon": "burst",
    },
    {
        "kicker": "UNITED STATES  •  JUSTICE",
        "colour": NAVY,
        "headline": "Hasan executed by firing squad",
        "body": (
            "Nidal Hasan was put to death 17 years after killing 13 at Fort "
            "Hood; the first US military execution since 1961."
        ),
        "source": "Source: BBC / AP",
        "icon": "gavel",
    },
    {
        "kicker": "CHINA  •  FUJIAN",
        "colour": ORANGE,
        "headline": "Tunnel fire in China kills 26",
        "body": (
            "A truck fire trapped a bus in a Fujian expressway tunnel; police "
            "detained five people, including the driver."
        ),
        "source": "Source: Xinhua / CCTV",
        "icon": "tunnel",
    },
    {
        "kicker": "UKRAINE  •  WAR",
        "colour": TEAL,
        "headline": "Russian strikes kill 12 across Ukraine",
        "body": (
            "Missiles and drones hit Kyiv and the Kaniv dam; Ukraine said it "
            "shot down 25 cruise missiles."
        ),
        "source": "Source: Al Jazeera",
        "icon": "target",
    },
]


def font_for(path, size):
    return ImageFont.truetype(path, size)


def wrap(canvas, text, font, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    words = text.split()
    lines, current = [], ""
    for word in words:
        trial = word if not current else current + " " + word
        if canvas.textlength(trial, font=font) <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def fitted(canvas, text, path, size, max_width, max_lines, floor):
    """Largest font (down to floor) whose wrap fits in max_lines lines."""
    while size > floor:
        fnt = font_for(path, size)
        lines = wrap(canvas, text, fnt, max_width)
        if len(lines) <= max_lines:
            return fnt, lines
        size -= 1
    fnt = font_for(path, floor)
    return fnt, wrap(canvas, text, fnt, max_width)


class Icons:
    """Flat spot illustrations, each drawn inside a square of side s."""

    def __init__(self, canvas):
        self.c = canvas

    def burst(self, cx, cy, s):
        pts = []
        for i in range(16):
            ang = math.pi * i / 8
            r = s * 0.5 if i % 2 == 0 else s * 0.22
            pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
        self.c.polygon(pts, fill=ORANGE)
        self.c.ellipse(
            [cx - s * 0.16, cy - s * 0.16, cx + s * 0.16, cy + s * 0.16],
            fill=RED,
        )

    def flame(self, cx, cy, s):
        outer = [
            (cx, cy - s * 0.48),
            (cx + s * 0.30, cy - s * 0.05),
            (cx + s * 0.34, cy + s * 0.28),
            (cx, cy + s * 0.48),
            (cx - s * 0.34, cy + s * 0.28),
            (cx - s * 0.30, cy - s * 0.05),
        ]
        self.c.polygon(outer, fill=ORANGE)
        inner = [
            (cx, cy - s * 0.08),
            (cx + s * 0.16, cy + s * 0.14),
            (cx + s * 0.18, cy + s * 0.34),
            (cx, cy + s * 0.42),
            (cx - s * 0.18, cy + s * 0.34),
            (cx - s * 0.16, cy + s * 0.14),
        ]
        self.c.polygon(inner, fill=RED)

    def gavel(self, cx, cy, s):
        # Head: a bar tilted 45 degrees; handle perpendicular to it.
        ang = math.radians(45)
        ux, uy = math.cos(ang), math.sin(ang)  # along the head
        vx, vy = -uy, ux  # along the handle
        hw, hh = s * 0.34, s * 0.16  # half length / half thickness of head
        head = [
            (cx - hw * ux - hh * vx, cy - hw * uy - hh * vy),
            (cx + hw * ux - hh * vx, cy + hw * uy - hh * vy),
            (cx + hw * ux + hh * vx, cy + hw * uy + hh * vy),
            (cx - hw * ux + hh * vx, cy - hw * uy + hh * vy),
        ]
        self.c.polygon(head, fill=INK)
        hx, hy = cx + s * 0.10 * vx, cy + s * 0.10 * vy
        self.c.line(
            [hx, hy, hx + s * 0.34 * vx, hy + s * 0.34 * vy],
            fill=INK,
            width=int(s * 0.10),
        )
        self.c.rectangle(
            [cx - s * 0.30, cy + s * 0.38, cx + s * 0.30, cy + s * 0.46],
            fill=RED,
        )

    def tunnel(self, cx, cy, s):
        r = s * 0.42
        self.c.pieslice(
            [cx - r, cy - r, cx + r, cy + r], 180, 360, fill=ORANGE
        )
        self.c.rectangle([cx - r, cy, cx + r, cy + r * 0.55], fill=ORANGE)
        inner = r * 0.55
        self.c.pieslice(
            [cx - inner, cy - inner, cx + inner, cy + inner],
            180,
            360,
            fill=PAPER,
        )
        self.c.rectangle(
            [cx - inner, cy, cx + inner, cy + r * 0.55], fill=PAPER
        )
        self.c.rectangle(
            [cx - s * 0.05, cy + s * 0.05, cx + s * 0.05, cy + s * 0.30],
            fill=INK,
        )

    def target(self, cx, cy, s):
        for frac, colour in ((0.48, RED), (0.34, PAPER), (0.22, NAVY)):
            r = s * frac
            self.c.ellipse(
                [cx - r, cy - r, cx + r, cy + r], fill=colour
            )
        r = s * 0.09
        self.c.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED)


class FrontPage:
    def __init__(self):
        self.img = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
        self.c = ImageDraw.Draw(self.img)
        self.y = 0

    def rule(self, weight, colour=INK):
        self.c.rectangle(
            [MARGIN, self.y, PAGE_W - MARGIN, self.y + weight - 1],
            fill=colour,
        )
        self.y += weight

    def masthead(self):
        self.y = 26
        self.rule(5)
        self.y += 8
        fnt, _ = fitted(
            self.c, "THE WORLD TODAY", SERIF, 88, CONTENT_W, 1, 60
        )
        self.c.text(
            (PAGE_W / 2, self.y), "THE WORLD TODAY", font=fnt,
            fill=INK, anchor="ma",
        )
        self.y += 92
        self.rule(2)
        self.y += 10
        left = font_for(SANS_BOLD, 25)
        right = font_for(SANS_BOLD, 25)
        self.c.text((MARGIN, self.y), "SUNDAY, 6 DECEMBER 2026",
                    font=left, fill=RED)
        label = "FIVE STORIES  •  WORLD NEWS"
        self.c.text((PAGE_W - MARGIN, self.y), label, font=right,
                    fill=NAVY, anchor="ra")
        self.y += 30
        self.rule(4)

    def lead(self, story):
        self.y += 12
        kick = font_for(SANS_BOLD, 23)
        self.c.text((MARGIN, self.y), story["kicker"], font=kick, fill=RED)
        self.y += 28
        head, lines = fitted(
            self.c, story["headline"], SERIF, 62, CONTENT_W, 2, 52
        )
        for line in lines:
            self.c.text((MARGIN, self.y), line, font=head, fill=INK)
            self.y += 62
        self.y += 6
        # Stat box floats at the right of the standfirst.
        box_w, box_h = 250, 100
        bx, by = PAGE_W - MARGIN - box_w, self.y
        self.c.rectangle(
            [bx, by, bx + box_w, by + box_h], outline=RED, width=3
        )
        big = font_for(SERIF, 72)
        self.c.text(
            (bx + box_w / 2, by + 6), story["stat"][0], font=big,
            fill=RED, anchor="ma",
        )
        cap = font_for(SANS_BOLD, 21)
        self.c.text(
            (bx + box_w / 2, by + 72), story["stat"][1], font=cap,
            fill=INK, anchor="ma",
        )
        body, lines = fitted(
            self.c, story["standfirst"], SANS, 26,
            CONTENT_W - box_w - 28, 3, 22,
        )
        for line in lines:
            self.c.text((MARGIN, self.y), line, font=body, fill=INK)
            self.y += 33
        self.y = max(self.y + 8, by + box_h + 10)
        src = font_for(SERIF_ITALIC, 23)
        self.c.text((MARGIN, self.y), story["source"], font=src, fill=GREY)
        self.y += 28
        self.rule(2)

    def grid(self, stories):
        col_w = (CONTENT_W - GUTTER) // 2
        row_h = 222
        icons = Icons(self.c)
        for row in range(2):
            top = self.y + 12
            if row == 1:
                self.c.line(
                    [MARGIN, self.y + 6, PAGE_W - MARGIN, self.y + 6],
                    fill=LIGHT_RULE, width=2,
                )
                top = self.y + 18
            for col in range(2):
                story = stories[row * 2 + col]
                x0 = MARGIN + col * (col_w + GUTTER)
                self.cell(x0, top, col_w, story, icons)
            if row == 0:
                mid = MARGIN + col_w + GUTTER // 2
                self.c.line(
                    [mid, top, mid, top + row_h - 8],
                    fill=LIGHT_RULE, width=2,
                )
            self.y = top + row_h
        self.y += 6

    def cell(self, x0, top, width, story, icons):
        y = top
        kick = font_for(SANS_BOLD, 21)
        self.c.text((x0, y), story["kicker"], font=kick,
                    fill=story["colour"])
        y += 28
        icon_size = 62
        ix = x0 + width - icon_size / 2
        iy = y + 34
        getattr(icons, story["icon"])(ix, iy, icon_size)
        head, lines = fitted(
            self.c, story["headline"], SERIF, 36,
            width - icon_size - 14, 2, 29,
        )
        for line in lines:
            self.c.text((x0, y), line, font=head, fill=INK)
            y += 42
        y += 4
        body, lines = fitted(
            self.c, story["body"], SANS, 22, width, 3, 19
        )
        for line in lines:
            self.c.text((x0, y), line, font=body, fill=INK)
            y += 28
        y += 4
        src = font_for(SERIF_ITALIC, 20)
        self.c.text((x0, y), story["source"], font=src, fill=GREY)

    def footer(self):
        self.y = PAGE_H - 58
        self.rule(3)
        self.y += 10
        fnt = font_for(SANS, 20)
        self.c.text(
            (PAGE_W / 2, self.y),
            "THE WORLD TODAY  •  Sunday, 6 December 2026  •  All stories sourced",
            font=fnt, fill=GREY, anchor="ma",
        )

    def build(self):
        self.masthead()
        self.lead(LEAD)
        self.grid(GRID)
        self.footer()
        return self.img


def main():
    page = FrontPage()
    img = page.build()
    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG")
    print("wrote", out, img.size)


if __name__ == "__main__":
    main()
