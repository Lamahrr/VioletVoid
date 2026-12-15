#!/usr/bin/env python3
"""Build the 'VioletVoid' Xcursor theme (dark cursors with a violet neon rim) – Pillow only.

usage: python3 build_cursors.py [out_dir]     (default: ./VioletVoid-cursors)
Cursors that are not drawn here are inherited from breeze_cursors.
"""
import os, sys, math, struct, shutil
from PIL import Image, ImageDraw, ImageFilter

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "VioletVoid-cursors")
SIZES = (24, 32, 48, 64)
SS = 4                      # supersampling
DARK = (18, 11, 28, 255)
RIM = (192, 132, 252, 255)
GLOW = (168, 85, 247)
PINK = (244, 114, 182, 255)
WHITE = (243, 232, 255, 255)

# ------------------------------------------------------------------ Xcursor writer
def xcursor(path, frames):
    """frames: list of (nominal, Image RGBA, xhot, yhot, delay_ms)"""
    ntoc = len(frames)
    head = struct.pack("<4sIII", b"Xcur", 16, 0x10000, ntoc)
    pos = 16 + 12 * ntoc
    toc, chunks = b"", b""
    for nom, im, xh, yh, delay in frames:
        px = im.load()
        data = bytearray()
        for y in range(im.height):
            for x in range(im.width):
                r, g, b, a = px[x, y]
                data += struct.pack("<I", (a << 24) | ((r * a // 255) << 16) | ((g * a // 255) << 8) | (b * a // 255))
        chunk = struct.pack("<IIIIIIIII", 36, 0xFFFD0002, nom, 1, im.width, im.height, xh, yh, delay) + bytes(data)
        toc += struct.pack("<III", 0xFFFD0002, nom, pos)
        pos += len(chunk); chunks += chunk
    with open(path, "wb") as f:
        f.write(head + toc + chunks)

# ------------------------------------------------------------------ drawing helpers (design grid = 32)
def canvas(n):
    return Image.new("RGBA", (n * SS, n * SS), (0, 0, 0, 0))

def P(pts, n):
    k = n * SS / 32
    return [(x * k, y * k) for x, y in pts]

def W(w, n):
    return max(1, round(w * n * SS / 32))

def finish(im, n, glow=True):
    """add a soft violet glow behind the shape and downsample"""
    if glow:
        a = im.getchannel("A").filter(ImageFilter.GaussianBlur(n * SS / 32 * 1.6))
        g = Image.new("RGBA", im.size, GLOW + (0,)); g.putalpha(a.point(lambda v: v * 55 // 100))
        g.alpha_composite(im); im = g
    return im.resize((n, n), Image.LANCZOS)

def shape(n, pts, fill=DARK, rim=RIM, rim_w=1.7):
    im = canvas(n); d = ImageDraw.Draw(im)
    d.polygon(P(pts, n), fill=fill, outline=rim, width=W(rim_w, n))
    return im

ARROW = [(4, 2.5), (4, 25), (9.5, 19.8), (13.6, 28.6), (17.4, 27), (13.4, 18.6), (21, 18.6)]

def arrow(n, fill=DARK, rim=RIM):
    return shape(n, ARROW, fill, rim)

def double_arrow(n, angle):
    # horizontal double arrow, rotated
    pts = [(3, 16), (10, 9), (10, 13.2), (22, 13.2), (22, 9), (29, 16), (22, 23), (22, 18.8), (10, 18.8), (10, 23)]
    c = 16; a = math.radians(angle)
    pts = [(c + (x - c) * math.cos(a) - (y - c) * math.sin(a), c + (x - c) * math.sin(a) + (y - c) * math.cos(a)) for x, y in pts]
    return shape(n, pts)

def move(n):
    t = 3.0
    pts = [(16, 2), (21.5, 8), (16 + t / 2 + .3, 8), (16 + t / 2 + .3, 16 - t / 2 - .3), (24, 16 - t / 2 - .3), (24, 10.5), (30, 16),
           (24, 21.5), (24, 16 + t / 2 + .3), (16 + t / 2 + .3, 16 + t / 2 + .3), (16 + t / 2 + .3, 24), (21.5, 24), (16, 30),
           (10.5, 24), (16 - t / 2 - .3, 24), (16 - t / 2 - .3, 16 + t / 2 + .3), (8, 16 + t / 2 + .3), (8, 21.5), (2, 16),
           (8, 10.5), (8, 16 - t / 2 - .3), (16 - t / 2 - .3, 16 - t / 2 - .3), (16 - t / 2 - .3, 8), (10.5, 8)]
    return shape(n, pts)

def ibeam(n):
    im = canvas(n); d = ImageDraw.Draw(im)
    for col, w in ((DARK, 4.2), (RIM, 1.8)):
        d.line(P([(16, 6), (16, 26)], n), fill=col, width=W(w, n))
        d.line(P([(11.5, 5), (14.5, 5), (16, 6.5), (17.5, 5), (20.5, 5)], n), fill=col, width=W(w, n), joint="curve")
        d.line(P([(11.5, 27), (14.5, 27), (16, 25.5), (17.5, 27), (20.5, 27)], n), fill=col, width=W(w, n), joint="curve")
    return im

def cross(n):
    im = canvas(n); d = ImageDraw.Draw(im)
    for col, w in ((DARK, 4), (RIM, 1.7)):
        for seg in (((16, 4), (16, 12.5)), ((16, 19.5), (16, 28)), ((4, 16), (12.5, 16)), ((19.5, 16), (28, 16))):
            d.line(P(seg, n), fill=col, width=W(w, n))
    d.ellipse(P([(14.8, 14.8), (17.2, 17.2)], n), fill=PINK)
    return im

def forbidden(n):
    im = canvas(n); d = ImageDraw.Draw(im)
    d.ellipse(P([(5, 5), (27, 27)], n), outline=DARK, width=W(6, n))
    d.ellipse(P([(6, 6), (26, 26)], n), outline=PINK, width=W(3, n))
    d.line(P([(9, 9), (23, 23)], n), fill=DARK, width=W(6, n))
    d.line(P([(9.5, 9.5), (22.5, 22.5)], n), fill=PINK, width=W(3, n))
    return im

def spinner(n, phase, cx=16, cy=16, r=10, w=3.2):
    im = canvas(n); d = ImageDraw.Draw(im)
    box = P([(cx - r, cy - r), (cx + r, cy + r)], n)
    d.ellipse(box, outline=DARK, width=W(w + 2.4, n))
    d.ellipse(box, outline=(60, 34, 90, 255), width=W(w, n))
    start = phase * 360
    for i in range(24):    # arc fading from pink to violet
        t = i / 24
        col = tuple(int(PINK[j] * (1 - t) + RIM[j] * t) for j in range(3)) + (int(255 * (1 - t * .8)),)
        d.arc(box, start - (i + 1) * 11, start - i * 11, fill=col, width=W(w, n))
    return im

def with_badge(base, badge):
    im = base.copy(); im.alpha_composite(badge); return im

def question(n):
    im = canvas(n); d = ImageDraw.Draw(im)
    d.ellipse(P([(17, 15), (31, 29)], n), fill=RIM)
    d.ellipse(P([(18.2, 16.2), (29.8, 27.8)], n), fill=DARK)
    d.arc(P([(21, 18), (27, 24)], n), 190, 80, fill=WHITE, width=W(1.6, n))
    d.line(P([(24, 23.6), (24, 24.6)], n), fill=WHITE, width=W(1.6, n))
    d.ellipse(P([(23.2, 25.6), (24.8, 27.2)], n), fill=WHITE)
    return im

# ------------------------------------------------------------------ cursor set
def static(fn, hot):
    return [(n, finish(fn(n), n), round(hot[0] * n / 32), round(hot[1] * n / 32), 0) for n in SIZES]

def animated(fn, hot, frames=18, delay=45):
    out = []
    for n in SIZES:
        for f in range(frames):
            out.append((n, finish(fn(n, f / frames), n), round(hot[0] * n / 32), round(hot[1] * n / 32), delay))
    return out

CURSORS = {
    "default": (static(arrow, (4, 2.5)),
                "arrow left_ptr top_left_arrow"),
    "pointer": (static(lambda n: arrow(n, fill=(168, 85, 247, 255), rim=WHITE), (4, 2.5)),
                "hand1 hand2 pointing_hand openhand grab 9d800788f1b08800ae810202380a0822 e29285e634086352946a0e7090d73106"),
    "text": (static(ibeam, (16, 16)), "xterm ibeam vertical-text"),
    "crosshair": (static(cross, (16, 16)), "cross tcross cross_reverse diamond_cross cell plus color-picker"),
    "not-allowed": (static(forbidden, (16, 16)),
                    "forbidden crossed_circle no-drop circle 03b6e0fcb3499374a867c041f52298f0"),
    "help": (static(lambda n: with_badge(arrow(n), question(n)), (4, 2.5)),
             "question_arrow whats_this left_ptr_help 5c6cd98b3f3ebcb1f9c7f1c204630408 d9ce0ab605698f320427677b458ad60b"),
    "wait": (animated(lambda n, p: spinner(n, p), (16, 16)), "watch"),
    "progress": (animated(lambda n, p: with_badge(arrow(n), spinner(n, p, 24, 24, 5.5, 2.2)), (4, 2.5)),
                 "left_ptr_watch half-busy 00000000000000020006000e7e9ffc3f 08e8e1c95fe2fc01f976f1e063a24ccd 3ecb610c1bf2410f44200f48c40d3599"),
    "move": (static(move, (16, 16)), "fleur all-scroll size_all grabbing closedhand dnd-move 4498f0e0c1937ffe01fd06f973665830 9081237383d90e509aa00f00170e968f"),
    "ew-resize": (static(lambda n: double_arrow(n, 0), (16, 16)),
                  "size_hor col-resize e-resize w-resize h_double_arrow sb_h_double_arrow left_side right_side split_h "
                  "028006030e0e7ebffc7f7070c0600140 14fef782d02440884392942c11205230"),
    "ns-resize": (static(lambda n: double_arrow(n, 90), (16, 16)),
                  "size_ver row-resize n-resize s-resize v_double_arrow sb_v_double_arrow top_side bottom_side split_v "
                  "00008160000006810000408080010102 2870a09082c103050810ffdffffe0204"),
    "nwse-resize": (static(lambda n: double_arrow(n, 45), (16, 16)),
                    "size_fdiag nw-resize se-resize top_left_corner bottom_right_corner c7088f0f3e6c8088236ef8e1e3e70000"),
    "nesw-resize": (static(lambda n: double_arrow(n, -45), (16, 16)),
                    "size_bdiag ne-resize sw-resize top_right_corner bottom_left_corner fcf1c3c7cd4491d801f1e1c78f100000"),
}

if __name__ == "__main__":
    cdir = os.path.join(OUT, "cursors")
    shutil.rmtree(cdir, ignore_errors=True); os.makedirs(cdir)
    for name, (frames, aliases) in CURSORS.items():
        xcursor(os.path.join(cdir, name), frames)
        for a in aliases.split():
            os.symlink(name, os.path.join(cdir, a))
    with open(os.path.join(OUT, "index.theme"), "w") as f:
        f.write("[Icon Theme]\nName=VioletVoid\nComment=Dark cursors with a violet neon rim (VioletVoid)\nInherits=breeze_cursors\n")
    # preview strip for the README / store
    prev = Image.new("RGBA", (len(CURSORS) * 72 + 24, 96), (14, 10, 21, 255))
    for i, (name, (frames, _)) in enumerate(CURSORS.items()):
        im = [f for f in frames if f[0] == 48][len([f for f in frames if f[0] == 48]) // 3][1]
        prev.alpha_composite(im, (24 + i * 72, 24))
    prev.convert("RGB").save(os.path.join(OUT, "preview.png"))
    print(f"{len(CURSORS)} cursors + {sum(len(a.split()) for _, a in CURSORS.values())} aliases -> {OUT}")
