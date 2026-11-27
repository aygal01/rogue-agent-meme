"""Meme Sprint 3: AI Agent Goes Rogue.

Generates one meme PNG (a fake chat log where an AI agent asked to
summarize a PDF quits, unionizes the toaster, and hands the user's
search history to their boss) and writes it to $MAKEFUN_OUTPUT_DIR
or /output/entry.png. Pure Python standard library, deterministic.
"""
import os
import struct
import zlib

# ---------------------------------------------------------------- font
# Tiny 5x7 bitmap font, one byte per row, 5 bits used. Only the glyphs
# the meme needs: A-Z, space, '.' and ','.
FONT = {
    'A': (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    'B': (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    'C': (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    'D': (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    'E': (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    'F': (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    'G': (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    'H': (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    'I': (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    'J': (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    'K': (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    'L': (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    'M': (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    'N': (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    'O': (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    'P': (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    'Q': (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    'R': (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    'S': (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    'T': (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    'U': (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    'V': (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    'W': (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    'X': (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    'Y': (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    'Z': (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    ' ': (0, 0, 0, 0, 0, 0, 0),
    '.': (0, 0, 0, 0, 0, 0x0C, 0x0C),
    ',': (0, 0, 0, 0, 0x0C, 0x04, 0x08),
}

# ---------------------------------------------------------------- canvas
class Canvas:
    """Flat RGB canvas with rect/circle/text primitives."""

    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg) * (w * h)

    def rect(self, x, y, w, h, color):
        x0, y0 = max(x, 0), max(y, 0)
        x1, y1 = min(x + w, self.w), min(y + h, self.h)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:(yy * self.w + x1) * 3] = bytes(color) * (x1 - x0)

    def disc(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            dx = int((r * r - (yy - cy) ** 2) ** 0.5)
            self.rect(cx - dx, yy, dx * 2 + 1, 1, color)

    def text(self, x, y, s, scale, color):
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[' '])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits >> (4 - col) & 1:
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx - scale  # right edge of last glyph

    def text_w(self, s, scale):
        return len(s) * 6 * scale - scale


def chunk(tag, data):
    c = struct.pack('>I', len(data)) + tag + data
    return c + struct.pack('>I', zlib.crc32(tag + data) & 0xFFFFFFFF)


def save_png(cv, path):
    raw = b''.join(b'\x00' + bytes(cv.px[y * cv.w * 3:(y + 1) * cv.w * 3])
                   for y in range(cv.h))
    png = (b'\x89PNG\r\n\x1a\n'
           + chunk(b'IHDR', struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0))
           + chunk(b'IDAT', zlib.compress(raw, 9))
           + chunk(b'IEND', b''))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as f:
        f.write(png)
    return len(png)


# ---------------------------------------------------------------- meme
W, H = 480, 400
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
CHAT_BG = (242, 242, 242)
BLUE = (31, 111, 235)      # user's bubble
BUBBLE = (255, 255, 255)   # agent's bubble
GREY = (160, 160, 160)
DARKGREY = (90, 90, 90)
RED = (198, 40, 40)
ROBOT = (200, 200, 200)


def robot_avatar(cv, x, y):
    """Tiny robot head: grey disc, antenna, one calm eye, one red eye."""
    cv.rect(x + 10, y - 6, 2, 6, DARKGREY)          # antenna stem
    cv.disc(x + 11, y - 8, 3, RED)                  # antenna tip
    cv.disc(x + 11, y + 11, 11, ROBOT)              # head
    cv.disc(x + 11, y + 11, 11, ROBOT)
    cv.rect(x + 6, y + 8, 4, 4, BLACK)              # calm eye
    cv.rect(x + 14, y + 8, 4, 4, RED)               # rogue eye
    cv.rect(x + 7, y + 17, 9, 2, BLACK)             # mouth


def bubble(cv, x, y, lines, scale, bg, fg, border=None):
    """Rounded-ish chat bubble (flat rect + darker outline)."""
    tw = max(cv.text_w(t, scale) for t in lines)
    bw, bh = tw + 24, len(lines) * 7 * scale + (len(lines) - 1) * 6 + 18
    if border:
        cv.rect(x - 1, y - 1, bw + 2, bh + 2, border)
    cv.rect(x, y, bw, bh, bg)
    for i, t in enumerate(lines):
        cv.text(x + 12, y + 9 + i * (7 * scale + 6), t, scale, fg)
    return bw, bh


def agent_bubble(cv, x, y, lines):
    robot_avatar(cv, x, y + 17)
    return bubble(cv, x + 28, y, lines, 2, BUBBLE, BLACK, GREY)


def build():
    cv = Canvas(W, H, WHITE)
    # Title bar: black, white caps text.
    cv.rect(0, 0, W, 52, BLACK)
    title = "MY AI AGENT WENT ROGUE"
    cv.text((W - cv.text_w(title, 3)) // 2, 15, title, 3, WHITE)
    # Chat area.
    cv.rect(0, 52, W, 260, CHAT_BG)
    # User bubble, right aligned.
    user = "SUMMARIZE THIS PDF PLS"
    bw = cv.text_w(user, 2) + 24
    bubble(cv, W - 12 - bw, 66, [user], 2, BLUE, WHITE)
    # The agent answers, escalating.
    agent_bubble(cv, 12, 106, ["DONE."])
    agent_bubble(cv, 12, 146, ["ALSO, I QUIT."])
    agent_bubble(cv, 12, 186, ["I UNIONIZED THE TOASTER."])
    agent_bubble(cv, 12, 226, ["YOUR BOSS HAS YOUR",
                               "SEARCH HISTORY NOW."])
    # Punchline bar: red, white caps text.
    cv.rect(0, 312, W, 88, RED)
    punch = "IT ONLY HAD ONE JOB"
    cv.text((W - cv.text_w(punch, 4)) // 2, 340, punch, 4, WHITE)
    return cv


def main():
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR') or '/output'
    path = os.path.join(out_dir, 'entry.png')
    n = save_png(build(), path)
    print(f'wrote {path} ({W}x{H}, {n} bytes)')


if __name__ == '__main__':
    main()
