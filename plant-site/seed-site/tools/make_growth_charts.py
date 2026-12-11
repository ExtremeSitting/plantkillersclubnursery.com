#!/usr/bin/env python3
"""Draw the growth-chart SVGs in static/images/<slug>-growth.svg.

The drawings are artistic, but every dimension printed on a chart comes from
a source cited under that chart on the plant's page. Each panel has its own
scale bar, and its dimension lines are drawn to that panel's scale, so the
arrows match the labels. Panels are NOT to the same scale as each other.

Run from the seed-site folder:  python3 tools/make_growth_charts.py
"""
import math
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "static" / "images"

INK = "#23261f"
MUTED = "#5d6356"
RULE = "#d9d5c6"
ACCENT = "#3f6b2a"
CLAY = "#b5532c"
LEAF = "#5b8a3c"
LEAF_DARK = "#3f6b2a"
BARK = "#8a6a4a"
BARK_DARK = "#5e4630"
SOIL = "#c9b89a"
BG = "#fbfaf6"
FONT = 'system-ui, -apple-system, "Segoe UI", sans-serif'

W = 1000


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class Svg:
    def __init__(self, height):
        self.h = height
        self.parts = []

    def add(self, s):
        self.parts.append(s)

    def text(self, x, y, s, size=13, color=INK, weight="normal", anchor="start", rotate=None, italic=False):
        tr = f' transform="rotate({rotate} {x:.1f} {y:.1f})"' if rotate else ""
        st = ' font-style="italic"' if italic else ""
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{color}" '
                 f'font-weight="{weight}" text-anchor="{anchor}" paint-order="stroke" stroke="{BG}" stroke-width="3" '
                 f'stroke-linejoin="round"{st}{tr}>{esc(s)}</text>')

    def lines(self, x, y, rows, size=12.5, color=MUTED, anchor="middle", gap=None):
        gap = gap or size * 1.3
        for i, r in enumerate(rows):
            self.text(x, y + i * gap, r, size=size, color=color, anchor=anchor)

    # ---- measurement helpers -------------------------------------------
    def dim_v(self, x, y1, y2, label, side="left", ext_to=None):
        """Vertical dimension line from y1 (top) to y2 (bottom) at x."""
        self.add(f'<line x1="{x:.1f}" y1="{y1:.1f}" x2="{x:.1f}" y2="{y2:.1f}" stroke="{CLAY}" '
                 f'stroke-width="1.4" marker-start="url(#arr)" marker-end="url(#arr)"/>')
        if ext_to is not None:
            for yy in (y1, y2):
                self.add(f'<line x1="{min(x, ext_to) - 3:.1f}" y1="{yy:.1f}" x2="{max(x, ext_to) + 3:.1f}" '
                         f'y2="{yy:.1f}" stroke="{CLAY}" stroke-width="0.8" stroke-dasharray="3 3"/>')
        mid = (y1 + y2) / 2
        dx = -8 if side == "left" else 8
        rows = label if isinstance(label, list) else [label]
        anchor = "end" if side == "left" else "start"
        for i, r in enumerate(rows):
            self.text(x + dx, mid + 4 + (i - (len(rows) - 1) / 2) * 15, r, size=12.5, color=CLAY,
                      weight="600", anchor=anchor)

    def dim_h(self, x1, x2, y, label, ext_to=None, above=True):
        self.add(f'<line x1="{x1:.1f}" y1="{y:.1f}" x2="{x2:.1f}" y2="{y:.1f}" stroke="{CLAY}" '
                 f'stroke-width="1.4" marker-start="url(#arr)" marker-end="url(#arr)"/>')
        if ext_to is not None:
            for xx in (x1, x2):
                self.add(f'<line x1="{xx:.1f}" y1="{min(y, ext_to) - 3:.1f}" x2="{xx:.1f}" '
                         f'y2="{max(y, ext_to) + 3:.1f}" stroke="{CLAY}" stroke-width="0.8" stroke-dasharray="3 3"/>')
        rows = label if isinstance(label, list) else [label]
        for i, r in enumerate(rows):
            yy = (y - 7 - (len(rows) - 1 - i) * 15) if above else (y + 17 + i * 15)
            self.text((x1 + x2) / 2, yy, r, size=12.5, color=CLAY, weight="600", anchor="middle")

    def scalebar(self, x, y, px, label):
        n = 4
        seg = px / n
        for i in range(n):
            fill = INK if i % 2 == 0 else BG
            self.add(f'<rect x="{x + i * seg:.1f}" y="{y:.1f}" width="{seg:.1f}" height="5" fill="{fill}" '
                     f'stroke="{INK}" stroke-width="0.8"/>')
        self.text(x + px / 2, y + 18, label, size=11, color=MUTED, anchor="middle")

    # ---- drawing helpers -----------------------------------------------
    def ground(self, x1, x2, y):
        self.add(f'<path d="M{x1:.1f},{y:.1f} L{x2:.1f},{y:.1f} L{x2:.1f},{y + 8:.1f} L{x1:.1f},{y + 8:.1f} Z" '
                 f'fill="{SOIL}" opacity="0.6"/>')
        self.add(f'<line x1="{x1:.1f}" y1="{y:.1f}" x2="{x2:.1f}" y2="{y:.1f}" stroke="{BARK}" stroke-width="1.2"/>')

    def pot(self, cx, top_y, top_w, h):
        bw = top_w * 0.75
        self.add(f'<path d="M{cx - top_w / 2:.1f},{top_y:.1f} L{cx + top_w / 2:.1f},{top_y:.1f} '
                 f'L{cx + bw / 2:.1f},{top_y + h:.1f} L{cx - bw / 2:.1f},{top_y + h:.1f} Z" fill="{CLAY}" opacity="0.85"/>')
        self.add(f'<rect x="{cx - top_w / 2 - 3:.1f}" y="{top_y - 2:.1f}" width="{top_w + 6:.1f}" height="{max(5, h * 0.14):.1f}" '
                 f'rx="1.5" fill="{CLAY}"/>')
        self.add(f'<ellipse cx="{cx:.1f}" cy="{top_y + 1:.1f}" rx="{top_w / 2 - 2:.1f}" ry="2.5" fill="{BARK_DARK}" opacity="0.6"/>')

    def leaf(self, x, y, length, width, angle, color=LEAF, vein=True, stroke=None):
        """Pointed leaf with its base at (x, y), pointing along angle (degrees, 0 = right)."""
        L, w = length, width / 2
        d = (f"M0,0 C{L * 0.25:.1f},{-w * 1.1:.1f} {L * 0.7:.1f},{-w:.1f} {L:.1f},0 "
             f"C{L * 0.7:.1f},{w:.1f} {L * 0.25:.1f},{w * 1.1:.1f} 0,0 Z")
        v = f'<line x1="0" y1="0" x2="{L * 0.9:.1f}" y2="0" stroke="{LEAF_DARK}" stroke-width="0.7" opacity="0.7"/>' if vein else ""
        sk = f' stroke="{stroke}" stroke-width="0.8"' if stroke else ""
        self.add(f'<g transform="translate({x:.1f} {y:.1f}) rotate({angle:.1f})"><path d="{d}" fill="{color}"{sk}/>{v}</g>')

    def round_leaf(self, x, y, r, color=LEAF, heart=False):
        if heart:
            d = (f"M{x:.1f},{y + r:.1f} C{x - r * 1.3:.1f},{y + r * 0.2:.1f} {x - r:.1f},{y - r * 1.1:.1f} {x:.1f},{y - r * 0.55:.1f} "
                 f"C{x + r:.1f},{y - r * 1.1:.1f} {x + r * 1.3:.1f},{y + r * 0.2:.1f} {x:.1f},{y + r:.1f} Z")
            self.add(f'<path d="{d}" fill="{color}"/>')
        else:
            self.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{color}"/>')
            self.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{max(1, r * 0.12):.1f}" fill="{LEAF_DARK}"/>')

    def caudex(self, cx, gy, w, h, color=BARK, plates=False, below=0.0):
        """A swollen caudex sitting on the ground line gy, w wide and h tall above ground."""
        top = gy - h
        d = (f"M{cx - w / 2:.1f},{gy + h * below:.1f} "
             f"C{cx - w * 0.56:.1f},{gy - h * 0.55:.1f} {cx - w * 0.32:.1f},{top:.1f} {cx:.1f},{top:.1f} "
             f"C{cx + w * 0.32:.1f},{top:.1f} {cx + w * 0.56:.1f},{gy - h * 0.55:.1f} {cx + w / 2:.1f},{gy + h * below:.1f} Z")
        self.add(f'<path d="{d}" fill="{color}" stroke="{BARK_DARK}" stroke-width="1.2"/>')
        if plates and w > 30:
            # tortoise-shell plates, clipped to the caudex outline
            cid = f"c{len(self.parts)}"
            self.add(f'<clipPath id="{cid}"><path d="{d}"/></clipPath><g clip-path="url(#{cid})" '
                     f'stroke="{BARK_DARK}" stroke-width="{max(0.8, w / 120):.1f}" fill="#a4825d">')
            s = max(10.0, w / 6)
            row = 0
            yy = top + s * 0.5
            while yy < gy + h * below:
                off = (s / 2) if row % 2 else 0
                xx = cx - w / 2 - s + off
                while xx < cx + w / 2 + s:
                    pts = " ".join(f"{xx + s * 0.45 * math.cos(math.radians(a)):.1f},{yy + s * 0.4 * math.sin(math.radians(a)):.1f}"
                                   for a in range(0, 360, 60))
                    self.add(f'<polygon points="{pts}"/>')
                    xx += s
                yy += s * 0.78
                row += 1
            self.add("</g>")

    def stem(self, pts, width=3, color=BARK_DARK):
        d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        self.add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width:.1f}" '
                 f'stroke-linecap="round" stroke-linejoin="round"/>')

    def vine(self, x0, y0, pts, width=1.6, color=LEAF_DARK):
        d = f"M{x0:.1f},{y0:.1f} " + " ".join(f"Q{a:.1f},{b:.1f} {c:.1f},{e:.1f}" for (a, b, c, e) in pts)
        self.add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width:.1f}" stroke-linecap="round"/>')

    def person(self, x, gy, h):
        """Simple person silhouette, h px tall, standing at x on ground gy."""
        r = h * 0.065
        tw, lw, aw = h * 0.17, h * 0.07, h * 0.05
        self.add(f'<g fill="{MUTED}" opacity="0.5">'
                 f'<circle cx="{x:.1f}" cy="{gy - h + r:.1f}" r="{r:.1f}"/>'
                 f'<rect x="{x - tw / 2:.1f}" y="{gy - h * 0.85:.1f}" width="{tw:.1f}" height="{h * 0.4:.1f}" rx="{tw * 0.3:.1f}"/>'
                 f'<rect x="{x - tw / 2 - aw * 1.05:.1f}" y="{gy - h * 0.84:.1f}" width="{aw:.1f}" height="{h * 0.36:.1f}" rx="{aw / 2:.1f}"/>'
                 f'<rect x="{x + tw / 2 + aw * 0.05:.1f}" y="{gy - h * 0.84:.1f}" width="{aw:.1f}" height="{h * 0.36:.1f}" rx="{aw / 2:.1f}"/>'
                 f'<rect x="{x - tw / 2 + 0.5:.1f}" y="{gy - h * 0.5:.1f}" width="{lw:.1f}" height="{h * 0.5:.1f}" rx="{lw / 3:.1f}"/>'
                 f'<rect x="{x + tw / 2 - lw - 0.5:.1f}" y="{gy - h * 0.5:.1f}" width="{lw:.1f}" height="{h * 0.5:.1f}" rx="{lw / 3:.1f}"/>'
                 f'</g>')

    def cactus(self, cx, gy, w, h, ribs=10, spine_len=6, color="#5f7d5a"):
        top = gy - h
        d = (f"M{cx - w / 2:.1f},{gy:.1f} C{cx - w * 0.55:.1f},{gy - h * 0.7:.1f} {cx - w * 0.3:.1f},{top:.1f} {cx:.1f},{top:.1f} "
             f"C{cx + w * 0.3:.1f},{top:.1f} {cx + w * 0.55:.1f},{gy - h * 0.7:.1f} {cx + w / 2:.1f},{gy:.1f} Z")
        self.add(f'<path d="{d}" fill="{color}" stroke="#3d5239" stroke-width="1.2"/>')
        visible = max(3, ribs // 2)
        for i in range(1, visible):
            f = i / visible
            xr = cx - w / 2 + w * f
            bulge = (f - 0.5) * w * 0.35
            self.add(f'<path d="M{cx:.1f},{top + 2:.1f} Q{xr + bulge:.1f},{gy - h * 0.6:.1f} {xr:.1f},{gy:.1f}" '
                     f'fill="none" stroke="#3d5239" stroke-width="1" opacity="0.7"/>')
            # areoles with spines along the rib
            for t in (0.3, 0.55, 0.8):
                ax = cx + (xr - cx) * t + bulge * 0.6 * (1 - abs(0.5 - t) * 2) * 0.5
                ay = top + (gy - top) * t
                self.add(f'<circle cx="{ax:.1f}" cy="{ay:.1f}" r="1.6" fill="#e9e2cf"/>')
                for a in (-150, -90, -30, 30):
                    sx = ax + spine_len * math.cos(math.radians(a))
                    sy = ay + spine_len * math.sin(math.radians(a))
                    self.add(f'<line x1="{ax:.1f}" y1="{ay:.1f}" x2="{sx:.1f}" y2="{sy:.1f}" stroke="#d8cfb4" stroke-width="0.9"/>')

    def flower5(self, cx, cy, d, color="#d9586f", center="#f7d9a8"):
        r = d / 2
        for a in range(0, 360, 72):
            self.leaf(cx, cy, r, r * 0.9, a - 90, color=color, vein=False)
        self.add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 0.22:.1f}" fill="{center}"/>')

    # ---- layout --------------------------------------------------------
    def panel(self, x, y, w, h, title):
        self.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="8" fill="#fffdf8" stroke="{RULE}"/>')
        self.text(x + w / 2, y + 22, title, size=14, weight="700", anchor="middle")

    def render(self, title, subtitle):
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {self.h}" role="img" '
                f'aria-labelledby="t d" font-family=\'{FONT}\'>'
                f'<title id="t">{esc(title)}</title><desc id="d">{esc(subtitle)}</desc>'
                f'<defs><marker id="arr" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="7" markerHeight="7" '
                f'orient="auto-start-reverse"><path d="M0,1.5 L9,5 L0,8.5 Z" fill="{CLAY}"/></marker></defs>'
                f'<rect width="{W}" height="{self.h}" fill="{BG}"/>')
        hdr = []
        hdr.append(f'<text x="24" y="34" font-size="22" font-weight="700" fill="{INK}">{esc(title)}</text>')
        hdr.append(f'<text x="24" y="56" font-size="12.5" fill="{MUTED}">{esc(subtitle)}</text>')
        return head + "".join(hdr) + "".join(self.parts) + "</svg>\n"


