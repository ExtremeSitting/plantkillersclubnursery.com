#!/usr/bin/env python3
"""Report external links that couldn't be verified or that redirect elsewhere.

Report only: always exits 0. For every external link in the built site it
follows redirects and sorts the result into:

  unverified   timeouts, connection errors, HTTP 403/429 and other non-2xx
               answers. The page may be fine in a browser; check it by hand.
  redirected   the link ends up on a different page (a different path, not
               just http->https, www, or a trailing slash). Sites often send
               retired pages to a generic landing page, so review these.
  ok           reached the same page with a 2xx answer.

DOI links are expected to redirect to the publisher and are not flagged.

Usage:  python3 tools/check_redirects.py [public]
In GitHub Actions it also writes a table to the job summary and emits a
warning annotation per finding.
"""
import concurrent.futures
import os
import sys
import urllib.error
import urllib.request
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36"
RESOLVERS = {"doi.org", "dx.doi.org"}
TIMEOUT = 25
# The site's own pages are internal links (checked offline by lychee), not
# external citations; skip them here.
OWN_HOST = "plantkillersclubnursery.com"


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = set()

    def handle_starttag(self, tag, attrs):
        for k, v in attrs:
            if k in ("href", "src") and v and v.startswith(("http://", "https://")):
                self.urls.add(v.split("#")[0])
            elif k == "srcset" and v:
                # Each candidate is "url <descriptor>", comma-separated.
                for candidate in v.split(","):
                    url = candidate.strip().split()[0] if candidate.strip() else ""
                    if url.startswith(("http://", "https://")):
                        self.urls.add(url.split("#")[0])


def is_own(url):
    """True for the site's own pages, with or without www."""
    return urlsplit(url).netloc.lower().removeprefix("www.") == OWN_HOST


def norm(url):
    u = urlsplit(url)
    host = u.netloc.lower().removeprefix("www.")
    path = u.path.rstrip("/")
    for tail in ("/index.html", "/index.htm", "/index.php"):
        path = path.removesuffix(tail)
    return host, path.lower()


# Second-level labels that sit under a country code, as in .co.uk or .ac.za.
# Hosts under these share three labels, not two, before they count as siblings.
SECOND_LEVEL = {"ac", "co", "com", "edu", "gov", "net", "org"}


def site(host):
    """The registrable part of a host: nparks.gov.sg, not gov.sg."""
    labels = host.split(".")
    n = 3 if len(labels) >= 3 and len(labels[-1]) == 2 and labels[-2] in SECOND_LEVEL else 2
    return labels[-n:]


def check(url):
    """Fetch url, retrying once after a timeout or server error."""
    result = fetch(url)
    if result[1] == "unverified" and (result[2].startswith("HTTP 5") or not result[2].startswith("HTTP")):
        result = fetch(url)
    return result


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,application/pdf,*/*"})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            r.read(512)
            final, code = r.geturl(), r.status
    except urllib.error.HTTPError as e:
        return url, "unverified", f"HTTP {e.code}", e.geturl() or url
    except Exception as e:  # timeouts, DNS, TLS
        return url, "unverified", type(e).__name__, url
    if not 200 <= code < 300:
        return url, "unverified", f"HTTP {code}", final
    (h1, p1), (h2, p2) = norm(url), norm(final)
    if h1 in RESOLVERS or (h1, p1) == (h2, p2):
        return url, "ok", f"HTTP {code}", final
    if p1 == p2 and site(h1) == site(h2):
        return url, "ok", f"HTTP {code}", final  # same path on a sibling host, e.g. www3.
    return url, "redirected", f"HTTP {code}", final


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else "public")
    urls = set()
    for f in root.rglob("*.html"):
        p = Links()
        p.feed(f.read_text(encoding="utf-8"))
        urls |= p.urls
    urls = {u for u in urls if not is_own(u)}
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        results = sorted(ex.map(check, sorted(urls)), key=lambda r: (r[1], r[0]))
    groups = {k: [r for r in results if r[1] == k] for k in ("unverified", "redirected", "ok")}
    print(f"{len(urls)} external links: {len(groups['ok'])} ok, "
          f"{len(groups['redirected'])} redirected to a different page, {len(groups['unverified'])} unverified")
    gha = os.environ.get("GITHUB_ACTIONS") == "true"
    lines = ["## External citations", "",
             f"{len(urls)} links: {len(groups['ok'])} ok, {len(groups['redirected'])} redirected to a different page "
             f"(review), {len(groups['unverified'])} unverified (check in a browser).", ""]
    for kind, title in (("redirected", "Redirected to a different page"), ("unverified", "Unverified")):
        if not groups[kind]:
            continue
        lines += [f"### {title}", "", "| Link | Result | Ends at |", "| --- | --- | --- |"]
        for url, _, why, final in groups[kind]:
            print(f"  {kind:10} {why:22} {url}" + (f"\n             -> {final}" if final != url else ""))
            lines.append(f"| {url} | {why} | {final if final != url else ''} |")
            if gha:
                msg = f"{why}: {url}" + (f" now ends at {final}" if final != url else "")
                print(f"::warning title=Citation {kind}::{msg}")
        lines.append("")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
