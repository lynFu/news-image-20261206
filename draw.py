#!/usr/bin/env python3
"""Draw the 1024x1024 newspaper front page for 6 December 2026.

Flat editorial style, drawn entirely with Pillow primitives.
Run: python3 draw.py  -> writes entry.png next to this file.
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
PAPER = (248, 244, 233)
INK = (25, 25, 25)
RED = (158, 27, 27)
NAVY = (35, 64, 107)
TEAL = (29, 107, 95)
ORANGE = (214, 106, 24)
GREY = (110, 105, 95)
LIGHT_RULE = (190, 182, 166)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
SANS_I = "/usr/share/fonts/truetype/noto/NotoSans-Italic.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines."""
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


def draw_wrapped(draw, x, y, text, fnt, max_w, fill, leading):
    lines = wrap(draw, text, fnt, max_w)
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def rule(draw, x0, x1, y, width=2, fill=INK):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


def kicker(draw, x, y, text, color):
    f = font(SANS_B, 21)
    draw.text((x, y), text, font=f, fill=color)
    return y + 30


def source_line(draw, x, y, text):
    f = font(SANS_I, 20)
    draw.text((x, y), text, font=f, fill=GREY)
    return y + 26


def icon_flame(draw, cx, cy, s):
    # Stylised flat flame: outer orange teardrop, inner red core.
    pts = [
        (cx, cy - s),
        (cx + s * 0.62, cy - s * 0.1),
        (cx + s * 0.5, cy + s * 0.55),
        (cx + s * 0.18, cy + s * 0.85),
        (cx - s * 0.18, cy + s * 0.85),
        (cx - s * 0.5, cy + s * 0.55),
        (cx - s * 0.62, cy - s * 0.1),
    ]
    draw.polygon(pts, fill=ORANGE)
    draw.ellipse([cx - s * 0.26, cy - s * 0.05, cx + s * 0.26, cy + s * 0.62],
                 fill=RED)


def icon_burst(draw, cx, cy, s):
    # Flat explosion starburst: red centre, orange spikes.
    import math
    spikes = []
    for i in range(12):
        ang = math.pi * i / 6
        r = s if i % 2 == 0 else s * 0.45
        spikes.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    draw.polygon(spikes, fill=ORANGE)
    draw.ellipse([cx - s * 0.38, cy - s * 0.38, cx + s * 0.38, cy + s * 0.38],
                 fill=RED)


def icon_target(draw, cx, cy, s):
    # Concentric crosshair rings: navy outer, red middle, ink centre.
    draw.ellipse([cx - s, cy - s, cx + s, cy + s], outline=NAVY, width=5)
    draw.ellipse([cx - s * 0.62, cy - s * 0.62, cx + s * 0.62, cy + s * 0.62],
                 outline=RED, width=5)
    draw.ellipse([cx - s * 0.22, cy - s * 0.22, cx + s * 0.22, cy + s * 0.22],
                 fill=INK)


