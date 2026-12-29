#!/usr/bin/env python3
"""Build the Plant Killers Club Nursery website.

The site has two parts:
  /index.html         the nursery home page, from home/index.md
  /seed-adventure/    Stephanie's Christmas Seed Adventure, from content/*.md

Each Markdown page is wrapped in an HTML template; static/ (CSS and images)
is copied alongside, and everything is written to public/.

Usage:  python3 build.py
Needs:  Python 3.11+ and the "markdown" package (pip install -r requirements.txt)
"""
import html
import re
import json
import shutil
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
STATIC = ROOT / "static"
HOME = ROOT / "home"
OUT = ROOT / "public"
# Logo files live once, at the repo root; the build copies the ones the
# site uses into public/brand/ (same sub-folders as the source).
BRAND_SRC = ROOT.parent.parent / "plantkillers-logo-assets"
BRAND_DIR = "brand"
BRAND_FILES = [
    "icons/favicon.ico",
    "icons/favicon-16x16.png",
    "icons/favicon-32x32.png",
    "icons/apple-touch-icon.png",
    "icons/android-chrome-192x192.png",
    "icons/android-chrome-512x512.png",
    "icons/maskable-icon-192x192.png",
    "icons/maskable-icon-512x512.png",
    "webp/pkcn-logo-48.webp",
    "webp/pkcn-logo-96.webp",
    "social/og-image-1200x630.png",
]
SITE_URL = "https://www.plantkillersclubnursery.com"
THEME_COLOR = "#2c6302"   # the logo's green

NURSERY_NAME = "Plant Killers Club Nursery"
SITE_NAME = "Stephanie's Christmas Seed Adventure"
# The seed adventure lives in this folder under the site root.
SEED_DIR = "seed-adventure"

HEAD_ICONS = """<link rel="icon" href="{b}/icons/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="{b}/icons/favicon-32x32.png">
<link rel="icon" type="image/png" sizes="16x16" href="{b}/icons/favicon-16x16.png">
<link rel="apple-touch-icon" href="{b}/icons/apple-touch-icon.png">
<link rel="manifest" href="{root}site.webmanifest">
<meta name="theme-color" content="{theme}">"""

HEAD_BRAND = HEAD_ICONS + """
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{nursery}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{site_url}/{brand_dir}/social/og-image-1200x630.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="The Plant Killers Club Nursery logo: a wilting plant in a cracked, skull-shaped pot.">
<meta name="twitter:card" content="summary_large_image">"""

LOGO_IMG = (
    '<img class="logo" src="{b}/webp/pkcn-logo-{s}.webp" '
    'srcset="{b}/webp/pkcn-logo-{s}.webp 1x, {b}/webp/pkcn-logo-{s2}.webp 2x" '
    'width="{s}" height="{s}" alt="">'
)

# Order and labels for the navigation bar. Flat file names (no folders)
# keep links working on Object Storage custom domains.
NAV = [
    ("index", "Overview"),
    ("stephania", "Stephania erecta"),
    ("adenium", "Desert rose"),
    ("dioscorea", "Elephant's foot"),
    ("gymnocalycium", "Paraguayan chin cactus"),
    ("coffee", "Arabica coffee"),
    ("baobab", "African baobab"),
    ("dragon-tree", "Canary Island dragon tree"),
    ("bridgesii", "Bolivian torch"),
]

# Site-wide reference pages, shown as a second row in the header.
RESOURCES = [
    ("pests", "Pests & diseases"),
    ("supplies", "Supplies"),
    ("faq", "FAQ"),
    ("glossary", "Glossary"),
    ("diary", "Growth diary"),
]
PAGES = NAV + RESOURCES

TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<link rel="stylesheet" href="../style.css">
{head_brand}
</head>
<body class="page-{slug}">
<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header">
  <div class="brand-row">
    <a class="logo-link" href="../index.html" aria-label="{nursery} home">{logo}</a>
    <div class="brand-wrap">
      <a class="crumb" href="../index.html">&larr; {nursery}</a>
      <a class="brand" href="index.html">{site}</a>
    </div>
  </div>
  <div class="navs navs-wide">
    <nav aria-label="Plant guides">{nav}</nav>
    <nav aria-label="Grower resources" class="nav-resources">{nav_resources}</nav>
  </div>
  <details class="menu">
    <summary><span class="menu-label">Menu</span><span class="menu-current">{current}</span></summary>
    <div class="navs">
      <nav aria-label="Plant guides">{nav}</nav>
      <nav aria-label="Grower resources" class="nav-resources">{nav_resources}</nav>
    </div>
  </details>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <p>{site} &middot; Growing guides for Lubbock, Texas (USDA zone 7b) &middot; Part of <a href="../index.html">{nursery}</a>.</p>
  {pager}
