# News Image 3 December 2026 - variant B (technology / science).
# A self-contained Python 3.13 stdlib program: it draws the day's news
# infographic pixel by pixel (own 5x7 bitmap font, own PNG encoder) and
# writes it to /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).
# No network, no randomness, no time: two runs write identical bytes.
#
# The story: on 3 December 2026 eight tech giants (Amazon, Anthropic,
# Apple, Cloudflare, Google, Microsoft, OpenAI, Oracle) issued a joint
# statement urging organisations to move to NIST post-quantum
# cryptography "as soon as possible", after the NSA warned that AI
# discoveries pose "a significant threat" to encryption. Bitcoin fell
# about 5% to ~$56,600 the same day. Also that day: the $1m Riemann
# hypothesis prize was in question after an AI-aided proof claim, and
# researchers published the first 4D "nanovideos" of nanoparticles in
# liquid in Nature.

import hashlib
import os
import struct
import zlib

W, H = 1024, 1024

# ---- palette ----
NAVY_TOP = (10, 17, 40)
NAVY_BOT = (22, 41, 77)
PANEL = (16, 28, 58)
PANEL_LINE = (56, 120, 190)
GOLD = (232, 184, 64)
GOLD_DIM = (180, 140, 44)
CYAN = (86, 205, 235)
CYAN_DIM = (52, 130, 160)
WHITE = (245, 247, 250)
GREY = (178, 190, 208)
RED = (235, 92, 92)
GREEN = (96, 210, 140)

# ---- 5x7 bitmap font: each glyph is 7 rows of 5 bits ----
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
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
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
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "<": ("00001", "00010", "00100", "01000", "00100", "00010", "00001"),
    ">": ("10000", "01000", "00100", "00010", "00100", "01000", "10000"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
}

# ---- canvas ----
buf = bytearray(W * H * 3)


def px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = color


def fill_rect(x0, y0, x1, y1, color):
    x0 = max(0, x0); y0 = max(0, y0); x1 = min(W, x1); y1 = min(H, y1)
    for y in range(y0, y1):
        base = (y * W + x0) * 3
        for x in range(x0, x1):
            i = base + (x - x0) * 3
            buf[i], buf[i + 1], buf[i + 2] = color


def hline(x0, x1, y, color, thick=1):
    for t in range(thick):
        for x in range(x0, x1):
            px(x, y + t, color)


def vline(x, y0, y1, color, thick=1):
    for t in range(thick):
        for y in range(y0, y1):
            px(x + t, y, color)


def fill_circle(cx, cy, r, color):
    for dy in range(-r, r + 1):
        dx = int((r * r - dy * dy) ** 0.5)
        for x in range(cx - dx, cx + dx + 1):
            px(x, cy + dy, color)


def ring(cx, cy, r, color, thick=3):
    for dy in range(-r - thick, r + thick + 1):
        for dx in range(-r - thick, r + thick + 1):
            d = (dx * dx + dy * dy) ** 0.5
            if r - thick <= d <= r:
                px(cx + dx, cy + dy, color)


