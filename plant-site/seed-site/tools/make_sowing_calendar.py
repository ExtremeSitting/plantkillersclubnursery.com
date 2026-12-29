#!/usr/bin/env python3
"""Draw static/images/sowing-calendar.svg: a Lubbock year for all eight plants.

Every band comes from a statement cited on the plant's own page. Where a
source gives a temperature rather than a month, the date is where Lubbock's
NWS 1991-2020 daily normal low crosses that temperature:

    normal low >= 50°F   Apr 27 - Oct 12
    normal low >= 60°F   May 24 - Sep 16

"Spring" and "winter" are NOAA's meteorological seasons (spring = Mar-May,
winter = Dec-Feb). Frost dates are the Old Farmer's Almanac dates from
NOAA 1991-2020 normals (last Apr 2, first Nov 5). They are not averages: the
Almanac uses a 30% probability threshold, so there's about a 3-in-10 chance
of frost after the spring date or before the fall date. Baobab (RHS H2,
34-41°F) is charted outdoors only while normal lows are 50°F or higher, to
leave a margin; Bolivian torch uses the frost dates. The table under the
chart on content/index.md cites each band.

Run from the seed-site folder:  python3 tools/make_sowing_calendar.py
"""
import datetime
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "static" / "images"

# Site palette (matches static/style.css).
INK = "#23261f"
MUTED = "#5d6356"
RULE = "#d9d5c6"
ACCENT = "#3f6b2a"
CLAY = "#b5532c"
BG = "#fbfaf6"
FONT = 'system-ui, -apple-system, "Segoe UI", sans-serif'
W = 1000


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


SOW = "#2f6f9f"
SOW_SOFT = "#a9c8de"
OUTDOOR = "#5a7a3e"  # 4.9:1 against the white band labels
REST = "#cfc9b8"

YEAR = 2021  # any non-leap year; only used to place dates on the axis


def d(month, day):
    return datetime.date(YEAR, month, day).timetuple().tm_yday


LAST_FROST = d(4, 2)
FIRST_FROST = d(11, 5)
LOW50 = (d(4, 27), d(10, 12))
LOW60 = (d(5, 24), d(9, 16))
SPRING = (d(3, 1), d(5, 31))
WINTER = (d(12, 1), d(2, 28))     # wraps past the year end
ALL_YEAR = (d(1, 1), d(12, 31))

# (name, note, [(kind, start, end, label)])
#   kind: "sow", "sow-any" (any time with bottom heat), "out", "rest"
PLANTS = [
    ("Adenium", "Dry rest from nights below 50°F until nights stay above 50°F", [
        ("sow", *LOW60, "Sow in the warm season"),
        ("out", LOW60[0], LOW50[1], "Outdoors"),
        ("rest", LOW50[1], LOW50[0], "Dry rest"),
    ]),
    ("Baobab", "Deciduous: rests leafless indoors in winter", [
        ("sow-any", *ALL_YEAR, "Any time with heat, about 86°F"),
        ("out", *LOW50, "Outdoors, nights above 50°F"),
        ("rest", *WINTER, "Rest"),
    ]),
    ("Coffee", "Indoors all year (RHS H1A); no rest", [
        ("sow", d(12, 25), d(3, 25), "Sow within ~3 months"),
    ]),
    ("Dioscorea", "Rest timing varies: keep it dry whenever it's leafless", [
        ("sow", *SPRING, "Spring (RHS)"),
        ("sow", d(9, 1), d(10, 31), "Sep–Oct (SANBI)"),
        ("out", *LOW50, "Outdoors"),
    ]),
    ("Dragon tree", "Evergreen; no rest", [
        ("sow", *SPRING, "Spring"),
        ("out", *LOW50, "Outdoors"),
    ]),
    ("Gymnocalycium", "Kept dry through its winter rest", [
        ("sow-any", *ALL_YEAR, "Any time with heat, 70–81°F"),
        ("out", *LOW50, "Outdoors"),
        ("rest", *WINTER, "Dry"),
    ]),
    ("Stephania", "Indoors all year; established plants rest when leaves drop", [
        ("sow-any", *ALL_YEAR, "Any time with heat, above 64°F"),
    ]),
    ("Bolivian torch", "Cool, bright and dry in winter; no water or feed", [
        ("sow-any", *ALL_YEAR, "Any time, warm and humid"),
        ("out", LAST_FROST, FIRST_FROST, "Outdoors, between frost dates"),
        ("rest", *WINTER, "Cool, dry"),
    ]),
]

X0, X1 = 238, W - 24
TOP = 134
ROW = 58
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def x(doy):
    return X0 + (doy - 1) / 365 * (X1 - X0)


def text(s, size=13, color=INK, weight="normal", anchor="start", **kw):
    xx, yy = kw["at"]
    return (f'<text x="{xx:.1f}" y="{yy:.1f}" font-size="{size}" fill="{color}" font-weight="{weight}" '
            f'text-anchor="{anchor}">{esc(s)}</text>')