</footer>
</body>
</html>
"""


def split_front_matter(text, name):
    text = text.replace("\r\n", "\n")
    meta = {}
    if text.startswith("---\n"):
        head, sep, text = text[4:].partition("\n---\n")
        if not sep:
            raise ValueError(
                f"{name}: front matter opens with '---' but is never closed "
                "with a '---' line"
            )
        for line in head.splitlines():
            key, _, value = line.partition(":")
            meta[key.strip()] = value.strip()
    return meta, text


HOME_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<link rel="stylesheet" href="style.css">
{head_brand}
</head>
<body>
<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header">
  <a class="brand-row brand" href="index.html">{logo}<span>{nursery}</span></a>
  <div class="navs">
    <nav aria-label="Site"><a href="index.html" aria-current="page">Home</a><a href="{seed_dir}/index.html">{site}</a></nav>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <p>{nursery} &middot; Lubbock, Texas.</p>
</footer>
</body>
</html>
"""


# The error page can be served at any path, so its links are all absolute.
ERROR_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>404 Not Found | {nursery}</title>
<meta name="robots" content="noindex">
<link rel="stylesheet" href="/style.css">
{head_icons}
</head>
<body>
<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header">
  <a class="brand-row brand" href="/index.html">{logo}<span>{nursery}</span></a>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <p>{nursery} &middot; Lubbock, Texas.</p>
