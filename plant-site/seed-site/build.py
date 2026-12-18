#!/usr/bin/env python3
"""Build the Plant Killers Club Nursery website.

The site has two parts:
  /index.html         the nursery home page, from home/index.md
  /seed-adventure/    Stephanie's Christmas Seed Adventure, from content/*.md

Each Markdown page is wrapped in an HTML template; static/ (CSS and images)
is copied alongside, and everything is written to public/.

Usage:  python3 build.py
Needs:  Python 3.8+ and the "markdown" package (pip install markdown)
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


def split_front_matter(text):
    text = text.replace("\r\n", "\n")
    meta = {}
    if text.startswith("---\n"):
        head, _, text = text[4:].partition("\n---\n")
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
    # Let wide tables scroll sideways on phones.
    body = body.replace("<table>", '<div class="table-wrap"><table>').replace(
        "</table>", "</table></div>"
    )
    # Images: lazy-load, and make them tap-to-open at full size.
    body = re.sub(r"<p>\s*(<img\b[^>]*?)\s*/?>\s*</p>", _figure, body)
    # External links open in a new tab.
    body = re.sub(
        r'<a href="(https?://[^"]+)">',
        r'<a href="\1" target="_blank" rel="noopener">',
        body,
    )
    return body


CHART_WIDTHS = (1000, 1400)  # smaller copies made alongside each full-size chart


def webp_size(path):
    """Width and height of a WebP file, read from its header."""
    data = path.read_bytes()[:30]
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
    src = re.search(r'\bsrc="([^"]+)"', img).group(1)
    extra = ' loading="lazy" decoding="async"'
    full = STATIC / "images" / Path(src).name if src.endswith(".webp") else None
    if full is not None and full.exists():
        w, h = webp_size(full)
        stem = src[: -len(".webp")]
        sizes = [(f"{stem}-{cw}.webp", cw) for cw in CHART_WIDTHS
                 if (full.parent / f"{full.stem}-{cw}.webp").exists()]
        if sizes:
            srcset = ", ".join(f"{s} {cw}w" for s, cw in sizes) + f", {src} {w}w"
            small = sizes[0][0]
            img = img.replace(f'src="{src}"', f'src="{small}"')
            extra += (f' srcset="{srcset}" sizes="(min-width: 48rem) 46rem, 100vw"'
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
    return ERROR_TEMPLATE.format(
        nursery=NURSERY_NAME,
        head_icons=HEAD_ICONS.format(b="/" + BRAND_DIR, root="/", theme=THEME_COLOR),
        logo=logo(0, 48, absolute=True),
        body=body_html.strip(),
    )


def render_home(text):
    meta, body_md = split_front_matter(text)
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
    meta, body_md = split_front_matter(text)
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
        "start_url": "/index.html",
        "display": "browser",
        "background_color": "#ffffff",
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
    print(f"Site written to {OUT}")


if __name__ == "__main__":
    main()