def band(kind, start, end, y, h, label):
    fill = {"sow": SOW, "sow-any": "url(#anytime)", "out": OUTDOOR, "rest": REST}[kind]
    stroke = SOW if kind == "sow-any" else "none"
    spans = [(start, end)] if start <= end else [(start, 365), (1, end)]
    out = []
    for a, b in spans:
        x1, x2 = x(a), x(b + 1)
        out.append(f'<rect x="{x1:.1f}" y="{y}" width="{x2 - x1:.1f}" height="{h}" rx="{h / 2}" '
                   f'fill="{fill}" stroke="{stroke}" stroke-width="1"><title>{esc(label)}</title></rect>')
    # Label inside the widest span if it fits, else just after it.
    a, b = max(spans, key=lambda s: s[1] - s[0])
    x1, x2 = x(a), x(b + 1)
    color = "#ffffff" if kind in ("sow", "out") else INK
    est = len(label) * 6.1 + 12
    if x2 - x1 >= est:
        out.append(text(label, size=11, color=color, weight="600", at=(x1 + 7, y + h - 4.5)))
    return out


def main():
    rows_h = len(PLANTS) * ROW
    legend_y = TOP + rows_h + 34
    height = legend_y + 46
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height}" role="img" aria-labelledby="t d" '
        f"font-family='{FONT}'>",
        '<title id="t">A year of sowing, outdoor time and rest for the eight plants in Lubbock</title>',
        '<desc id="d">Month-by-month bands for each plant showing when to sow, when it can be outdoors, and when it '
        'rests. The same dates, with sources, are in the table under the chart.</desc>',
        '<defs><pattern id="anytime" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
        f'<rect width="8" height="8" fill="{SOW_SOFT}"/><rect width="3" height="8" fill="#ffffff" opacity="0.55"/>'
        '</pattern></defs>',
        f'<rect width="{W}" height="{height}" fill="{BG}"/>',
        text("Lubbock year at a glance", size=22, weight="700", at=(24, 34)),
        text("When to sow, when each plant can live outdoors, and when it rests. Dates come from 1991–2020 NWS normal lows "
             "and frost dates", size=12.5, color=MUTED, at=(24, 56)),
        text("with a 3-in-10 chance of frost beyond them. Not a forecast: use the forecast low to move plants. "
             "Sources are under the chart.", size=12.5, color=MUTED, at=(24, 73)),
    ]
    # Month grid
    for i, m in enumerate(MONTHS):
        a = x(d(i + 1, 1))
        b = x(d(i + 2, 1)) if i < 11 else X1
        if i % 2 == 0:
            parts.append(f'<rect x="{a:.1f}" y="{TOP - 6}" width="{b - a:.1f}" height="{rows_h + 6}" fill="#f2efe6"/>')
        parts.append(text(m, size=12, color=MUTED, anchor="middle", at=((a + b) / 2, TOP - 12)))
    # Frost markers
    for doy, label in ((LAST_FROST, "Last frost date ~Apr 2"), (FIRST_FROST, "First frost date ~Nov 5")):
        xx = x(doy)
        parts.append(f'<line x1="{xx:.1f}" y1="{TOP - 30}" x2="{xx:.1f}" y2="{TOP + rows_h}" stroke="{CLAY}" '
                     'stroke-width="1.5" stroke-dasharray="4 3"/>')
        parts.append(text(label, size=11, color=CLAY, weight="600", anchor="middle", at=(xx, TOP - 34)))
    # Rows
    for r, (name, note, bands) in enumerate(PLANTS):
        y = TOP + r * ROW
        if r:
            parts.append(f'<line x1="24" y1="{y}" x2="{X1}" y2="{y}" stroke="{RULE}"/>')
        parts.append(text(name, size=14.5, weight="700", at=(24, y + 24)))
        # Wrap the note onto two lines under the name.
        words, lines, cur = note.split(), [], ""
        for w in words:
            if len(cur) + len(w) + 1 > 37:
                lines.append(cur)
                cur = w
            else:
                cur = f"{cur} {w}".strip()
        lines.append(cur)
        for k, ln in enumerate(lines[:2]):
            parts.append(text(ln, size=11, color=MUTED, at=(24, y + 40 + k * 13)))
        for kind, a, b, label in bands:
            lane_y = y + 9 if kind.startswith("sow") else y + 31
            parts.extend(band(kind, a, b, lane_y, 17, label))
    # Legend
    items = [("sow", "Sow"), ("sow-any", "Sow any time, with bottom heat"), ("out", "Can be outdoors"),
             ("rest", "Rest: keep dry")]
    lx = 24
    for kind, label in items:
        fill = {"sow": SOW, "sow-any": "url(#anytime)", "out": OUTDOOR, "rest": REST}[kind]
        stroke = f' stroke="{SOW}"' if kind == "sow-any" else ""
        parts.append(f'<rect x="{lx}" y="{legend_y - 11}" width="28" height="13" rx="6.5" fill="{fill}"{stroke}/>')
        parts.append(text(label, size=12.5, color=INK, at=(lx + 36, legend_y)))
        lx += 36 + len(label) * 7 + 30
    parts.append(f'<line x1="{lx}" y1="{legend_y - 12}" x2="{lx}" y2="{legend_y + 3}" stroke="{CLAY}" '
                 'stroke-width="1.5" stroke-dasharray="4 3"/>')
    parts.append(text("Frost date (3-in-10 chance beyond)", size=12.5, color=INK, at=(lx + 9, legend_y)))
    parts.append(text("Rows with no green band stay indoors all year. Spring = March–May; winter = December–February.", size=11.5, color=MUTED,
                      at=(24, legend_y + 26)))
    parts.append("</svg>\n")
    p = OUT / "sowing-calendar.svg"
    p.write_text("".join(parts), encoding="utf-8")
    print("wrote", p)


if __name__ == "__main__":
    main()