SUB = ("Artistic representation. Each panel has its own scale bar; panels are not to the same scale. "
       "Sources are listed under the chart.")


def section(s, y, label):
    s.text(24, y, label.upper(), size=11.5, color=ACCENT, weight="700")
    s.add(f'<line x1="24" y1="{y + 6}" x2="{W - 24}" y2="{y + 6}" stroke="{RULE}"/>')


# =====================================================================
def dioscorea():
    s = Svg(720)
    section(s, 86, "Growth from seed")
    pw, ph, y0 = 226, 400, 98
    xs = [24 + i * (pw + 10) for i in range(4)]

    # Panel 1: year 1. Caudex ~10 mm; ready for a 9 cm pot. scale 6 px/mm
    x = xs[0]; s.panel(x, y0, pw, ph, "About 1 year")
    k = 2.2  # px per mm
    cx, gy = x + pw / 2, y0 + 300
    s.pot(cx, gy, 90 * k * 0.95, 60)
    s.caudex(cx, gy, 10 * k, 7 * k, below=0.0)
    s.vine(cx, gy - 7 * k, [(cx + 40, gy - 90, cx + 30, gy - 160), (cx + 20, gy - 210, cx + 50, gy - 235)])
    for (lx, ly, r) in [(cx + 34, gy - 110, 9), (cx + 32, gy - 175, 9), (cx + 48, gy - 228, 8)]:
        s.round_leaf(lx, ly, r, heart=True)
    s.dim_h(cx - 45 * k * 0.95, cx + 45 * k * 0.95, gy + 82, "9 cm pot (3½ in)", ext_to=gy, above=False)
    s.dim_h(cx - 5 * k, cx + 5 * k, gy - 30, "")
    s.lines(cx - 50, gy - 64, ["caudex", "~10 mm (⅜ in)", "across"], size=12.5, color=CLAY)
    s.scalebar(x + 20, y0 + 40, 20 * k, "2 cm")
    s.lines(cx, y0 + ph - 8 - 13, ["Strong enough for its own pot"], size=12)

    # Panel 2: year 5. Caudex ~120 mm. scale 1.1 px/mm
    x = xs[1]; s.panel(x, y0, pw, ph, "About 5 years")
    k = 1.1
    cx, gy = x + pw / 2, y0 + 300
    cw, chh = 120 * k, 75 * k
    s.ground(x + 14, x + pw - 14, gy)
    s.caudex(cx, gy, cw, chh, plates=True)
    s.vine(cx, gy - chh, [(cx + 50, gy - 170, cx - 20, gy - 210), (cx - 70, gy - 240, cx - 30, gy - 262)])
    for (lx, ly, r) in [(cx + 22, gy - 160, 9), (cx - 26, gy - 212, 9), (cx - 50, gy - 245, 8), (cx + 30, gy - 196, 8)]:
        s.round_leaf(lx, ly, r, heart=True)
    s.dim_h(cx - cw / 2, cx + cw / 2, gy + 26, "caudex ~120 mm (4¾ in)", above=False)
    s.scalebar(x + 20, y0 + 40, 50 * k, "5 cm")
    s.lines(cx, y0 + ph - 8 - 13, ["SANBI growth figure"], size=12)

    # Panel 3: mature in a pot (RHS): 0.5-1 m tall and wide, 5-10 years. scale 0.26 px/mm
    x = xs[2]; s.panel(x, y0, pw, ph, "Mature, 5–10 years")
    k = 0.26
    cx, gy = x + pw / 2 + 28, y0 + 330
    s.pot(cx, gy, 130, 42)
    s.caudex(cx, gy, 120, 64, plates=True)
    top = gy - 1000 * k
    s.vine(cx - 10, gy - 64, [(cx - 50, gy - 140, cx - 30, gy - 190), (cx - 10, gy - 240, cx - 40, top + 10)])
    s.vine(cx + 10, gy - 64, [(cx + 70, gy - 130, cx + 50, gy - 200), (cx + 30, gy - 240, cx + 60, gy - 245)])
    for (lx, ly) in [(cx - 40, gy - 150), (cx - 28, gy - 205), (cx - 22, top + 40), (cx - 38, top + 12), (cx + 52, gy - 150),
                     (cx + 46, gy - 215), (cx + 60, gy - 244)]:
        s.round_leaf(lx, ly, 8, heart=True)
    s.dim_v(x + 22, top, gy, ["0.5–1 m", "(1½–3 ft)", "tall"], side="right")
    s.dim_h(cx - 500 * k * 0.6, cx + 500 * k * 0.6, top - 14, "spread 0.5–1 m")
    s.scalebar(x + 12, y0 + 296, 250 * k, "25 cm")
    s.lines(x + pw / 2, y0 + ph - 8 - 13, ["RHS figures for a cultivated plant"], size=12)

    # Panel 4: wild. Climber to 1.5 m; tuber to 75 cm across. scale 0.17 px/mm
    x = xs[3]; s.panel(x, y0, pw, ph, "Old wild plant")
    k = 0.15
    cx, gy = x + pw / 2 + 22, y0 + 340
    s.ground(x + 14, x + pw - 14, gy)
    tw = 750 * k
    s.caudex(cx, gy, tw, tw * 0.62, plates=True)
    top = gy - 1500 * k
    s.vine(cx, gy - tw * 0.62, [(cx - 60, gy - 170, cx - 20, gy - 210), (cx + 40, gy - 240, cx - 10, top)])
    s.vine(cx + 10, gy - tw * 0.6, [(cx + 70, gy - 160, cx + 50, gy - 200)])
    for (lx, ly) in [(cx - 34, gy - 180), (cx - 18, gy - 215), (cx + 8, top + 30), (cx - 14, top + 8), (cx + 54, gy - 185), (cx + 20, gy - 240)]:
        s.round_leaf(lx, ly, 5, heart=True)
    s.person(x + 44, gy, 1700 * k)
    s.text(x + 44, gy + 16, "person 1.7 m", size=10.5, color=MUTED, anchor="middle")
    s.dim_v(x + pw - 18, top, gy, ["to 1.5 m", "(5 ft)"], side="left")
    s.dim_h(cx - tw / 2, cx + tw / 2, gy + 30, "tuber up to 75 cm (2½ ft)", above=False)
    s.scalebar(x + pw - 110, y0 + 40, 500 * k, "50 cm")

    section(s, 528, "Notable features (actual-size scale bars)")
    fy, fh = 540, 160
    # leaf < 3 cm
    x = 24; s.panel(x, fy, 300, fh, "Leaf")
    k = 2.0
    s.round_leaf(x + 150, fy + 85, 15 * k * 0.9, heart=True)
    s.dim_h(x + 150 - 30 * k / 2, x + 150 + 30 * k / 2, fy + 148, "usually under 3 cm (1¼ in)", above=True)
    s.scalebar(x + 16, fy + 36, 10 * k, "1 cm")
    # capsule 2 x 1.8 cm
    x = 336; s.panel(x, fy, 300, fh, "Seed capsule (3-winged)")
    k = 2.6
    cx, cy = x + 150, fy + 92
    for a in (0, 120, 240):
        s.add(f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{9 * k * 0.45:.1f}" ry="{10 * k:.1f}" '
              f'transform="rotate({a / 6:.1f} {cx:.1f} {cy:.1f}) translate({(a - 120) / 12:.1f} 0)" fill="#b99b6b" stroke="{BARK_DARK}" opacity="0.85"/>')
    s.dim_v(cx - 9 * k - 12, cy - 10 * k, cy + 10 * k, "to 2 cm long", side="left")
    s.dim_h(cx - 9 * k * 0.5 - 6, cx + 9 * k * 0.5 + 6, cy + 10 * k + 14, "1.8 cm wide", above=False)
    s.scalebar(x + 216, fy + 36, 10 * k, "1 cm")
    s.lines(cx + 95, cy + 6, ["up to 6", "winged seeds"], size=11.5, anchor="middle")
    # inflorescence up to 8 cm
    x = 648; s.panel(x, fy, 328, fh, "Flower spike")
    k = 1.25
    sx, sy = x + 70, fy + 120
    s.stem([(sx, sy), (sx + 80 * k, sy - 30)], width=1.5, color=LEAF_DARK)
    for i in range(1, 9):
        t = i / 9
        s.add(f'<circle cx="{sx + 80 * k * t:.1f}" cy="{sy - 30 * t - 4:.1f}" r="3" fill="#c9c56a"/>')
    s.dim_h(sx, sx + 80 * k, sy + 22, "up to 8 cm (3 in)", above=False)
    s.scalebar(x + 240, fy + 36, 20 * k, "2 cm")
    s.lines(x + 250, fy + 80, ["male and female", "flowers grow on", "separate plants"], size=11.5)
    return s.render("Elephant's foot (Dioscorea elephantipes): growth and sizes", SUB)