def draw_line(x0, y0, x1, y1, color, thick=1):
    dx = abs(x1 - x0); dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1; sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        for t in range(-(thick // 2), thick // 2 + 1):
            px(x0 + t, y0, color); px(x0, y0 + t, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy; x0 += sx
        if e2 <= dx:
            err += dx; y0 += sy


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(x, y, s, scale, color):
    for ci, ch in enumerate(s):
        glyph = FONT.get(ch.upper(), FONT["?"])
        ox = x + ci * 6 * scale
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "1":
                    fill_rect(ox + col * scale, y + row * scale,
                              ox + (col + 1) * scale, y + (row + 1) * scale, color)


def draw_text_center(cx, y, s, scale, color):
    draw_text(cx - text_width(s, scale) // 2, y, s, scale, color)


def wrap_lines(s, scale, max_width):
    words = s.split(" ")
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if text_width(trial, scale) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_block_center(cx, y, s, scale, color, max_width, line_gap=6):
    lines = wrap_lines(s, scale, max_width)
    for i, line in enumerate(lines):
        draw_text_center(cx, y + i * (7 * scale + line_gap), line, scale, color)
    return y + len(lines) * (7 * scale + line_gap)


def panel(x0, y0, x1, y1, border, fill=PANEL):
    fill_rect(x0, y0, x1, y1, fill)
    hline(x0, x1, y0, border, 2); hline(x0, x1, y1 - 2, border, 2)
    vline(x0, y0, y1, border, 2); vline(x1 - 2, y0, y1, border, 2)

# ---- background: vertical navy gradient ----
for _y in range(H):
    t = _y / (H - 1)
    c = tuple(int(NAVY_TOP[i] + (NAVY_BOT[i] - NAVY_TOP[i]) * t) for i in range(3))
    hline(0, W, _y, c)

# ---- header ----
hline(0, W, 10, GOLD, 4)
draw_text_center(W // 2, 30, "THE WORLD IN ONE PICTURE", 3, GOLD)
draw_text_center(W // 2, 66, "THURSDAY 3 DECEMBER 2026", 6, WHITE)
hline(48, W - 48, 128, GOLD_DIM, 2)

# ---- headline ----
draw_block_center(W // 2, 152, "EIGHT TECH GIANTS URGE SWITCH TO QUANTUM-PROOF ENCRYPTION NOW",
                  4, WHITE, 940, line_gap=10)

# ---- middle zone: padlock illustration (left) + signatory chips (right) ----
# Orbiting qubit dots around the lock
LOCK_CX, LOCK_CY = 250, 470
ring(LOCK_CX, LOCK_CY, 128, CYAN_DIM, 2)
for ang, r, col in ((35, 128, CYAN), (140, 128, GOLD), (230, 128, CYAN), (310, 128, GOLD)):
    import math
    _a = math.radians(ang)
    fill_circle(int(LOCK_CX + r * math.cos(_a)), int(LOCK_CY + r * math.sin(_a)), 9, col)
    fill_circle(int(LOCK_CX + r * math.cos(_a)), int(LOCK_CY + r * math.sin(_a)), 4, WHITE)
# Shackle
ring(LOCK_CX, LOCK_CY - 58, 52, CYAN, 14)
fill_rect(LOCK_CX - 66, LOCK_CY - 58, LOCK_CX - 38, LOCK_CY - 6, CYAN)
fill_rect(LOCK_CX + 38, LOCK_CY - 58, LOCK_CX + 66, LOCK_CY - 6, CYAN)
# Lock body (gold) with keyhole
fill_rect(LOCK_CX - 88, LOCK_CY - 8, LOCK_CX + 88, LOCK_CY + 96, GOLD)
fill_rect(LOCK_CX - 88, LOCK_CY - 8, LOCK_CX + 88, LOCK_CY + 12, (240, 205, 110))
fill_circle(LOCK_CX, LOCK_CY + 26, 18, PANEL)
fill_rect(LOCK_CX - 8, LOCK_CY + 34, LOCK_CX + 8, LOCK_CY + 74, PANEL)
draw_text_center(LOCK_CX, LOCK_CY + 118, "THE LOCK MUST CHANGE", 2, GREY)

# Signatory chips: the eight companies
COMPANIES = ["AMAZON", "ANTHROPIC", "APPLE", "CLOUDFLARE",
             "GOOGLE", "MICROSOFT", "OPENAI", "ORACLE"]
draw_text(536, 318, "SIGNED BY 8 TECH GIANTS", 3, GOLD)
for _i, _name in enumerate(COMPANIES):
    _col = _i % 2; _row = _i // 2
    _x0 = 536 + _col * 232; _y0 = 352 + _row * 62
    panel(_x0, _y0, _x0 + 216, _y0 + 50, PANEL_LINE)
    draw_text_center(_x0 + 108, _y0 + 14, _name, 3, WHITE)
draw_text(536, 612, "JOINT STATEMENT, 3 DECEMBER 2026", 2, GREY)

# ---- NSA warning panel ----
panel(48, 648, 976, 762, GOLD)
draw_text(72, 664, "NSA WARNING", 3, GOLD)
draw_block_center(W // 2, 700, "AI DISCOVERIES POSE \"A SIGNIFICANT THREAT\" TO ENCRYPTION - MOVE \"AS SOON AS POSSIBLE\"",
                  3, WHITE, 880, line_gap=8)

# ---- Bitcoin strip ----
panel(48, 778, 512, 848, RED)
draw_text(72, 796, "BITCOIN -5% IN 24 HOURS", 3, RED)
panel(528, 778, 976, 848, PANEL_LINE)
draw_text(552, 796, "DOWN TO ABOUT $56,600", 3, WHITE)

# ---- also today: two secondary stories ----
draw_text(48, 872, "ALSO ON 3 DECEMBER", 3, GOLD)
panel(48, 900, 500, 972, PANEL_LINE)
draw_text(64, 912, "MATH", 2, CYAN)
draw_block_center(274, 934, "$1M RIEMANN PRIZE IN QUESTION AFTER AI-AIDED PROOF CLAIM", 2, WHITE, 420, line_gap=4)
panel(524, 900, 976, 972, PANEL_LINE)
draw_text(540, 912, "SCIENCE", 2, CYAN)
draw_block_center(750, 934, "FIRST 4D 'NANOVIDEOS' OF PARTICLES IN LIQUID - NATURE", 2, WHITE, 420, line_gap=4)

# ---- footer ----
hline(48, W - 48, 992, GOLD_DIM, 2)
draw_text_center(W // 2, 1002, "3 DECEMBER 2026  -  WORLD NEWS IN ONE IMAGE", 2, GREY)


# ---- PNG encoder (stdlib zlib) ----
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    return out + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)


def encode_png():
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += buf[y * W * 3:(y + 1) * W * 3]
    idat = zlib.compress(bytes(raw), 9)
    return (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr)
            + _chunk(b"IDAT", idat) + _chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = encode_png()
    # Deterministic output: identical bytes on every run, so the digest
    # lets a reviewer confirm two runs produced the same image.
    digest = hashlib.sha256(data).hexdigest()[:16]
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)
    print(f"wrote entry.png: {len(data)} bytes, {W}x{H}, sha256:{digest}")


if __name__ == "__main__":
    main()
