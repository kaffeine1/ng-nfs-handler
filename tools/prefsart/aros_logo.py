#!/usr/bin/env python3
"""Genera src/prefs/aros_art.h: il logo di kaffeine per la finestra About
della versione AROS nativa di NFSPrefs.

  python3 tools/prefsart/aros_logo.py tools/prefsart/kaffeine.png > src/prefs/aros_art.h

Dal PNG (con canale alfa) un Bodychunk a 16 grigi, non compresso: il
colore 0 e' trasparente (le parti trasparenti del PNG), gli altri 15 sono
grigi dal piu' scuro al piu' chiaro del logo. Zune (classe Bodychunk)
adatta i colori allo schermo. Serve Pillow; il file generato e' nel
repository.
"""
import sys

from PIL import Image

HEIGHT = 178                    # come il logo VagaPPC della versione Amiga
DEPTH = 4
BG = 0xaa                       # i bordi semitrasparenti sfumano su questo grigio


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 1
    im = Image.open(argv[1]).convert("RGBA")
    im = im.crop(im.getchannel("A").point(lambda a: 255 if a > 12 else 0).getbbox())
    w = max(1, round(im.width * HEIGHT / im.height))
    im = im.resize((w, HEIGHT), Image.LANCZOS)
    alpha = im.getchannel("A")
    bg = Image.new("RGBA", im.size, (BG, BG, BG, 255))
    grey = Image.alpha_composite(bg, im).convert("L")

    opaque = [(x, y) for y in range(HEIGHT) for x in range(w) if alpha.getpixel((x, y)) >= 100]
    lo = min(grey.getpixel(p) for p in opaque)
    hi = max(grey.getpixel(p) for p in opaque)
    levels = (1 << DEPTH) - 1
    cols = [(BG, BG, BG)]
    for i in range(levels):
        v = lo + (hi - lo) * i // (levels - 1)
        cols.append((v, v, v))

    px = [[0] * w for _ in range(HEIGHT)]
    for x, y in opaque:
        v = grey.getpixel((x, y))
        px[y][x] = 1 + (round((v - lo) * (levels - 1) / (hi - lo)) if hi > lo else 0)

    bpr = ((w + 15) // 16) * 2
    body = bytearray()
    for row in px:
        for p in range(DEPTH):
            line = bytearray(bpr)
            for x, v in enumerate(row):
                if v >> p & 1:
                    line[x >> 3] |= 0x80 >> (x & 7)
            body += line

    print("/* Generato da tools/prefsart/aros_logo.py: non modificare a mano */")
    print("#define KLOGO_W %d\n#define KLOGO_H %d\n#define KLOGO_DEPTH %d" % (w, HEIGHT, DEPTH))
    print("static const ULONG klogo_colors[%d] = {" % (len(cols) * 3))
    for r, g, b in cols:
        print("    0x%08x,0x%08x,0x%08x," % (r * 0x01010101, g * 0x01010101, b * 0x01010101))
    print("};")
    print("static const UBYTE klogo_body[%d] = {" % len(body))
    for j in range(0, len(body), 16):
        print("    " + ",".join("0x%02x" % b for b in body[j:j + 16]) + ",")
    print("};")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