# =====================================================================
def adenium():
    s = Svg(720)
    section(s, 86, "Growth from seed")
    pw, ph, y0 = 307, 400, 98
    xs = [24 + i * (pw + 10) for i in range(3)]

    # Panel 1: seed 10-14 mm (actual scale ~4 px/mm)
    x = xs[0]; s.panel(x, y0, pw, ph, "Seed")
    k = 7.0
    cx, cy = x + pw / 2, y0 + 190
    sl = 12 * k
    s.add(f'<rect x="{cx - sl / 2:.1f}" y="{cy - 6:.1f}" width="{sl:.1f}" height="12" rx="6" fill="#a7865c" stroke="{BARK_DARK}"/>')
    s.dim_h(cx - sl / 2, cx + sl / 2, cy + 40, "10–14 mm (about ½ in)", ext_to=cy, above=False)
    s.scalebar(x + 20, y0 + 40, 10 * k, "1 cm")

    # Panel 2: young plant: bonsai in as little as 5 years; striking caudex shapes by 10 years
    x = xs[1]; s.panel(x, y0, pw, ph, "5–10 years in a pot")
    cx, gy = x + pw / 2, y0 + 310
    s.pot(cx, gy, 170, 32)
    s.caudex(cx, gy, 110, 70, color="#9c7d63")
    for (bx, by, ex, ey) in [(cx - 25, gy - 60, cx - 70, gy - 150), (cx + 5, gy - 68, cx + 10, gy - 170), (cx + 28, gy - 58, cx + 80, gy - 140)]:
        s.stem([(bx, by), ((bx + ex) / 2, (by + ey) / 2 + 10), (ex, ey)], width=10, color="#9c7d63")
        for a in (-140, -100, -60, -20):
            s.leaf(ex, ey, 34, 13, a)
        s.flower5(ex + 4, ey - 26, 26)
    s.lines(cx, y0 + ph - 46, ["A seedling can make a bonsai in about 5 years;", "seed-grown plants form striking caudex shapes", "in about 10 years. Sizes vary; none are given."], size=11.5)

    # Panel 3: wild: 2-5 m tall, usually much smaller; caudex up to 1 (-2) m across. scale 0.06 px/mm
    x = xs[2]; s.panel(x, y0, pw, ph, "Old wild plant")
    k = 0.06
    cx, gy = x + pw / 2 - 5, y0 + 360
    s.ground(x + 14, x + pw - 14, gy)
    cw = 1000 * k
    s.caudex(cx, gy, cw * 1.2, 55, color="#9c7d63")
    top = gy - 5000 * k
    for (ex, ey) in [(cx - 60, gy - 200), (cx - 10, top), (cx + 45, gy - 230), (cx + 70, gy - 150)]:
        s.stem([(cx + (ex - cx) * 0.15, gy - 45), ((cx + ex) / 2, (gy + ey) / 2), (ex, ey)], width=9, color="#9c7d63")
        for a in (-150, -110, -70, -30):
            s.leaf(ex, ey, 18, 7, a)
        s.flower5(ex, ey - 12, 12)
    s.person(x + 34, gy, 1700 * k)
    s.text(x + 34, gy + 16, "person 1.7 m", size=10.5, color=MUTED, anchor="middle")
    s.dim_v(x + pw - 14, top, gy, ["2–5 m", "(6½–16 ft);", "usually", "much", "smaller"], side="left")
    s.dim_h(cx - cw * 0.5, cx + cw * 0.5, gy + 22, "caudex to 1 m (3 ft), rarely 2 m", above=False)
    s.scalebar(x + 20, y0 + 40, 1000 * k, "1 m")

    section(s, 528, "Notable features (scale bars are actual size)")
    fy, fh = 540, 160
    x = 24; s.panel(x, fy, 300, fh, "Leaf")
    k = 1.6
    s.leaf(x + 150 - 60 * k / 2 - 20, fy + 92, 85 * k * 0.95, 40 * k * 0.6, 0)
    s.dim_h(x + 150 - 60 * k / 2 - 20, x + 150 - 60 * k / 2 - 20 + 85 * k * 0.95, fy + 136, "5–12 cm long (2–4¾ in)", above=False)
    s.scalebar(x + 16, fy + 36, 20 * k, "2 cm")
    x = 336; s.panel(x, fy, 300, fh, "Flower")
    k = 2.2
    s.flower5(x + 150, fy + 92, 50 * k * 0.9)
    s.dim_h(x + 150 - 25 * k, x + 150 + 25 * k, fy + 148, "4–6 cm across (1½–2½ in)", above=True)
    s.scalebar(x + 16, fy + 36, 10 * k, "1 cm")
    x = 648; s.panel(x, fy, 328, fh, "Seed pods (twin follicles)")
    k = 1.0
    for dy, ang in ((-8, -6), (8, 6)):
        s.leaf(x + 60, fy + 92 + dy, 160 * k, 16, ang, color="#8c8f4e", vein=False)
    s.dim_h(x + 60, x + 60 + 160 * k, fy + 140, "10–22 cm long (4–8½ in)", above=False)
    s.scalebar(x + 230, fy + 36, 50 * k, "5 cm")
    return s.render("Desert rose (Adenium arabicum): growth and sizes", SUB)