</footer>
</body>
</html>
"""


def _external_link(m):
    """Open external links in a new tab, unless the tag says otherwise."""
    tag = m.group(0)
    if not re.search(r'\shref="https?://', tag):
        return tag
    extra = ""
    if not re.search(r"\starget=", tag):
        extra += ' target="_blank"'
    if not re.search(r"\srel=", tag):
        extra += ' rel="noopener"'
    return tag[:-1] + extra + ">" if extra else tag


def _numbered_footnote_ref(m):
    """Give a footnote reference link an accessible name ("Footnote 3")."""
    tag, num = m.group(1), m.group(2)
    return f'{tag[:-1]} aria-label="Footnote {num}">{num}{m.group(3)}'


def markdown_to_html(body_md):
    body = markdown.markdown(
        body_md,
        extensions=["tables", "sane_lists", "footnotes", "toc"],
        extension_configs={
            # Each claim cites a numbered note; the notes are listed where
            # the page puts this marker (under its "Sources" heading).
            "footnotes": {"PLACE_MARKER": "///SOURCES///", "BACKLINK_TITLE": "Back to text"}
        },
    )
    # Let wide tables scroll sideways on phones. The wrapper is focusable and
    # a named group (not a landmark, so many tables don't clutter landmark navigation), so keyboard and screen-reader users can reach it.
    body = body.replace(
        "<table>",
        '<div class="table-wrap" tabindex="0" role="group" '
        'aria-label="Table (scrolls sideways)"><table>',
    ).replace("</table>", "</table></div>")
    # Column headers get an explicit scope.
    body = re.sub(
        r"<thead>(.*?)</thead>",
        lambda m: "<thead>" + m.group(1).replace("<th>", '<th scope="col">') + "</thead>",
        body,
        flags=re.DOTALL,
    )
    # Footnote links announce themselves to screen readers: the backlink says
    # what it does, and each reference names the note it jumps to.
    body = body.replace(
        '<a class="footnote-backref"',
        '<a class="footnote-backref" aria-label="Back to text"',
    )
    body = re.sub(
        r'(<sup\b[^>]*><a\b[^>]*class="footnote-ref"[^>]*>)(\d+)(</a></sup>)',
        _numbered_footnote_ref,
        body,
    )
    # Images: lazy-load, and make them tap-to-open at full size.
    body = re.sub(r"<p>\s*(<img\b[^>]*?)\s*/?>\s*</p>", _figure, body)
    # External links open in a new tab.
    body = re.sub(r"<a\b[^>]*>", _external_link, body)
    return body


CHART_WIDTHS = (1000, 1400)  # smaller copies made alongside each full-size chart


def webp_size(path):
    """Width and height of a WebP file, read from its header."""
    with path.open("rb") as fh:
        data = fh.read(30)
    if len(data) < 30:
        raise ValueError(f"WebP file too short to have a header: {path}")
    chunk = data[12:16]
    if chunk == b"VP8X":
        return (int.from_bytes(data[24:27], "little") + 1,
                int.from_bytes(data[27:30], "little") + 1)
    if chunk == b"VP8 ":
        return (int.from_bytes(data[26:28], "little") & 0x3FFF,
                int.from_bytes(data[28:30], "little") & 0x3FFF)
    if chunk == b"VP8L":
        bits = int.from_bytes(data[21:25], "little")
        return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
    raise ValueError(f"not a WebP file: {path}")


def _figure(m):
    """Turn a paragraph holding only an image into a tap-to-open figure.

    A WebP chart with smaller copies (name-1000.webp, name-1400.webp) gets a
    srcset, so phones download a smaller file; the link opens the full-size
    original, where the text can be read with pinch-zoom.
    """
    img = m.group(1)
    src_match = re.search(r'\bsrc="([^"]+)"', img)
    if src_match is None:
        return m.group(0)  # an <img> without src: nothing to zoom, leave it
    src = src_match.group(1)
    extra = ' loading="lazy" decoding="async"'
    full = STATIC / "images" / Path(src).name if src.endswith(".webp") else None
    if full is not None and full.exists():
        w, h = webp_size(full)
        stem = src[: -len(".webp")]
        sizes = [(f"{stem}-{cw}.webp", cw) for cw in CHART_WIDTHS
                 if (full.parent / f"{full.stem}-{cw}.webp").exists()]
        if sizes:
            # Only the smaller copies go in the srcset; the full-size file
            # stays the tap-to-zoom link target (see the <a> below).
            srcset = ", ".join(f"{s} {cw}w" for s, cw in sizes)
            small = sizes[0][0]
            img = img.replace(f'src="{src}"', f'src="{small}"')
            # The slot is main's 46rem minus 1rem of padding on each side.
            extra += (f' srcset="{srcset}" sizes="(min-width: 48rem) 44rem, 100vw"'
                      f' width="{w}" height="{h}"')
    hint = ('<figcaption class="zoom-hint">Tap to open full size, '
            "then pinch to zoom.</figcaption>")
    return f'<figure><a href="{src}">{img}{extra}></a>{hint}</figure>'


def head_brand(title, description, url, depth):
    root = "../" * depth
    return HEAD_BRAND.format(
        b=root + BRAND_DIR, root=root, theme=THEME_COLOR, nursery=NURSERY_NAME,
        title=title, description=description, url=url,
        site_url=SITE_URL, brand_dir=BRAND_DIR,
    )


def logo(depth, size, absolute=False):
    b = "/" + BRAND_DIR if absolute else "../" * depth + BRAND_DIR
    return LOGO_IMG.format(b=b, s=size, s2=size * 2)


def render_error(body_html):
    # The source file carries HTML comments for maintainers; they don't
    # belong in the rendered page.
    body_html = re.sub(r"<!--.*?-->", "", body_html, flags=re.DOTALL)
    return ERROR_TEMPLATE.format(
        nursery=NURSERY_NAME,
        head_icons=HEAD_ICONS.format(b="/" + BRAND_DIR, root="/", theme=THEME_COLOR),
        logo=logo(0, 48, absolute=True),
        body=body_html.strip(),
    )


def render_home(text):
    meta, body_md = split_front_matter(text, "home/index.md")
    title = html.escape(meta.get("title", NURSERY_NAME))
    description = html.escape(meta.get("description", ""))
    return HOME_TEMPLATE.format(
        title=title,
        description=description,
        head_brand=head_brand(title, description, f"{SITE_URL}/", 0),
        logo=logo(0, 48),
        nursery=NURSERY_NAME,
        site=SITE_NAME,
        seed_dir=SEED_DIR,
        body=markdown_to_html(body_md),
    )


def render(slug, text):
    meta, body_md = split_front_matter(text, f"content/{slug}.md")
    body = markdown_to_html(body_md)

    current = ' aria-current="page"'
    def links(pages):
        return "".join(
            f'<a href="{s}.html"{current if s == slug else ""}>{html.escape(label)}</a>'
            for s, label in pages
        )

    idx = [s for s, _ in PAGES].index(slug)
    prev_link = (
        f'<a href="{PAGES[idx - 1][0]}.html">&larr; {html.escape(PAGES[idx - 1][1])}</a>' if idx > 0 else "<span></span>"
    )
    next_link = (
        f'<a href="{PAGES[idx + 1][0]}.html">{html.escape(PAGES[idx + 1][1])} &rarr;</a>'
        if idx < len(PAGES) - 1
        else "<span></span>"
    )
    pager = f'<p class="pager">{prev_link}{next_link}</p>'

    title = meta.get("title", SITE_NAME)
    full_title = title if slug == "index" else f"{title} | {SITE_NAME}"
    title = html.escape(full_title)
    description = html.escape(meta.get("description", ""))
    return TEMPLATE.format(
        title=title,
        description=description,
        head_brand=head_brand(title, description, f"{SITE_URL}/{SEED_DIR}/{slug}.html", 1),
        logo=logo(1, 48),
        site=SITE_NAME,
        nursery=NURSERY_NAME,
        nav=links(NAV),
        nav_resources=links(RESOURCES),
        current=html.escape(dict(PAGES)[slug]),
        slug=slug,
        body=body,
        pager=pager,
    )


def write_seo_files():
    """robots.txt and sitemap.xml. No lastmod dates: keeps builds deterministic."""
    (OUT / "robots.txt").write_text(
        "User-agent: *\n"
        "Allow: /\n"
        f"Sitemap: {SITE_URL}/sitemap.xml\n",
        encoding="utf-8",
    )
    # The nursery home page plus every seed adventure page; the 404 page is
    # noindex and stays out.
    locs = [f"{SITE_URL}/"]
    locs += [f"{SITE_URL}/{SEED_DIR}/{slug}.html" for slug, _ in PAGES]
    entries = "".join(f"  <url>\n    <loc>{loc}</loc>\n  </url>\n" for loc in locs)
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{entries}</urlset>\n",
        encoding="utf-8",
    )


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    seed_out = OUT / SEED_DIR
    # The seed adventure gets its own copy of the images; every page shares
    # the one stylesheet at the site root.
    shutil.copytree(STATIC, seed_out, ignore=shutil.ignore_patterns("style.css"))
    shutil.copy2(STATIC / "style.css", OUT / "style.css")
    (OUT / "404.html").write_text(render_error((HOME / "404.html").read_text(encoding="utf-8")), encoding="utf-8")
    for rel in BRAND_FILES:
        dest = OUT / BRAND_DIR / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(BRAND_SRC / rel, dest)
    (OUT / "site.webmanifest").write_text(json.dumps({
        "name": NURSERY_NAME,
        "short_name": "Plant Killers",
        "description": "Growing guides for plants started from seed in Lubbock, Texas.",
        "start_url": "/index.html",
        "display": "browser",
        # Matches --bg in static/style.css.
        "background_color": "#fbfaf6",
        "theme_color": THEME_COLOR,
        "icons": [
            {"src": f"/{BRAND_DIR}/icons/android-chrome-192x192.png", "sizes": "192x192", "type": "image/png"},
            {"src": f"/{BRAND_DIR}/icons/android-chrome-512x512.png", "sizes": "512x512", "type": "image/png"},
            {"src": f"/{BRAND_DIR}/icons/maskable-icon-192x192.png", "sizes": "192x192", "type": "image/png", "purpose": "maskable"},
            {"src": f"/{BRAND_DIR}/icons/maskable-icon-512x512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
        ],
    }, indent=2) + "\n", encoding="utf-8")
    (OUT / "index.html").write_text(render_home((HOME / "index.md").read_text(encoding="utf-8")), encoding="utf-8")
    print("built index.html (nursery home)")
    for slug, _ in PAGES:
        src = CONTENT / f"{slug}.md"
        (seed_out / f"{slug}.html").write_text(render(slug, src.read_text(encoding="utf-8")), encoding="utf-8")
        print(f"built {SEED_DIR}/{slug}.html")
    write_seo_files()
    print("built robots.txt and sitemap.xml")
    print(f"Site written to {OUT}")


if __name__ == "__main__":
    main()
