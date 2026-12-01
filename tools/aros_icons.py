#!/usr/bin/env python3
"""Icons of the native AROS packages, in AROS's own format.

  aros_icons.py DESTDIR

AROS's icon.library reads the classic Workbench icons of the package
badly (EdgeSnap found an Installer sent into an illegal access and an
Install script opened as a document), so the AROS archives carry PNG
icons with an "icOn" chunk, the format of workbench/libs/icon/
diskobjPNGio.c: a sequence of entries, a 32-bit big-endian attribute id
followed by a 32-bit value or a NUL-terminated string. The selected
image is a second PNG after the first one's IEND.

The pictures are the ones of the classic icons (NFSPrefs, the mountlist,
the Installer), decoded from their bitplanes with the Workbench 3.1
palette, colour 0 transparent, every line doubled: the classic icons are
drawn for pixels twice as tall as wide. The drawer and the documents,
which have no classic icon in the repository, are drawn here in the same
four colours.

Writes into DESTDIR:
  Install.info          IconX runs the Install Shell script
  NFSPrefs.info         the tool
  NFS0.info             the example mountlist (default tool C:Mount)
  Doc.info              documents (guide, readme), opened by MultiView
  Drawer.info           the package's drawer

No PIL: zlib and struct only, so the Makefile needs nothing else.

NG-nfs-handler -- LGPL-2.1
Copyright (C) 2026 VagaPPC (Benedetto Lorello)
"""
import os
import struct
import sys
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ATTR_STACKSIZE = 0x80001009
ATTR_DEFAULTTOOL = 0x8000100A
ATTR_TOOLTYPE = 0x8000100B
ATTR_TYPE = 0x8000100F
ATTR_DRAWERX, ATTR_DRAWERY = 0x80001003, 0x80001004
ATTR_DRAWERWIDTH, ATTR_DRAWERHEIGHT = 0x80001005, 0x80001006
WBDRAWER, WBTOOL, WBPROJECT = 2, 3, 4

# Workbench 3.1: grey, black, white, blue (MagicWB's next four for depth 3)
PAL = [(0xAA, 0xAA, 0xAA), (0x00, 0x00, 0x00), (0xFF, 0xFF, 0xFF), (0x66, 0x88, 0xBB),
       (0x99, 0x99, 0x99), (0xBB, 0xBB, 0xBB), (0xBB, 0xAA, 0x99), (0xFF, 0xAA, 0x99)]


# ----------------------------------------------------------- classic icons --

def _image(buf, off):
    """(pixels as rows of colour indexes, size in the file) of a struct Image"""
    w, h, depth = struct.unpack_from('>hhh', buf, off + 4)
    data = struct.unpack_from('>I', buf, off + 10)[0]
    words = (w + 15) >> 4
    plane = words * 2 * h
    rows = [[0] * w for _ in range(h)]
    if data:
        base = off + 20
        for p in range(depth):
            for y in range(h):
                line = buf[base + p * plane + y * words * 2:base + p * plane + (y + 1) * words * 2]
                for x in range(w):
                    if line[x >> 3] & (0x80 >> (x & 7)):
                        rows[y][x] |= 1 << p
    return rows, 20 + (plane * depth if data else 0)


def classic(path):
    """normal and selected image of a classic icon"""
    buf = open(path, 'rb').read()
    if struct.unpack_from('>HH', buf, 0) != (0xE310, 1):
        raise SystemExit('%s: not an Amiga icon' % path)
    flags = struct.unpack_from('>H', buf, 4 + 12)[0]
    gad, sel = struct.unpack_from('>II', buf, 4 + 18)
    drawer = struct.unpack_from('>I', buf, 66)[0]
    off = 78 + (56 if drawer else 0)
    normal, n = _image(buf, off)
    off += n
    selected = None
    if sel and (flags & 0x0002):
        selected, _ = _image(buf, off)
    if selected is None:                        # complement, as Workbench does
        selected = [[{0: 3, 3: 0}.get(c, c) for c in row] for row in normal]
    return normal, selected


# ------------------------------------------------------------ drawn icons --

def canvas(w, h):
    return [[0] * w for _ in range(h)]


def rect(img, x0, y0, x1, y1, c):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if 0 <= y < len(img) and 0 <= x < len(img[0]):
                img[y][x] = c


def frame(img, x0, y0, x1, y1, c):
    rect(img, x0, y0, x1, y0, c)
    rect(img, x0, y1, x1, y1, c)
    rect(img, x0, y0, x0, y1, c)
    rect(img, x1, y0, x1, y1, c)


