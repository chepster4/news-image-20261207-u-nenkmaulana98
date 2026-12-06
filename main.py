#!/usr/bin/env python3
"""news-image-20261207: one-page newspaper front page for Monday 7 December 2026.

Standard library only. Draws a 1024x1024 PNG with a built-in 5x7 bitmap
font and a hand-rolled PNG encoder. Deterministic: no time, no random,
no network, no external assets.
"""
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font 5x7
# Each glyph is 7 rows of 5 bits ("#" = on). All page text is uppercase.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
}

# ---------------------------------------------------------------- colours
WHITE = (255, 255, 255)
PAPER = (253, 250, 240)
INK = (18, 18, 18)
GREY = (90, 90, 90)
LIGHT = (232, 228, 218)
RED = (178, 34, 34)
NAVY = (28, 52, 92)
SKY = (176, 208, 232)
SEA = (52, 110, 158)
SAND = (214, 196, 158)
ORANGE = (224, 122, 26)
YELLOW = (240, 196, 64)
GREEN = (46, 120, 70)
TEAL = (32, 120, 116)

# ---------------------------------------------------------------- canvas
buf = bytearray(W * H * 3)
for i in range(0, len(buf), 3):
    buf[i], buf[i + 1], buf[i + 2] = PAPER


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        o = (y * W + x) * 3
        buf[o], buf[o + 1], buf[o + 2] = c


def fill(x, y, w, h, c):
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    for yy in range(y0, y1):
        o = (yy * W + x0) * 3
        for xx in range(x0, x1):
            buf[o], buf[o + 1], buf[o + 2] = c
            o += 3


def hline(x, y, w, c, t=1):
    fill(x, y, w, t, c)


def vline(x, y, h, c, t=1):
    fill(x, y, t, h, c)


def rect(x, y, w, h, c, t=1):
    hline(x, y, w, c, t)
    hline(x, y + h - t, w, c, t)
    vline(x, y, h, c, t)
    vline(x + w - t, y, h, c, t)


def disc(cx, cy, r, c):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                px(xx, yy, c)


def tri(x1, y1, x2, y2, x3, y3, c):
    # scanline triangle fill
    pts = sorted([(x1, y1), (x2, y2), (x3, y3)], key=lambda p: p[1])
    (ax, ay), (bx, by), (cx, cy) = pts
    if ay == cy:
        return
    def interp(y, p, q):
        if q[1] == p[1]:
            return p[0]
        return p[0] + (q[0] - p[0]) * (y - p[1]) / (q[1] - p[1])
    for y in range(ay, cy + 1):
        if y < by:
            xa, xb = interp(y, (ax, ay), (bx, by)), interp(y, (ax, ay), (cx, cy))
        else:
            xa, xb = interp(y, (bx, by), (cx, cy)), interp(y, (ax, ay), (cx, cy))
        for x in range(int(min(xa, xb)), int(max(xa, xb)) + 1):
            px(x, y, c)


