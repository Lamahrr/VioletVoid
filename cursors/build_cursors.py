#!/usr/bin/env python3
"""Build the 'VioletVoid' Xcursor theme – solid violet-gradient cursors with rounded corners,
a dark rim (visible on light and dark backgrounds) and a soft shadow. Pillow only.

usage: python3 build_cursors.py [out_dir]     (default: ./VioletVoid-cursors)
Only cursor names that really mean the drawn shape are provided; everything else is
inherited from breeze_cursors, so no app ever gets a surprising cursor.
"""
import os, sys, math, struct, shutil
from PIL import Image, ImageDraw, ImageFilter, ImageChops

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "VioletVoid-cursors")
SIZES = (24, 32, 48, 64)
SS = 8                                   # supersampling
TOP, BOTTOM = (226, 196, 255), (139, 52, 230)   # fill gradient
RIM = (20, 11, 31)
PINK_TOP, PINK_BOTTOM = (251, 182, 222), (219, 39, 119)

# ------------------------------------------------------------------ Xcursor writer
def xcursor(path, frames):
    """frames: list of (nominal, Image RGBA, xhot, yhot, delay_ms)"""
    head = struct.pack("<4sIII", b"Xcur", 16, 0x10000, len(frames))
    pos = 16 + 12 * len(frames)
    toc, chunks = b"", b""
    for nom, im, xh, yh, delay in frames:
        px = im.convert("RGBA").tobytes()
        data = struct.pack(f"<{len(px) // 4}I", *[(px[i + 3] << 24) | ((px[i] * px[i + 3] // 255) << 16)
                                                   | ((px[i + 1] * px[i + 3] // 255) << 8) | (px[i + 2] * px[i + 3] // 255)
                                                   for i in range(0, len(px), 4)])
        chunk = struct.pack("<IIIIIIIII", 36, 0xFFFD0002, nom, 1, im.width, im.height, xh, yh, delay) + data
        toc += struct.pack("<III", 0xFFFD0002, nom, pos)
        pos += len(chunk); chunks += chunk
    with open(path, "wb") as f:
        f.write(head + toc + chunks)

# ------------------------------------------------------------------ drawing (design grid = 32 units)
class Pen:
    def __init__(self, n):
        self.n, self.k = n, n * SS / 32
        self.m = Image.new("L", (n * SS, n * SS), 0)
        self.d = ImageDraw.Draw(self.m)
    def p(self, pts): return [(x * self.k, y * self.k) for x, y in pts]
    def u(self, v): return v * self.k
    def poly(self, pts, v=255): self.d.polygon(self.p(pts), fill=v)
    def rrect(self, x0, y0, x1, y1, r, v=255): self.d.rounded_rectangle(self.p([(x0, y0), (x1, y1)]), radius=self.u(r), fill=v)
    def line(self, pts, w, v=255):
        self.d.line(self.p(pts), fill=v, width=max(1, round(self.u(w))), joint="curve")
        for x, y in (pts[0], pts[-1]):      # round caps
            self.d.ellipse(self.p([(x - w / 2, y - w / 2), (x + w / 2, y + w / 2)]), fill=v)
    def ring(self, cx, cy, r, w, v=255):
        self.d.ellipse(self.p([(cx - r, cy - r), (cx + r, cy + r)]), outline=v, width=max(1, round(self.u(w))))

def soften(mask, k, r):
    """round the corners of a mask: blur + threshold"""
    return mask.filter(ImageFilter.GaussianBlur(k * r)).point(lambda v: 255 if v > 127 else 0)

def grow(mask, k, r):
    return mask.filter(ImageFilter.GaussianBlur(k * r)).point(lambda v: 255 if v > 10 else 0)

def gradient(size, top, bottom):
    g = Image.new("RGB", (1, 256))
    for y in range(256):
        t = y / 255; g.putpixel((0, y), tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3)))
    return g.resize(size, Image.BILINEAR)

def render(pen, colors=(TOP, BOTTOM), round_r=0.5, rim_w=1.25, extra=None):
    """mask in pen -> finished cursor image (n x n)"""
    k = pen.k
    body = soften(pen.m, k, round_r)
    rim = grow(body, k, rim_w / 2.2)
    S = body.size
    out = Image.new("RGBA", S, (0, 0, 0, 0))
    sh = rim.filter(ImageFilter.GaussianBlur(k * 1.1)).point(lambda v: v * 45 // 100)
    out.paste(Image.new("RGBA", S, (0, 0, 0, 255)), (round(k * .5), round(k * 1.1)), sh)     # shadow
    out.alpha_composite(Image.composite(Image.new("RGBA", S, RIM + (255,)), Image.new("RGBA", S, (0, 0, 0, 0)), rim))
    fill = gradient(S, *colors).convert("RGBA"); fill.putalpha(body)
    out.alpha_composite(fill)
    # a faint highlight along the top-left edge
    hl = ImageChops.subtract(body, body.transform(S, Image.AFFINE, (1, 0, k * .9, 0, 1, k * .9)))
    out.alpha_composite(Image.composite(Image.new("RGBA", S, (255, 255, 255, 110)), Image.new("RGBA", S, (0, 0, 0, 0)), hl))
    if extra: extra(out, pen)
    return out.resize((pen.n, pen.n), Image.LANCZOS)

# ------------------------------------------------------------------ shapes
ARROW = [(4, 2.5), (4, 24.5), (9.4, 19.6), (13.4, 28.4), (17.6, 26.6), (13.6, 18), (20.6, 18)]

def arrow(n):
    p = Pen(n); p.poly(ARROW); return render(p)

def hand(n):
    p = Pen(n)
    p.rrect(10.2, 2.2, 14.6, 18, 2.2)                          # index finger
    p.rrect(14.2, 9.6, 18.4, 19, 2.0)
    p.rrect(18.0, 10.6, 22.2, 20, 2.0)
    p.rrect(21.8, 12.0, 25.8, 21, 2.0)
    p.rrect(10.2, 15.0, 25.8, 28.6, 4.2)                       # palm
    p.line([(6.4, 15.4), (10.8, 22.6)], 4.0)                   # thumb
    def creases(out, pen):
        d = ImageDraw.Draw(out)
        for x, y0 in ((14.4, 11.5), (18.2, 12.5), (22.0, 14.0)):
            d.line(pen.p([(x, y0), (x, y0 + 5.5)]), fill=RIM + (150,), width=max(1, round(pen.u(.6))))
    return render(p, extra=creases)

def ibeam(n):
    p = Pen(n)
    p.rrect(14.8, 6, 17.2, 26, 1.0)
    p.rrect(11.5, 4.5, 20.5, 7, 1.2); p.rrect(11.5, 25, 20.5, 27.5, 1.2)
    return render(p, round_r=.3)

def cross(n):
    p = Pen(n)
    for x0, y0, x1, y1 in ((15, 3, 17, 12.5), (15, 19.5, 17, 29), (3, 15, 12.5, 17), (19.5, 15, 29, 17)):
        p.rrect(x0, y0, x1, y1, .8)
    p.d.ellipse(p.p([(14.6, 14.6), (17.4, 17.4)]), fill=255)
    return render(p, round_r=.2)

def forbidden(n):
    p = Pen(n); p.ring(16, 16, 11, 3.6); p.line([(8.6, 8.6), (23.4, 23.4)], 3.6)
    return render(p, (PINK_TOP, PINK_BOTTOM), round_r=.2)

def double_arrow(n, angle):
    pts = [(2.5, 16), (10, 8.5), (10, 13.2), (22, 13.2), (22, 8.5), (29.5, 16), (22, 23.5), (22, 18.8), (10, 18.8), (10, 23.5)]
    a, c = math.radians(angle), 16
    pts = [(c + (x - c) * math.cos(a) - (y - c) * math.sin(a), c + (x - c) * math.sin(a) + (y - c) * math.cos(a)) for x, y in pts]
    p = Pen(n); p.poly(pts); return render(p)

def move(n):
    p = Pen(n)
    for ang in (0, 90, 180, 270):
        a = math.radians(ang)
        rot = lambda x, y: (16 + (x - 16) * math.cos(a) - (y - 16) * math.sin(a), 16 + (x - 16) * math.sin(a) + (y - 16) * math.cos(a))
        p.poly([rot(*q) for q in ((16, 2), (22, 8.5), (17.4, 8.5), (17.4, 16), (14.6, 16), (14.6, 8.5), (10, 8.5))])
    p.rrect(12.5, 12.5, 19.5, 19.5, 1.5)
    return render(p)

def spinner(n, phase, cx=16, cy=16, r=10, w=3.6, base=None):
    """busy ring: dark track + violet comet; drawn directly (gradient along the arc)"""
    S = n * SS; k = S / 32
    out = base.resize((S, S), Image.LANCZOS) if base else Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    box = [(cx - r) * k, (cy - r) * k, (cx + r) * k, (cy + r) * k]
    d.ellipse(box, outline=RIM + (255,), width=round((w + 2) * k))
    d.ellipse(box, outline=(58, 34, 88, 255), width=round(w * k))
    start = phase * 360
    for i in range(40):
        t = i / 40
        col = tuple(int(TOP[j] * (1 - t) + BOTTOM[j] * t) for j in range(3)) + (int(255 * (1 - t * .85)),)
        d.arc(box, start - (i + 1) * 7, start - i * 7 + .5, fill=col, width=round(w * k))
    return out.resize((n, n), Image.LANCZOS)

def help_cursor(n):
    base = arrow(n).resize((n * SS, n * SS), Image.LANCZOS)
    p = Pen(n); p.d.ellipse(p.p([(18, 16), (31, 29)]), fill=255)
    bubble = render(p).resize((n * SS, n * SS), Image.LANCZOS)
    base.alpha_composite(bubble)
    d = ImageDraw.Draw(base); k = n * SS / 32
    d.arc([21.4 * k, 18.6 * k, 27.6 * k, 24.4 * k], 190, 75, fill=RIM + (255,), width=round(1.7 * k))
    d.line([24.5 * k, 23.6 * k, 24.5 * k, 24.6 * k], fill=RIM + (255,), width=round(1.7 * k))
    d.ellipse([23.6 * k, 25.4 * k, 25.4 * k, 27.2 * k], fill=RIM + (255,))
    return base.resize((n, n), Image.LANCZOS)

# ------------------------------------------------------------------ cursor set
def static(fn, hot):
    return [(n, fn(n), round(hot[0] * n / 32), round(hot[1] * n / 32), 0) for n in SIZES]

def animated(fn, hot, frames=20, delay=40):
    return [(n, fn(n, f / frames), round(hot[0] * n / 32), round(hot[1] * n / 32), delay) for n in SIZES for f in range(frames)]

# name -> (frames, aliases). Aliases are only names with exactly this meaning (freedesktop + X11 + Qt hashes)
CURSORS = {
    "default": (static(arrow, (4, 2.5)), "arrow left_ptr top_left_arrow"),
    "pointer": (static(hand, (12.2, 2.4)), "hand1 hand2 pointing_hand 9d800788f1b08800ae810202380a0822 e29285e634086352946a0e7090d73106"),
    "text": (static(ibeam, (16, 16)), "xterm ibeam"),
    "crosshair": (static(cross, (16, 16)), "cross tcross"),
    "not-allowed": (static(forbidden, (16, 16)), "forbidden crossed_circle no-drop 03b6e0fcb3499374a867c041f52298f0"),
    "help": (static(help_cursor, (4, 2.5)), "question_arrow whats_this left_ptr_help 5c6cd98b3f3ebcb1f9c7f1c204630408 d9ce0ab605698f320427677b458ad60b"),
    "wait": (animated(lambda n, f: spinner(n, f), (16, 16)), "watch"),
    "progress": (animated(lambda n, f: spinner(n, f, 25, 25, 5, 2.4, base=arrow(n)), (4, 2.5)),
                 "left_ptr_watch half-busy 00000000000000020006000e7e9ffc3f 08e8e1c95fe2fc01f976f1e063a24ccd 3ecb610c1bf2410f44200f48c40d3599"),
    "move": (static(move, (16, 16)), "fleur all-scroll size_all 4498f0e0c1937ffe01fd06f973665830 9081237383d90e509aa00f00170e968f"),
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
        f.write("[Icon Theme]\nName=VioletVoid\nComment=Violet gradient cursors (VioletVoid)\nInherits=breeze_cursors\n")
    # preview strip on dark and light background (for README / store)
    names = list(CURSORS)
    prev = Image.new("RGBA", (len(names) * 76 + 20, 152), (14, 10, 21, 255))
    prev.paste((236, 232, 242, 255), (0, 76, prev.width, 152))
    for i, name in enumerate(names):
        fr = [f for f in CURSORS[name][0] if f[0] == 48]
        im = fr[len(fr) // 4][1]
        for row in (0, 1):
            prev.alpha_composite(im, (22 + i * 76, 14 + row * 76))
    prev.convert("RGB").save(os.path.join(OUT, "preview.png"))
    print(f"{len(CURSORS)} cursors + {sum(len(a.split()) for _, a in CURSORS.values())} aliases -> {OUT}")