def draw_doc():
    """a sheet with a folded corner and lines of text"""
    img = canvas(30, 24)
    rect(img, 4, 1, 25, 22, 2)
    frame(img, 4, 1, 25, 22, 1)
    rect(img, 21, 1, 25, 5, 0)
    for i in range(5):
        img[1 + i][21 + i] = 1
    rect(img, 21, 5, 25, 5, 1)
    rect(img, 21, 1, 21, 5, 1)
    for y in (8, 11, 14, 17):
        rect(img, 7, y, 22 - (y % 2) * 4, y, 3)
    return img


def draw_drawer():
    """a drawer, Workbench style, with the network cable of NFSPrefs"""
    img = canvas(44, 22)
    rect(img, 1, 3, 42, 20, 3)
    frame(img, 1, 3, 42, 20, 1)
    rect(img, 2, 4, 41, 4, 2)
    rect(img, 6, 8, 37, 16, 0)
    frame(img, 6, 8, 37, 16, 1)
    rect(img, 18, 11, 25, 13, 2)
    frame(img, 18, 11, 25, 13, 1)
    return img


# --------------------------------------------------------------------- PNG --

def png(rows, scale_y=2):
    h = len(rows) * scale_y
    w = len(rows[0])
    raw = bytearray()
    for row in rows:
        line = bytearray([0])
        for c in row:
            r, g, b = PAL[c % len(PAL)]
            line += bytes((r, g, b, 0 if c == 0 else 255))
        for _ in range(scale_y):
            raw += line
    return w, h, zlib.compress(bytes(raw), 9)


def _chunk(kind, data):
    return struct.pack('>I', len(data)) + kind + data + \
        struct.pack('>I', zlib.crc32(kind + data) & 0xffffffff)


def icon_png(rows, icon=None):
    w, h, idat = png(rows)
    out = b'\x89PNG\r\n\x1a\n' + _chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0))
    if icon is not None:
        out += _chunk(b'icOn', icon)
    return out + _chunk(b'IDAT', idat) + _chunk(b'IEND', b'')


def icon_chunk(kind, default_tool=None, tooltypes=(), stack=None, drawer=None):
    data = struct.pack('>II', ATTR_TYPE, kind)
    if stack:
        data += struct.pack('>II', ATTR_STACKSIZE, stack)
    if default_tool:
        data += struct.pack('>I', ATTR_DEFAULTTOOL) + default_tool.encode('ascii') + b'\0'
    for t in tooltypes:
        data += struct.pack('>I', ATTR_TOOLTYPE) + t.encode('ascii') + b'\0'
    if drawer:
        x, y, w, h = drawer
        data += struct.pack('>IIIIIIII', ATTR_DRAWERX, x, ATTR_DRAWERY, y,
                            ATTR_DRAWERWIDTH, w, ATTR_DRAWERHEIGHT, h)
    return data


def write(dest, name, normal, selected, icon):
    with open(os.path.join(dest, name), 'wb') as f:
        f.write(icon_png(normal, icon) + icon_png(selected))


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 1
    dest = argv[1]
    os.makedirs(dest, exist_ok=True)
    n, s = classic(os.path.join(ROOT, 'dist/Install-NG-nfs-handler.info'))
    # IconX runs Install in the package's drawer; its window shows any
    # message for a few seconds and then closes
    write(dest, 'Install.info', n, s,
          icon_chunk(WBPROJECT, 'C:IconX',
                     ('STACK=65536', 'WINDOW=CON:0/50//160/NG-nfs-handler/AUTO/CLOSE', 'WAIT=5')))
    n, s = classic(os.path.join(ROOT, 'src/prefs/NFSPrefs.info'))
    write(dest, 'NFSPrefs.info', n, s, icon_chunk(WBTOOL, stack=65536))
    n, s = classic(os.path.join(ROOT, 'src/prefs/mountlist.info'))
    write(dest, 'NFS0.info', n, s,
          icon_chunk(WBPROJECT, 'C:Mount', stack=16384))
    def swap23(img):                            # selected: white and blue swapped
        return [[{2: 3, 3: 2}.get(c, c) for c in r] for r in img]
    d = draw_doc()
    write(dest, 'Doc.info', d, swap23(d), icon_chunk(WBPROJECT, 'SYS:Utilities/MultiView'))
    d = draw_drawer()
    write(dest, 'Drawer.info', d, swap23(d), icon_chunk(WBDRAWER, drawer=(60, 40, 420, 260)))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