def icon_gavel(draw, cx, cy, s):
    # Flat gavel: head slanted at 45 degrees, handle running
    # perpendicular to the head's long axis. (The old version ran the
    # handle along the head's axis, so head + handle merged into one
    # bar and read as a pen.)
    import math
    ux, uy = math.cos(-math.pi / 4), math.sin(-math.pi / 4)
    vx, vy = -uy, ux  # perpendicular to the head: down-right
    hx, hy = cx + 8, cy - 12
    hl, hw = 30, 13
    pts = [
        (hx + hl * ux + hw * vx, hy + hl * uy + hw * vy),
        (hx + hl * ux - hw * vx, hy + hl * uy - hw * vy),
        (hx - hl * ux - hw * vx, hy - hl * uy - hw * vy),
        (hx - hl * ux + hw * vx, hy - hl * uy + hw * vy),
    ]
    draw.polygon(pts, fill=INK)
    # Handle: from the middle of the head, down-right, perpendicular.
    draw.line([(hx, hy), (cx + s * 0.75, cy + s * 0.95)],
              fill=INK, width=9)
    # Sound block below.
    draw.line([(cx - s * 0.8, cy + s * 1.05), (cx + s * 0.8, cy + s * 1.05)],
              fill=RED, width=6)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 42  # margin
    R = W - M

    # ---- Masthead -------------------------------------------------------
    rule(d, M, R, 26, width=4)
    mast = font(SERIF_B, 86)
    title = "THE WORLD TODAY"
    tw = d.textlength(title, font=mast)
    d.text(((W - tw) / 2, 40), title, font=mast, fill=INK)
    rule(d, M, R, 148, width=2)
    dateline = font(SANS_B, 24)
    d.text((M, 160), "SUNDAY, 6 DECEMBER 2026", font=dateline, fill=RED)
    right = "FIVE STORIES  •  WORLD NEWS"
    rw = d.textlength(right, font=dateline)
    d.text((R - rw, 160), right, font=dateline, fill=NAVY)
    rule(d, M, R, 198, width=4)

    # ---- Lead story: Strait of Hormuz ------------------------------------
    y = 218
    y = kicker(d, M, y, "STRAIT OF HORMUZ  —  LEAD STORY", RED)
    head = font(SERIF_B, 52)
    y = draw_wrapped(d, M, y + 2, "Five tankers ablaze in Strait of Hormuz, Iran says",
                     head, R - M, INK, 60)
    y += 8
    # Summary on the left, big "5" stat box on the right.
    stat_x = 800
    d.rectangle([stat_x, y - 6, R, y + 96], outline=RED, width=3)
    big = font(SERIF_B, 58)
    num = "5"
    nw = d.textlength(num, font=big)
    d.text((stat_x + (R - stat_x - nw) / 2, y + 2), num, font=big, fill=RED)
    lab = font(SANS_B, 18)
    lbl = "TANKERS ABLAZE"
    lw = d.textlength(lbl, font=lab)
    d.text((stat_x + (R - stat_x - lw) / 2, y + 70), lbl, font=lab, fill=INK)
    body = font(SANS, 25)
    y = draw_wrapped(
        d, M, y,
        "Iran's Revolutionary Guard says five tankers caught fire after "
        "explosions in the strait; the claim is unverified.",
        body, stat_x - M - 24, INK, 33)
    y += 4
    y = source_line(d, M, y, "Source: Al Jazeera / IRGC")
    rule(d, M, R, 482, width=3)

    # ---- Grid: stories 2-5 ----------------------------------------------
    gx0, gx1 = M, (W // 2) - 14
    gx2, gx3 = (W // 2) + 14, R
    gy_top, gy_mid = 500, 736
    cell_h = 228
    vline_x = W // 2
    rule(d, gx0, gx3, gy_mid - 10, width=1, fill=LIGHT_RULE)
    d.line([(vline_x, gy_top), (vline_x, gy_top + 2 * cell_h)],
           fill=LIGHT_RULE, width=1)

    stories = [
        {
            "x": gx0, "y": gy_top, "w": gx1 - gx0,
            "kicker": "PAKISTAN  •  BALOCHISTAN", "color": RED,
            "headline": "Eight hostages killed at Pakistan mine",
            "summary": "Gunmen stormed the Reko Diq copper-gold camp; a "
                       "day-long rescue ended with all seven attackers dead.",
            "source": "Source: Al Jazeera / AP",
            "icon": "burst",
        },
        {
            "x": gx2, "y": gy_top, "w": gx3 - gx2,
            "kicker": "UNITED STATES  •  JUSTICE", "color": NAVY,
            "headline": "Hasan executed by firing squad",
            "summary": "Nidal Hasan was put to death 17 years after killing "
                       "13 at Fort Hood; the first US military execution "
                       "since 1961.",
            "source": "Source: BBC / AP",
            "icon": "gavel",
        },
        {
            "x": gx0, "y": gy_mid, "w": gx1 - gx0,
            "kicker": "CHINA  •  FUJIAN", "color": ORANGE,
            "headline": "Tunnel fire in China kills 26, driver held",
            "summary": "A truck fire trapped a bus in a Fujian expressway "
                       "tunnel; police detained five people, including "
                       "the driver.",
            "source": "Source: Xinhua / CCTV",
            "icon": "flame",
        },
        {
            "x": gx2, "y": gy_mid, "w": gx3 - gx2,
            "kicker": "UKRAINE  •  WAR", "color": TEAL,
            "headline": "Russian strikes kill 12 across Ukraine",
            "summary": "Missiles and drones hit Kyiv and the Kaniv dam; "
                       "Ukraine said it shot down 25 cruise missiles.",
            "source": "Source: Al Jazeera",
            "icon": "target",
        },
    ]

    for s in stories:
        x, y, w = s["x"], s["y"], s["w"]
        y = kicker(d, x, y, s["kicker"], s["color"])
        hfont = font(SERIF_B, 29)
        y = draw_wrapped(d, x, y, s["headline"], hfont, w - 78, INK, 36)
        # Icon at top-right of the cell.
        ix, iy = x + w - 62, s["y"] + 34
        if s["icon"] == "flame":
            icon_flame(d, ix + 28, iy + 26, 30)
        elif s["icon"] == "burst":
            icon_burst(d, ix + 28, iy + 26, 30)
        elif s["icon"] == "target":
            icon_target(d, ix + 28, iy + 26, 30)
        else:
            icon_gavel(d, ix + 28, iy + 26, 28)
        y += 4
        bfont = font(SANS, 21)
        y = draw_wrapped(d, x, y, s["summary"], bfont, w - 12, INK, 28)
        y += 2
        source_line(d, x, y, s["source"])

    # ---- Footer ----------------------------------------------------------
    rule(d, M, R, 986, width=3)
    foot = font(SANS, 19)
    ftxt = "THE WORLD TODAY  •  Sunday, 6 December 2026  •  All stories sourced"
    fw = d.textlength(ftxt, font=foot)
    d.text(((W - fw) / 2, 996), ftxt, font=foot, fill=GREY)

    img.save(OUT, format="PNG")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
