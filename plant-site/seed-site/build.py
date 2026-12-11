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

HEAD_BRAND = """<link rel="icon" href="{b}/icons/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="{b}/icons/favicon-32x32.png">
<link rel="icon" type="image/png" sizes="16x16" href="{b}/icons/favicon-16x16.png">
<link rel="apple-touch-icon" href="{b}/icons/apple-touch-icon.png">
<link rel="manifest" href="{root}site.webmanifest">
<meta name="theme-color" content="{theme}">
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
    ("stephania", "Stephania"),
    ("adenium", "Adenium"),
    ("dioscorea", "Dioscorea"),
    ("gymnocalycium", "Gymnocalycium"),
    ("coffee", "Coffee"),
    ("baobab", "Baobab"),
    ("dragon-tree", "Dragon tree"),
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
<link rel="stylesheet" href="style.css">
{head_brand}
</head>
<body>
<header class="site-header">
  <div class="brand-row">
    <a class="logo-link" href="../index.html" aria-label="{nursery} home">{logo}</a>
    <div class="brand-wrap">
      <a class="crumb" href="../index.html">&larr; {nursery}</a>
      <a class="brand" href="index.html">{site}</a>
    </div>
  </div>
  <div class="navs">
    <nav aria-label="Plant guides">{nav}</nav>
    <nav aria-label="Grower resources" class="nav-resources">{nav_resources}</nav>
  </div>
</header>
<main>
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
<header class="site-header">
  <a class="brand-row brand" href="index.html">{logo}<span>{nursery}</span></a>
  <div class="navs">
    <nav aria-label="Site"><a href="index.html" aria-current="page">Home</a><a href="{seed_dir}/index.html">{site}</a></nav>
  </div>
</header>
<main>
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
    body = re.sub(
        r'<img alt="([^"]*)" src="([^"]+)" />',
        r'<figure><a href="\2"><img alt="\1" src="\2" loading="lazy"></a></figure>',
        body,
    )
    # External links open in a new tab.
    body = re.sub(
        r'<a href="(https?://[^"]+)">',
        r'<a href="\1" target="_blank" rel="noopener">',
        body,
    )
    return body


def head_brand(title, description, url, depth):
    root = "../" * depth
    return HEAD_BRAND.format(
        b=root + BRAND_DIR, root=root, theme=THEME_COLOR, nursery=NURSERY_NAME,
        title=title, description=description, url=url,
        site_url=SITE_URL, brand_dir=BRAND_DIR,
    )


def logo(depth, size):
    return LOGO_IMG.format(b="../" * depth + BRAND_DIR, s=size, s2=size * 2)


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
        body=body,
        pager=pager,
    )


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    seed_out = OUT / SEED_DIR
    # The seed adventure gets its own copy of the CSS and images, so its
    # relative links work unchanged inside its folder.
    shutil.copytree(STATIC, seed_out, ignore=shutil.ignore_patterns("404.html"))
    # Site root: shared stylesheet, error page and the nursery home page.
    shutil.copy2(STATIC / "style.css", OUT / "style.css")
    shutil.copy2(STATIC / "404.html", OUT / "404.html")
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