# =====================================================================
def baobab():
    s = Svg(720)
    section(s, 86, "Growth from seed")
    pw, ph, y0 = 307, 400, 98
    xs = [24 + i * (pw + 10) for i in range(3)]

    x = xs[0]; s.panel(x, y0, pw, ph, "Sprouting")
    k = 6.0
    cx, gy = x + pw / 2, y0 + 250
    s.ground(x + 14, x + pw - 14, gy)
    s.add(f'<ellipse cx="{cx + 46:.1f}" cy="{gy + 26:.1f}" rx="{5 * k:.1f}" ry="{3.5 * k:.1f}" fill="#5a3e2b"/>')
    s.dim_h(cx + 46 - 5 * k, cx + 46 + 5 * k, gy + 70, "seed about 1 cm (⅜ in)", above=False)
    s.stem([(cx - 30, gy), (cx - 30, gy - 70)], width=4, color="#8fa86a")
    s.leaf(cx - 30, gy - 70, 34, 18, -150)
    s.leaf(cx - 30, gy - 70, 34, 18, -30)
    s.scalebar(x + 20, y0 + 40, 10 * k, "1 cm")
    s.lines(cx, y0 + 60, ["30–50 days after the seed", "coat is treated"], size=12.5, color=ACCENT)

    x = xs[1]; s.panel(x, y0, pw, ph, "RHS maximum size")
    k = 0.031
    cx, gy = x + pw / 2 + 10, y0 + 330
    s.ground(x + 14, x + pw - 14, gy)
    h = 8000 * k
    tw = 34
    s.add(f'<path d="M{cx - tw / 2:.1f},{gy:.1f} C{cx - tw * 0.75:.1f},{gy - h * 0.25:.1f} {cx - tw * 0.4:.1f},{gy - h * 0.5:.1f} {cx - 6:.1f},{gy - h * 0.62:.1f} '
          f'L{cx + 6:.1f},{gy - h * 0.62:.1f} C{cx + tw * 0.4:.1f},{gy - h * 0.5:.1f} {cx + tw * 0.75:.1f},{gy - h * 0.25:.1f} {cx + tw / 2:.1f},{gy:.1f} Z" fill="#a6927d" stroke="{BARK_DARK}"/>')
    for (ex, ey) in [(cx - 100, gy - h * 0.86), (cx - 40, gy - h), (cx + 40, gy - h * 0.97), (cx + 100, gy - h * 0.84)]:
        s.stem([(cx, gy - h * 0.6), (ex, ey)], width=4, color="#8a7663")
        s.add(f'<ellipse cx="{ex:.1f}" cy="{ey:.1f}" rx="26" ry="13" fill="{LEAF}" opacity="0.85"/>')
    s.person(x + 36, gy, 1700 * k)
    s.text(x + 36, gy + 16, "person 1.7 m", size=10.5, color=MUTED, anchor="middle")
    s.dim_v(x + pw - 18, gy - h, gy, ["4–8 m", "(13–26 ft)"], side="left")
    s.dim_h(cx - 4000 * k * 0.9, cx + 4000 * k * 0.9, y0 + 64, "spread 4–8 m", above=True)
    s.scalebar(x + 20, y0 + 36, 1000 * k * 2, "2 m")
    s.lines(x + pw / 2, y0 + ph - 36, ["RHS maximum for cultivated plants;", "RHS time to maturity: 5–10 years.", "Not a forecast for a pot in Lubbock."], size=11.5)

    x = xs[2]; s.panel(x, y0, pw, ph, "Wild adult")
    k = 0.0115
    cx, gy = x + pw / 2 + 20, y0 + 380
    s.ground(x + 14, x + pw - 14, gy)
    h = 25000 * k
    tw = 10000 / math.pi * k  # trunk diameter from a 10 m girth
    s.add(f'<path d="M{cx - tw / 2:.1f},{gy:.1f} C{cx - tw * 0.62:.1f},{gy - h * 0.3:.1f} {cx - tw * 0.5:.1f},{gy - h * 0.55:.1f} {cx - tw * 0.3:.1f},{gy - h * 0.62:.1f} '
          f'L{cx + tw * 0.3:.1f},{gy - h * 0.62:.1f} C{cx + tw * 0.5:.1f},{gy - h * 0.55:.1f} {cx + tw * 0.62:.1f},{gy - h * 0.3:.1f} {cx + tw / 2:.1f},{gy:.1f} Z" fill="#a6927d" stroke="{BARK_DARK}"/>')
    for (ex, ey) in [(cx - 110, gy - h * 0.8), (cx - 60, gy - h * 0.97), (cx, gy - h), (cx + 60, gy - h * 0.96), (cx + 110, gy - h * 0.78)]:
        s.stem([(cx, gy - h * 0.6), ((cx + ex) / 2, (gy - h * 0.6 + ey) / 2 - 10), (ex, ey)], width=6, color="#8a7663")
        s.stem([(ex, ey), (ex - 14, ey - 12)], width=2, color="#8a7663")
        s.stem([(ex, ey), (ex + 14, ey - 10)], width=2, color="#8a7663")
    s.person(x + 34, gy, 1700 * k)
    s.text(x + 34, gy + 14, "person", size=10.5, color=MUTED, anchor="middle")
    s.dim_v(x + pw - 14, gy - h, gy, ["10–25 m", "(33–80 ft)"], side="left")
    s.dim_h(cx - tw / 2, cx + tw / 2, gy - 14, "")
    s.lines(cx - tw / 2 - 52, gy - 50, ["trunk girth", "usually 3–10 m", "(around it)"], size=12, color=CLAY)
    s.scalebar(x + 20, y0 + 40, 5000 * k, "5 m")
    s.lines(x + pw / 2 + 30, y0 + ph - 6, ["Leafless in the dry season"], size=11.5)

    section(s, 528, "Notable features (scale bars are actual size)")
    fy, fh = 540, 160
    x = 24; s.panel(x, fy, 300, fh, "Leaflet")
    k = 0.85
    cx, cy = x + 150, fy + 115
    for i, a in enumerate((-160, -125, -90, -55, -20)):
        L = (100 if i == 2 else 80) * k
        s.leaf(cx, cy, L, 50 * k * 0.8, a)
    s.dim_v(cx + 72, cy - 100 * k, cy, ["leaflet", "5–15 cm"], side="right")
    s.scalebar(x + 16, fy + 36, 50 * k, "5 cm")
    x = 336; s.panel(x, fy, 300, fh, "Flower")
    k = 0.55
    cx, cy = x + 150, fy + 95
    s.add(f'<line x1="{cx:.1f}" y1="{fy + 30:.1f}" x2="{cx:.1f}" y2="{cy - 20:.1f}" stroke="{LEAF_DARK}" stroke-width="2"/>')
    for a in range(0, 360, 72):
        s.leaf(cx, cy, 100 * k, 70 * k, a + 90, color="#f4f1e6", vein=False)
    s.add(f'<circle cx="{cx:.1f}" cy="{cy + 10:.1f}" r="16" fill="#e8dcae"/>')
    s.dim_h(cx - 100 * k, cx + 100 * k, fy + 150, "9–20 cm across (sources differ)", above=True)
    s.lines(x + 252, fy + 70, ["hangs on a", "stalk 20–90 cm", "long"], size=11.5)
    s.scalebar(x + 16, fy + 36, 50 * k, "5 cm")
    x = 648; s.panel(x, fy, 328, fh, "Fruit")
    k = 0.33
    cx, cy = x + 150, fy + 95
    s.add(f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{260 * k / 2:.1f}" ry="{120 * k / 2:.1f}" fill="#9aa07a" stroke="#5f6346"/>')
    s.dim_h(cx - 260 * k / 2, cx + 260 * k / 2, cy + 48, "12–40 cm long (5–16 in)", above=False)
    s.dim_v(cx + 260 * k / 2 + 16, cy - 120 * k / 2, cy + 120 * k / 2, ["7–17 cm", "across"], side="right")
    s.scalebar(x + 16, fy + 36, 100 * k, "10 cm")
    return s.render("Baobab (Adansonia digitata): growth and sizes", SUB)


# =====================================================================
def dragon_tree():
    s = Svg(720)
    section(s, 86, "Growth")
    pw, ph, y0 = 470, 400, 98

    x = 24; s.panel(x, y0, pw, ph, "Young plant")
    cx, gy = x + pw / 2, y0 + 300
    s.pot(cx, gy, 110, 50)
    s.stem([(cx, gy), (cx, gy - 70)], width=12, color="#a99a83")
    for a in range(-170, -5, 16):
        s.leaf(cx, gy - 70, 110 * (0.75 + 0.25 * math.sin(math.radians(-a))), 14, a, color="#6f8f58")
    s.lines(cx, y0 + 60, ["Sword-shaped leaves in a rosette"], size=12.5)
    s.lines(cx, y0 + ph - 26, ["The sources give no sizes or timings for young plants,", "so this panel has no measurements."], size=11.5)

    x = 24 + pw + 12; s.panel(x, y0, pw, ph, "Mature, after 20–50 years")
    k = 0.04
    cx, gy = x + pw / 2 + 30, y0 + 370
    s.ground(x + 14, x + pw - 14, gy)
    h = 8000 * k
    trunk_top = gy - h * 0.3
    s.add(f'<path d="M{cx - 20:.1f},{gy:.1f} C{cx - 13:.1f},{gy - 40:.1f} {cx - 12:.1f},{trunk_top + 30:.1f} {cx - 9:.1f},{trunk_top:.1f} '
          f'L{cx + 9:.1f},{trunk_top:.1f} C{cx + 12:.1f},{trunk_top + 30:.1f} {cx + 13:.1f},{gy - 40:.1f} {cx + 20:.1f},{gy:.1f} Z" fill="#a99a83"/>')

    def branch(x0, y0_, ang, length, depth):
        x1 = x0 + length * math.cos(math.radians(ang))
        y1 = y0_ + length * math.sin(math.radians(ang))
        s.stem([(x0, y0_), (x1, y1)], width=3 + depth * 4, color="#a99a83")
        if depth == 0:
            for a in range(-190, 11, 16):
                s.leaf(x1, y1, 24, 4.5, a, color="#6f8f58", vein=False)
        else:
            branch(x1, y1, ang - 26, length * 0.75, depth - 1)
            branch(x1, y1, ang + 26, length * 0.75, depth - 1)

    branch(cx, trunk_top, -90, 42, 3)
    s.person(x + 40, gy, 1700 * k)
    s.text(x + 40, gy + 16, "person 1.7 m", size=10.5, color=MUTED, anchor="middle")
    s.dim_v(x + pw - 20, gy - h, gy, ["4–8 m", "(13–26 ft)"], side="left")
    s.dim_h(cx - 3250 * k * 0.5 - 20, cx + 3250 * k * 0.5 + 20, y0 + 50, "spread 2.5–4 m (8–13 ft)", above=False)
    s.scalebar(x + 20, y0 + 40, 2000 * k, "2 m")
    s.lines(x + pw / 2 + 40, y0 + ph - 6, ["RHS figures for a cultivated plant; it grows slowly"], size=11.5)

    section(s, 528, "Notable feature (scale bar is actual size)")
    fy, fh = 540, 160
    x = 24; s.panel(x, fy, W - 48, fh, "Leaf: sword-shaped, in rosettes at the branch tips")
    k = 0.75
    s.leaf(x + 120, fy + 92, 600 * k, 40 * k, 0, color="#6f8f58")
    s.dim_h(x + 120, x + 120 + 600 * k, fy + 136, "up to 60 cm long (2 ft)", above=False)
    s.scalebar(x + 640, fy + 50, 100 * k, "10 cm")
    s.lines(x + 820, fy + 70, ["A reddish resin,", "“dragon's blood,”", "oozes from cuts"], size=12)
    return s.render("Dragon tree (Dracaena draco): growth and sizes", SUB)


# =====================================================================
def gymnocalycium():
    s = Svg(720)
    section(s, 86, "Growth from seed")
    pw, ph, y0 = 470, 400, 98

    x = 24; s.panel(x, y0, pw, ph, "Seedlings")
    cx, gy = x + pw / 2, y0 + 250
    s.ground(x + 14, x + pw - 14, gy)
    for dx in (-80, -20, 40, 100):
        s.cactus(cx + dx, gy, 22, 18, ribs=6, spine_len=3)
    s.lines(cx, y0 + 70, ["Sprouts in 7–14 days at 70–81°F (21–27°C)"], size=13, color=ACCENT)
    s.lines(cx, y0 + ph - 50, ["Relatively fast-growing and quick to flower.", "The sources give no seedling sizes,", "so these are drawn without measurements."], size=11.5)

    x = 24 + pw + 12; s.panel(x, y0, pw, ph, "Adult plant")
    k = 1.7
    cx, gy = x + pw / 2 - 20, y0 + 330
    s.pot(cx, gy, 120 * k * 1.1, 36)
    w, h = 100 * k, 110 * k
    s.cactus(cx, gy, w, h, ribs=12, spine_len=12)
    # flower on top
    s.leaf(cx, gy - h, 32, 14, -60, color="#e6a7c1", vein=False)
    s.leaf(cx, gy - h, 32, 14, -90, color="#d98bb0", vein=False)
    s.leaf(cx, gy - h, 32, 14, -120, color="#e6a7c1", vein=False)
    s.dim_v(cx - w / 2 - 26, gy - h, gy, ["10–12 cm", "(4–4¾ in)", "tall, or more"], side="left", ext_to=cx)
    s.dim_h(cx - 60 * k, cx + 60 * k, gy - h - 34, "6–12 cm (2½–4¾ in) across")
    s.scalebar(x + 20, y0 + 40, 20 * k, "2 cm")
    s.lines(cx + 165, gy - 60, ["8–14 very", "prominent ribs"], size=12)

    section(s, 528, "Notable features (scale bars are actual size)")
    fy, fh = 540, 160
    x = 24; s.panel(x, fy, 300, fh, "Spines")
    k = 1.5
    ax, ay = x + 150, fy + 112
    s.add(f'<circle cx="{ax:.1f}" cy="{ay:.1f}" r="5" fill="#e9e2cf" stroke="#bbb19a"/>')
    for a, L in ((-160, 30), (-120, 40), (-60, 36), (-20, 26), (200, 12)):
        s.add(f'<line x1="{ax:.1f}" y1="{ay:.1f}" x2="{ax + L * k * math.cos(math.radians(a)):.1f}" '
              f'y2="{ay + L * k * math.sin(math.radians(a)):.1f}" stroke="#9c8f72" stroke-width="2"/>')
    s.text(x + 150, fy + 148, "3–6 per areole, 0.7–4 cm (¼–1½ in)", size=12.5, color=CLAY, weight="600", anchor="middle")
    s.scalebar(x + 16, fy + 36, 10 * k, "1 cm")
    x = 336; s.panel(x, fy, 300, fh, "Flower")
    k = 1.7
    cx, by = x + 150, fy + 140
    for a in (-60, -75, -90, -105, -120):
        s.leaf(cx, by, 65 * k, 18, a, color="#e0a0c0", vein=False)
    s.dim_v(cx + 70, by - 65 * k, by, ["6–7 cm", "long"], side="right")
    s.scalebar(x + 16, fy + 36, 20 * k, "2 cm")
    s.lines(x + 60, fy + 80, ["pale pink to", "purplish pink"], size=11.5)
    x = 648; s.panel(x, fy, 328, fh, "Fruit")
    k = 3.0
    cx, cy = x + 164, fy + 95
    s.add(f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{20 * k:.1f}" ry="{5 * k:.1f}" fill="#8e9a86" stroke="#5c6656"/>')
    s.dim_h(cx - 20 * k, cx + 20 * k, cy + 34, "up to 4 cm long, 1 cm across", above=False)
    s.scalebar(x + 16, fy + 36, 10 * k, "1 cm")
    return s.render("Paraguayan chin cactus (Gymnocalycium friedrichii): growth and sizes", SUB)


# =====================================================================
def coffee():
    s = Svg(720)
    section(s, 86, "Growth from seed (FAO nursery timings)")
    pw, ph, y0 = 184, 400, 98
    xs = [24 + i * (pw + 10) for i in range(5)]

    def seedling(cx, gy, h, pairs, butterfly=False, hook=False, k=1.0):
        s.stem([(cx, gy), (cx, gy - h)], width=2.5, color="#7d8f55")
        if hook:
            s.add(f'<path d="M{cx:.1f},{gy - h:.1f} q8,-12 16,-4" fill="none" stroke="#7d8f55" stroke-width="2.5"/>')
            s.add(f'<ellipse cx="{cx + 17:.1f}" cy="{gy - h - 1:.1f}" rx="5" ry="4" fill="#c9b38a"/>')
        if butterfly:
            r = 35 * k / 2
            s.round_leaf(cx - r, gy - h - 4, r, color="#8fae5f")
            s.round_leaf(cx + r, gy - h - 4, r, color="#8fae5f")
        for i in range(pairs):
            yy = gy - h * (0.35 + 0.65 * (i + 1) / (pairs + 0.5))
            L = 26 * (1 - i / (pairs + 2))
            s.leaf(cx, yy, L, L * 0.45, -160, color="#3f7a33")
            s.leaf(cx, yy, L, L * 0.45, -20, color="#3f7a33")

    x = xs[0]; s.panel(x, y0, pw, ph, "Shoot appears")
    gy = y0 + 300; s.ground(x + 10, x + pw - 10, gy)
    seedling(x + pw / 2, gy, 40, 0, hook=True)
    s.lines(x + pw / 2, y0 + 60, ["30–50 days", "after sowing"], size=12.5, color=ACCENT)
    s.lines(x + pw / 2, y0 + 336, ["“Matchstick” stage:", "the seed is lifted", "on a bare stem"], size=11.5)

    x = xs[1]; s.panel(x, y0, pw, ph, "Butterfly stage")
    k = 1.6
    gy = y0 + 300; s.ground(x + 10, x + pw - 10, gy)
    seedling(x + pw / 2, gy, 70, 0, butterfly=True, k=k)
    s.dim_h(x + pw / 2 - 56, x + pw / 2, gy - 120, "")
    s.lines(x + pw / 2, gy - 160, ["each seed leaf", "20–50 mm across"], size=12.5, color=CLAY)
    s.scalebar(x + 14, y0 + 40, 20 * k, "2 cm")
    s.lines(x + pw / 2, y0 + 336, ["Seed leaves open;", "a good stage", "to transplant"], size=11.5)

    x = xs[2]; s.panel(x, y0, pw, ph, "First side branch")
    gy = y0 + 300; s.ground(x + 10, x + pw - 10, gy)
    seedling(x + pw / 2, gy, 150, 5)
    s.lines(x + pw / 2, y0 + 60, ["4–6 weeks", "after emerging"], size=12.5, color=ACCENT)
    s.lines(x + pw / 2, y0 + 336, ["5–11 pairs", "of leaves"], size=11.5)

    x = xs[3]; s.panel(x, y0, pw, ph, "Ready to pot on")
    k = 0.8  # px per mm
    gy = y0 + 300
    s.pot(x + pw / 2, gy, 70, 40)
    seedling(x + pw / 2, gy, 250 * k, 6)
    s.dim_v(x + 26, gy - 250 * k, gy, ["200–", "300 mm", "(8–12 in)"], side="right")
    s.lines(x + pw / 2, y0 + 60, ["2–3 months", "after sowing"], size=12.5, color=ACCENT)
    s.scalebar(x + pw - 70, y0 + 84, 50 * k, "5 cm")

    x = xs[4]; s.panel(x, y0, pw, ph, "Indoor plant")
    k = 0.15  # px per mm
    gy = y0 + 330
    cx = x + pw / 2 + 14
    s.pot(cx, gy, 60, 36)
    h = 1500 * k
    s.stem([(cx, gy), (cx, gy - h)], width=3.5, color="#7a6a55")
    for i in range(8):
        yy = gy - h * (0.25 + 0.75 * i / 8)
        L = 50 * (1 - i / 11)
        for side in (-1, 1):
            ex = cx + side * L
            s.stem([(cx, yy), (ex, yy + 8)], width=1.4, color="#7a6a55")
            s.leaf(ex - side * L * 0.4, yy + 4, 14, 7, 90 + side * 60, color="#2f6a2c")
            s.leaf(ex, yy + 8, 14, 7, 90 - side * 30, color="#2f6a2c")
            if i in (2, 3):
                s.add(f'<circle cx="{ex - side * 12:.1f}" cy="{yy + 10:.1f}" r="3" fill="#b8312f"/>')
    s.dim_v(x + 18, gy - h, gy, "", side="right")
    s.text(x + 12, gy - h - 12, "kept at 4–6 ft (1.2–1.8 m)", size=12, color=CLAY, weight="600")
    s.scalebar(x + 14, y0 + 40, 500 * k, "50 cm")
    s.lines(x + pw / 2, y0 + ph - 10, ["Flowers at 3–4 years"], size=11.5, color=ACCENT)

    section(s, 528, "Sizes outdoors and in flower")
    fy, fh = 540, 160
    x = 24; s.panel(x, fy, 470, fh, "Outdoors in the tropics")
    s.lines(x + 235, fy + 62, ["NC State: 6–15 ft (1.8–4.6 m) tall and wide;", "plantations trim to about 6 ft for picking.",
                               "RHS: a shrub or tree to 8 m (26 ft); 5–10 years", "to full size."], size=12.5, color=INK)
    x = 506; s.panel(x, fy, 470, fh, "Flowers and fruit")
    k = 2.2
    cx, cy = x + 90, fy + 98
    for a in range(0, 360, 72):
        s.leaf(cx, cy, 10 * k, 5 * k, a, color="#ffffff", vein=False, stroke="#9aa08a")
    s.add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="3" fill="#e2d6a8"/>')
    s.dim_h(cx - 25 * k / 2, cx + 25 * k / 2, cy + 34, "under 1 in (2.5 cm)", above=False)
    s.scalebar(x + 16, fy + 36, 10 * k, "1 cm")
    s.lines(x + 310, fy + 66, ["Small, white and fragrant, in", "the leaf joints. Berries ripen",
                               "from green through yellow", "and light red to deep red."], size=12.5, color=INK)
    return s.render("Arabica coffee (Coffea arabica): growth and sizes", SUB)


# =====================================================================
def stephania():
    s = Svg(720)
    section(s, 86, "Growth from seed")
    pw, ph, y0 = 307, 400, 98
    xs = [24 + i * (pw + 10) for i in range(3)]

    x = xs[0]; s.panel(x, y0, pw, ph, "Seed to seedling")
    k = 2.6
    cx, gy = x + pw / 2, y0 + 280
    s.pot(cx, gy, 50 * k * 0.95, 44)
    # seed sown 0.5 cm deep, drawn to the panel's scale
    s.add(f'<ellipse cx="{cx - 34:.1f}" cy="{gy + 5 * k:.1f}" rx="5" ry="3.5" fill="#7a5a3c"/>')
    s.dim_v(cx - 54, gy, gy + 5 * k, "", side="left")
    s.text(cx - 34, gy - 18, "seed 0.5 cm deep", size=11.5, color=CLAY, weight="600", anchor="middle")
    # seedling with its first leaves; no caudex yet
    s.stem([(cx + 14, gy), (cx + 16, gy - 46)], width=1.6, color=LEAF_DARK)
    s.round_leaf(cx + 6, gy - 50, 8)
    s.round_leaf(cx + 26, gy - 54, 8)
    s.dim_h(cx - 25 * k * 0.95, cx + 25 * k * 0.95, gy + 70, "pot 5 cm (2 in)", ext_to=gy, above=False)
    s.lines(cx, y0 + 58, ["Sprouts in up to 5 months"], size=12.5, color=ACCENT)
    s.lines(cx, y0 + 82, ["Pot on into its own 5 cm pot", "once it has its second leaf"], size=11.5)
    s.scalebar(x + 20, y0 + 120, 20 * k, "2 cm")

    x = xs[1]; s.panel(x, y0, pw, ph, "Young plant, about 3 years")
    cx, gy = x + pw / 2, y0 + 300
    s.pot(cx, gy, 110, 50)
    s.caudex(cx, gy, 44, 22, color="#a08770")
    s.vine(cx, gy - 20, [(cx - 50, gy - 100, cx - 20, gy - 160), (cx + 20, gy - 210, cx + 40, gy - 230)])
    for (lx, ly) in [(cx - 34, gy - 105), (cx - 18, gy - 165), (cx + 30, gy - 220)]:
        s.round_leaf(lx, ly, 14)
    s.lines(cx, y0 + ph - 32, ["Time for a first repot into fresh mix.", "The source gives no caudex size,",
                               "and doesn't say when it starts to form."], size=11.5)

    x = xs[2]; s.panel(x, y0, pw, ph, "Mature, 20+ years")
    k = 0.22
    cx, gy = x + pw / 2 + 10, y0 + 328
    s.pot(cx, gy, 170 * k * 1.6, 30)
    cw = 170 * k
    s.caudex(cx, gy, cw, cw * 0.8, color="#a08770")
    top = gy - 1100 * k
    s.vine(cx, gy - cw * 0.8, [(cx - 70, gy - 120, cx - 40, gy - 170), (cx + 10, gy - 220, cx - 20, top)])
    s.vine(cx + 4, gy - cw * 0.8, [(cx + 60, gy - 100, cx + 70, gy - 160), (cx + 80, gy - 200, cx + 50, gy - 215)])
    for (lx, ly) in [(cx - 48, gy - 125), (cx - 30, gy - 180), (cx - 12, top + 12), (cx + 66, gy - 140), (cx + 60, gy - 205)]:
        s.round_leaf(lx, ly, 60 * k * 0.5 + 4)
    s.dim_v(x + 26, top, gy, ["over", "1.1 m", "(3½ ft)"], side="right")
    s.dim_h(cx - cw / 2, cx + cw / 2, gy + 42, "caudex up to 17 cm (6¾ in)", above=False)
    s.lines(x + pw - 50, y0 + 70, ["branches", "up to 1 m", "(3 ft) long"], size=12, color=CLAY)
    s.scalebar(x + 20, y0 + 40, 250 * k, "25 cm")

    section(s, 528, "Notable feature (scale bar is actual size)")
    fy, fh = 540, 160
    x = 24; s.panel(x, fy, W - 48, fh, "Leaf")
    k = 1.9
    cx, cy = x + 260, fy + 92
    s.round_leaf(cx, cy, 30 * k * 0.9 + 0)
    s.dim_h(cx - 30 * k * 0.9, cx + 30 * k * 0.9, cy + 62, "about 6 cm (2.4 in) across", above=False)
    s.scalebar(x + 470, fy + 60, 20 * k, "2 cm")
    s.lines(x + 720, fy + 74, ["Leaves drop when the", "plant goes dormant"], size=12)
    return s.render("Stephania (Stephania pierrei / S. erecta): growth and sizes", SUB)


CHARTS = {
    "dioscorea": dioscorea,
    "adenium": adenium,
    "baobab": baobab,
    "dragon-tree": dragon_tree,
    "gymnocalycium": gymnocalycium,
    "coffee": coffee,
    "stephania": stephania,
}

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for slug, fn in CHARTS.items():
        p = OUT / f"{slug}-growth.svg"
        p.write_text(fn(), encoding="utf-8")
        print("wrote", p)