# ---------------------------------------------------------------- text
def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(x, y, s, scale, c, bold=False):
    s = s.upper()
    cx = x
    for ch in s:
        g = FONT.get(ch, FONT[" "])
        for r in range(7):
            row = g[r]
            for col in range(5):
                if row[col] == "1":
                    fill(cx + col * scale, y + r * scale, scale, scale, c)
                    if bold:
                        fill(cx + col * scale + max(1, scale // 2), y + r * scale,
                             scale, scale, c)
        cx += 6 * scale
    return cx


def wrap(s, width, scale):
    """Greedy word wrap; returns list of lines fitting width px."""
    words = s.upper().split()
    lines, cur = [], ""
    for wd in words:
        trial = wd if not cur else cur + " " + wd
        if text_w(trial, scale) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def para(x, y, s, width, scale, c, bold=False, lh=None):
    """Draw wrapped paragraph; returns y after last line."""
    lh = lh or 7 * scale + 4
    for ln in wrap(s, width, scale):
        draw_text(x, y, ln, scale, c, bold)
        y += lh
    return y


# ---------------------------------------------------------------- PNG
def write_png(path):
    raw = bytearray()
    stride = W * 3
    for yy in range(H):
        raw.append(0)
        raw += buf[yy * stride:(yy + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(typ, data):
        c = struct.pack(">I", len(data)) + typ + data
        return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ---------------------------------------------------------------- illustrations
# Small geometric scenes that support each story, drawn inside a box.

def scene(box, kind):
    x, y, w, h = box
    fill(x, y, w, h, SKY if kind in ("hormuz", "space") else LIGHT)
    rect(x, y, w, h, INK, 2)
    cx, cy = x + w // 2, y + h // 2
    if kind == "gaza":
        fill(x, y + h - 34, w, 34, SAND)
        for bx, bh in ((x + 8, 46), (x + 34, 62), (x + 64, 40)):
            fill(bx, y + h - 34 - bh, 22, bh, GREY)
        disc(cx + 18, cy - 12, 20, YELLOW)
        disc(cx + 18, cy - 12, 12, ORANGE)
        for dx, dy in ((-24, -20), (26, -26), (-30, 4), (30, 8)):
            tri(cx + 18, cy - 12, cx + 18 + dx, cy - 12 + dy,
                cx + 18 + dx // 2, cy - 12 + dy // 2 + 6, RED)
        fill(x + 8, y + h - 20, 30, 6, INK)
    elif kind == "hormuz":
        fill(x, y + h - 40, w, 40, SEA)
        for wy in (y + h - 32, y + h - 20, y + h - 10):
            hline(x + 4, wy, w - 8, WHITE, 2)
        fill(cx - 34, cy - 6, 68, 16, INK)          # tanker hull
        fill(cx - 26, cy - 22, 20, 16, RED)         # containers
        fill(cx - 2, cy - 22, 20, 16, YELLOW)
        fill(cx + 22, cy - 30, 6, 24, INK)         # funnel
        disc(x + w - 18, y + 16, 10, YELLOW)       # sun
        tri(cx - 44, cy - 30, cx - 30, cy - 52, cx - 22, cy - 30, ORANGE)  # flame
        tri(cx - 38, cy - 30, cx - 30, cy - 46, cx - 24, cy - 30, RED)
    elif kind == "mi6":
        fill(x, y + h - 26, w, 26, SAND)
        fill(cx - 6, cy - 34, 12, 40, NAVY)        # speaker
        disc(cx, cy - 42, 9, (222, 190, 150))     # head
        fill(cx - 22, cy - 6, 44, 12, INK)        # shoulders
        fill(cx + 10, cy - 30, 4, 30, INK)        # mic stand
        disc(cx + 12, cy - 32, 5, INK)            # mic
        fill(cx - 30, cy + 8, 60, 6, RED)         # podium front
    elif kind == "gambia":
        fill(x, y + h - 26, w, 26, SAND)
        fill(cx - 26, cy - 18, 52, 34, NAVY)      # ballot box
        fill(cx - 32, cy - 26, 64, 10, RED)       # lid
        fill(cx - 8, cy - 30, 16, 4, INK)         # slot
        tri(cx - 14, cy - 44, cx - 2, cy - 30, cx + 6, cy - 52, WHITE)  # ballot
        rect(cx - 14, cy - 44, 20, 16, INK, 1)
        for dx in (-18, 14):
            disc(cx + dx, cy - 44, 4, GREEN)
    elif kind == "space":
        fill(x, y, w, h, NAVY)
        for sx, sy in ((x + 12, y + 12), (x + 30, y + 30), (x + w - 14, y + 40),
                       (x + 18, y + h - 16), (x + w - 26, y + 14)):
            disc(sx, sy, 2, WHITE)
        fill(cx - 26, cy - 8, 20, 16, LIGHT)      # panel
        fill(cx + 6, cy - 8, 20, 16, LIGHT)       # panel
        fill(cx - 6, cy - 12, 12, 24, YELLOW)     # body
        disc(cx, cy - 16, 4, RED)                # antenna
        disc(x + w - 20, y + h - 18, 22, SEA)    # earth arc
        fill(x, y + h - 8, w, 8, GREEN)
    elif kind == "tunnel":
        fill(x, y, w, h, (60, 60, 60))
        tri(cx, y + 8, x + 10, y + h - 10, x + w - 10, y + h - 10, (40, 40, 40))
        fill(cx - 30, cy + 6, 60, 22, RED)        # truck
        fill(cx - 30, cy + 6, 18, 22, ORANGE)
        disc(cx - 18, cy + 30, 6, INK)
        disc(cx + 18, cy + 30, 6, INK)
        tri(cx - 6, cy - 26, cx + 6, cy - 2, cx + 16, cy - 26, ORANGE)
        tri(cx - 2, cy - 20, cx + 6, cy - 2, cx + 12, cy - 20, YELLOW)
    elif kind == "nuclear":
        fill(cx - 26, cy - 34, 52, 70, (168, 168, 168))   # tower
        fill(cx - 32, cy - 40, 64, 8, GREY)
        fill(cx - 20, cy - 34, 40, 70, LIGHT)
        tri(cx + 8, cy - 46, cx - 2, cy - 20, cx + 8, cy - 20, YELLOW)
        tri(cx + 8, cy - 20, cx - 2, cy - 20, cx + 4, cy + 2, YELLOW)
        disc(x + w - 16, y + 14, 9, YELLOW)
    elif kind == "lebanon":
        fill(x, y + h - 24, w, 24, (120, 120, 120))
        fill(cx - 34, cy - 6, 68, 14, ORANGE)     # barricade
        for bx in range(cx - 34, cx + 34, 12):
            vline(bx, cy - 14, 22, INK, 3)
        for dx, dy in ((-26, -26), (-12, -32), (4, -28), (20, -24)):
            disc(cx + dx, cy + dy, 5, NAVY)
            fill(cx + dx - 4, cy + dy + 5, 8, 12, RED)
        disc(cx - 30, cy - 34, 6, YELLOW)
    elif kind == "g20":
        fill(x, y + h - 30, w, 30, SAND)
        fill(cx - 40, cy - 4, 80, 10, NAVY)       # table
        fill(cx - 34, cy + 6, 6, 24, INK)
        fill(cx + 28, cy + 6, 6, 24, INK)
        for fx, fc in ((-30, GREEN), (-10, RED), (10, (30, 120, 60)), (30, NAVY)):
            vline(cx + fx, cy - 34, 30, INK, 2)
            fill(cx + fx + 2, cy - 34, 16, 11, fc)
        disc(cx, cy - 44, 12, SKY)               # globe
        fill(cx - 12, cy - 44, 24, 3, GREEN)


# ---------------------------------------------------------------- stories
# Verified stories for Monday 7 December 2026 (see STORIES.md).
LEAD = {
    "tag": "LEAD STORY - MIDDLE EAST",
    "headline": "ISRAEL STRIKE KILLS HAMAS MILITARY CHIEF IN GAZA CITY",
    "body": ("ISRAEL SAID ITS 6 DEC STRIKE IN GAZA CITY KILLED HAMAS MILITARY "
             "CHIEF NAFEZ SABIH. CIVIL DEFENCE SAID AT LEAST SIX PEOPLE WERE "
             "KILLED IN THE ATTACK."),
    "source": "SOURCE: ISRAEL / GAZA CIVIL DEFENCE - 7 DEC 2026",
    "art": "gaza",
}

CARDS = [
    {"tag": "MIDDLE EAST - 7 DEC 2026",
     "headline": "FIRE AND A JET DOWN IN THE STRAIT OF HORMUZ",
     "body": ("FIVE TANKERS BURNED IN THE STRAIT ON 5 DEC. "
              "A US F-16 CRASHED; PILOT RESCUED SAFE."),
     "source": "SOURCE: IRGC / WSJ", "art": "hormuz"},
    {"tag": "UKRAINE WAR - 7 DEC 2026",
     "headline": "MI6 CHIEF: RUSSIA HAS LOST 600,000 TROOPS",
     "body": ("AT THE DOHA FORUM, MI6 CHIEF METREWELI SAID 600,000+ RUSSIAN "
              "TROOPS HAVE DIED IN UKRAINE."),
     "source": "SOURCE: MI6 / DOHA FORUM", "art": "mi6"},
    {"tag": "AFRICA - 7 DEC 2026",
     "headline": "GAMBIA VOTES AS BARROW SEEKS THIRD TERM",
     "body": ("VOTING ENDED SATURDAY AS PRESIDENT BARROW SOUGHT A THIRD TERM "
              "AGAINST SIX CHALLENGERS."),
     "source": "SOURCE: GAMBIA ELECTION", "art": "gambia"},
    {"tag": "SPACE - 7 DEC 2026",
     "headline": "CHINA TESTS SATELLITE WEAPON, US ADMIRAL WARNS",
     "body": ("CHINA REPORTEDLY TESTED A SATELLITE WEAPON THAT INTERCEPTS "
              "MISSILES. A US ADMIRAL WARNED."),
     "source": "SOURCE: US REPORTS", "art": "space"},
    {"tag": "CHINA - 7 DEC 2026",
     "headline": "TUNNEL TRUCK FIRE KILLS 22 IN FUJIAN, CHINA",
     "body": ("A TRUCK FIRE IN THE JIKENG TUNNEL IN FUJIAN KILLED 22 TO 26 "
              "PEOPLE, STATE MEDIA REPORTED."),
     "source": "SOURCE: CHINA STATE MEDIA", "art": "tunnel"},
    {"tag": "UKRAINE - 7 DEC 2026",
     "headline": "LOCAL CEASEFIRE TO RESTORE ZAPORIZHZHIA POWER",
     "body": ("A LOCAL CEASEFIRE BEGAN 5 DEC SO CREWS CAN RESTORE THE PLANT'S "
              "POWER, LOST SINCE 25 NOV."),
     "source": "SOURCE: KYIV INDEPENDENT", "art": "nuclear"},
    {"tag": "LEBANON - 7 DEC 2026",
     "headline": "LEBANON PRESIDENT URGES CALM AS PROTESTS BLOCK ROADS",
     "body": ("PRESIDENT URGED CALM ON 6 DEC AS PROTESTS BLOCKED BEIRUT "
              "ROADS; 80+ SECURITY STAFF HURT."),
     "source": "SOURCE: LEBANON REPORTS", "art": "lebanon"},
    {"tag": "DIPLOMACY - 7 DEC 2026",
     "headline": "TRUMP INVITES TINUBU AND RUTO TO MIAMI G20 SUMMIT",
     "body": ("TRUMP INVITED TINUBU AND RUTO TO THE MIAMI G20. PUTIN STAYS "
              "AWAY; LAVROV LEADS RUSSIA."),
     "source": "SOURCE: THISDAY / US REPORTS", "art": "g20"},
]


# ---------------------------------------------------------------- layout
def draw_card(x, y, w, h, card):
    fill(x, y, w, h, WHITE)
    rect(x, y, w, h, INK, 2)
    tx = x + 10
    tw = w - 10 - 96 - 8 - 10          # text width beside the picture
    draw_text(tx, y + 6, card["tag"], 2, RED, bold=True)
    yy = y + 6 + 15
    yy = para(tx, yy, card["headline"], tw, 2, INK, bold=True, lh=16)
    yy = para(tx, yy + 2, card["body"], tw, 2, INK, lh=15)
    draw_text(tx, yy + 2, card["source"], 2, GREY, bold=True)
    scene((x + w - 106, y + 8, 96, h - 16), card["art"])


def main():
    fill(0, 0, W, H, PAPER)
    rect(6, 6, W - 12, H - 12, INK, 3)

    # ---- masthead
    title = "THE WORLD TODAY"
    draw_text((W - text_w(title, 8)) // 2, 26, title, 8, INK, bold=True)
    hline(24, 92, W - 48, RED, 4)
    date = "MONDAY, 7 DECEMBER 2026"
    draw_text((W - text_w(date, 3)) // 2, 102, date, 3, RED, bold=True)
    sub = "WORLD NEWS - ONE PAGE - ONE DAY"
    draw_text((W - text_w(sub, 2)) // 2, 128, sub, 2, GREY)
    hline(24, 150, W - 48, INK, 3)

    # ---- lead story
    lx, ly = 24, 162
    lw = 640
    draw_text(lx, ly, LEAD["tag"], 2, RED, bold=True)
    yy = para(lx, ly + 22, LEAD["headline"], lw, 4, INK, bold=True, lh=32)
    yy = para(lx, yy + 6, LEAD["body"], lw, 2, INK, lh=18)
    draw_text(lx, yy + 6, LEAD["source"], 2, GREY, bold=True)
    scene((700, 162, 300, 210), LEAD["art"])
    draw_text(700, 378, "GAZA CITY, 6 DEC 2026.", 2, GREY)
    hline(24, 396, W - 48, INK, 2)

    # ---- section header
    sec = "THE WORLD IN BRIEF"
    draw_text((W - text_w(sec, 3)) // 2, 406, sec, 3, INK, bold=True)
    hline(24, 434, W - 48, RED, 3)

    # ---- grid: 2 columns x 4 rows
    cw, ch, gap = 480, 133, 16
    gx, gy = 24, 442
    for i, card in enumerate(CARDS):
        cx = gx + (i % 2) * (cw + gap)
        cy = gy + (i // 2) * (ch + 6)
        draw_card(cx, cy, cw, ch, card)

    # ---- footer
    foot = "ALL STORIES FROM MONDAY 7 DECEMBER 2026 - SOURCES NAMED ON EACH CARD"
    draw_text((W - text_w(foot, 2)) // 2, 1000, foot, 2, GREY)

    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not outdir:
        outdir = "/output" if os.path.isdir("/output") else "out"
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    size = write_png(path)
    print(f"wrote {path} {size} bytes 1024x1024")


if __name__ == "__main__":
    main()
