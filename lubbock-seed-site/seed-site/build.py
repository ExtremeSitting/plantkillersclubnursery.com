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
import shutil
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
STATIC = ROOT / "static"
HOME = ROOT / "home"
OUT = ROOT / "public"

NURSERY_NAME = "Plant Killers Club Nursery"
SITE_NAME = "Stephanie's Christmas Seed Adventure"
# The seed adventure lives in this folder under the site root.
SEED_DIR = "seed-adventure"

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
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Ctext y='.9em' font-size='90'%3E%F0%9F%8C%B1%3C/text%3E%3C/svg%3E">
</head>
<body>
<header class="site-header">
  <div class="brand-wrap">
    <a class="crumb" href="../index.html">&larr; {nursery}</a>
    <a class="brand" href="index.html">{site}</a>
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
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Ctext y='.9em' font-size='90'%3E%F0%9F%AA%B4%3C/text%3E%3C/svg%3E">
</head>
<body>
<header class="site-header">
  <a class="brand" href="index.html">{nursery}</a>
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


def render_home(text):
    meta, body_md = split_front_matter(text)
    return HOME_TEMPLATE.format(
        title=html.escape(meta.get("title", NURSERY_NAME)),
        description=html.escape(meta.get("description", "")),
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
    return TEMPLATE.format(
        title=html.escape(full_title),
        description=html.escape(meta.get("description", "")),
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
    (OUT / "index.html").write_text(render_home((HOME / "index.md").read_text(encoding="utf-8")), encoding="utf-8")
    print("built index.html (nursery home)")
    for slug, _ in PAGES:
        src = CONTENT / f"{slug}.md"
        (seed_out / f"{slug}.html").write_text(render(slug, src.read_text(encoding="utf-8")), encoding="utf-8")
        print(f"built {SEED_DIR}/{slug}.html")
    print(f"Site written to {OUT}")


if __name__ == "__main__":
    main()
