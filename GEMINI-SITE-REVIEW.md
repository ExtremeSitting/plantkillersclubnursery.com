# Plant Killers Club Nursery — Code & Content Review

Reviewed December 11, 2026 (against commit `5419207`, following the updates from `3fc93ac` / [SITE-REVIEW.md](SITE-REVIEW.md)).

## What's already working well

- **Citation rigor and transparency:** Backing every factual claim with university extension, Kew, RHS, SANBI, or peer-reviewed sources—and openly noting where sources disagree or are thin (e.g., *Stephania* seedlings)—is genuinely helpful.
- **Lubbock-specific tailoring:** Incorporating City of Lubbock 2025 water-quality data, NWS 1991–2020 daily normal lows, wind/hail warnings, and USDA zone 7b makes the guides immediately actionable.
- **Lean, durable static architecture:** Zero-JS HTML/CSS, scale-annotated custom SVGs, clear safety callouts with poison-control numbers, a printable growth diary, and playful branding ("Plant Killers Club Nursery" and [404.html](plant-site/seed-site/static/404.html)).

---

## 1. Content bugs & missed updates

1. **Wrong seed count claim on Gymnocalycium:** [gymnocalycium.md](plant-site/seed-site/content/gymnocalycium.md#L7) states *"It is the most numerous seed in the collection (20 seeds)."* According to [content/index.md](plant-site/seed-site/content/index.md#L17-L20), Arabica coffee has **30 seeds**, and dragon tree is tied at 20.
2. **"Both packets" leftover on Adenium:** [adenium.md](plant-site/seed-site/content/adenium.md#L7) says *"This page covers both packets: 'Black God' (5 seeds) and the black-skin form (10 seeds)."* Per [content/index.md](plant-site/seed-site/content/index.md#L14-L15), that is **3 packets across 2 seed lots** (`5 × 1` and `5 × 2`).
3. **Stale dragon tree IUCN status in the glossary:** [dragon-tree.md](plant-site/seed-site/content/dragon-tree.md#L7) was updated to **Endangered**, but [glossary.md](plant-site/seed-site/content/glossary.md#L143) still says *"The dragon tree is listed as Vulnerable"* (citing the 2019 paper), and [glossary.md](plant-site/seed-site/content/glossary.md#L277) still has a `Vulnerable` entry instead of `Endangered`.
4. **Additional glossary cleanups in [glossary.md](plant-site/seed-site/content/glossary.md):**
   - **Alkaline** ([L17](plant-site/seed-site/content/glossary.md#L17)) says *"Hard tap water is alkaline"*, which blurs the hardness vs. alkalinity vs. pH distinction carefully laid out in [supplies.md](plant-site/seed-site/content/supplies.md#L51-L63).
   - **Arabica** ([L25](plant-site/seed-site/content/glossary.md#L25)) mentions only the 2020 study, whereas [coffee.md](plant-site/seed-site/content/coffee.md#L28) also includes the 2024 genome study.
   - **Field number** ([L99](plant-site/seed-site/content/glossary.md#L99)) is missing a citation footnote.
   - Three entries are out of alphabetical order: `Froghopper` after `Frost date` ([L103-L105](plant-site/seed-site/content/glossary.md#L103-L105)), `Full sun` after `Fungus gnats` ([L109-L111](plant-site/seed-site/content/glossary.md#L109-L111)), and `Pot-bound` after `Potassium` ([L199-L201](plant-site/seed-site/content/glossary.md#L199-L201)).
5. **Water summary wording in [supplies.md](plant-site/seed-site/content/supplies.md#L44):** The "Feeding and water" table still says *"Lubbock tap water is hard"* without mentioning high alkalinity, even though the section right below focuses on alkalinity.
6. **Internal changelog note on the gift overview:** [content/index.md](plant-site/seed-site/content/index.md#L112-L114) (*"The drawn growth-stage strips and sowing chart from earlier versions of this site have been removed..."*) breaks the fourth wall for a first-time gift recipient. Keep the note about the charts, photo reference links, and biweekly diary photos, and drop the version history.

---

## 2. Gift experience & beginner usability

1. **Add a personal Christmas greeting:** Neither [home/index.md](plant-site/seed-site/home/index.md) nor [content/index.md](plant-site/seed-site/content/index.md) includes a warm holiday welcome for Stephanie. Adding a short 2–3 sentence personal note at the top of the Seed Adventure overview would make it feel immediately like a gift rather than only a reference manual.
2. **Add a "Christmas week action plan" near the top of [content/index.md](plant-site/seed-site/content/index.md):** Opening 14 packets of 7 very different species can be intimidating. Group them up front into three clear buckets:
   - **Sow soon (or refrigerate):** *Coffee* loses viability after ~3 months unless stored cool and humid. Surface the refrigerator-storage tip from [coffee.md](plant-site/seed-site/content/coffee.md#L47) on the overview page in case supplies aren't ready on Christmas Day.
   - **Sow any time with a heat mat and grow light:** *Gymnocalycium* (fastest win at 7–14 days), *Baobab*, and *Stephania* (longest wait—up to 5 months).
   - **Hold until spring / warm weather:** *Dragon tree*, *Dioscorea*, and *Adenium*—plus a brief note on storing waiting seed packets (cool, dry, dark; currently only baobab and coffee cover seed storage).
3. **Simplify the shopping list in [supplies.md](plant-site/seed-site/content/supplies.md):** Listing 7 distinct mixes, 7–8 substrate ingredients, and 4 fertilizers accurately mirrors the individual sources, but can look daunting. Add a short *"Minimum starter kit"* callout explaining how 2–3 base ingredients and 1–2 fertilizers cover nearly everything.
4. **Clarify a few beginner stumbling blocks on plant pages:**
   - [dragon-tree.md](plant-site/seed-site/content/dragon-tree.md#L42): Step 1 says *"Remove all the fruit pulp"*—clarify *(if any remains; purchased seeds are usually already cleaned)* so a beginner doesn't try to peel bare seeds.
   - [dioscorea.md](plant-site/seed-site/content/dioscorea.md#L50): *"covering them with no more than 4–5 cm (about 2 in)"* is SANBI's upper bound, not a target depth—add a brief note that a shallow covering is safer for small winged seeds.
   - [adenium.md](plant-site/seed-site/content/adenium.md#L97): *"Mind the graft"* can confuse someone growing exclusively from seed; consider folding it under the Grafting bullet below.
   - [faq.md](plant-site/seed-site/content/faq.md#L11-L17) & [L35-L40](plant-site/seed-site/content/faq.md#L35-L40): *"My seeds haven't sprouted"* omits *Dioscorea* (and *Dragon tree*'s expected wait), and *"When should I repot?"* omits *Dioscorea* (even though [dioscorea.md](plant-site/seed-site/content/dioscorea.md#L54) notes potting into a 9 cm pot at ~1 year), *Baobab*, and *Dragon tree*.
   - **Real photos:** Consider linking to the photo references closer to the top of each plant page—or embedding one CC-licensed real photo per species with attribution—so Stephanie can immediately see what mature plants look like alongside the schematic growth charts.
   - **In-page jump links on plant guides:** Each plant page has 14–16 `h2` sections, and [build.py](plant-site/seed-site/build.py#L175) already loads the `toc` extension. Adding a compact jump bar (e.g., *Germination · Lubbock care · Seasonal table · Troubleshooting*) makes repeat reference much faster.
   - **Template consistency:** [gymnocalycium.md](plant-site/seed-site/content/gymnocalycium.md#L53-L55) and [dragon-tree.md](plant-site/seed-site/content/dragon-tree.md#L48-L50) each have a one-sentence `## Growth stages` section that the other guides omit; those could fold cleanly into `Growing it in Lubbock` or `Tips and tricks`.

---

## 3. Code, SVG, HTML/CSS & accessibility improvements

1. **Text overlap & band collision in [sowing-calendar.svg](plant-site/seed-site/static/images/sowing-calendar.svg) / [make_sowing_calendar.py](plant-site/seed-site/tools/make_sowing_calendar.py):**
   - On the **Adenium** row, the wrapped note `"Dry rest from nights below 50°F until"` (37-character wrap at [L153](plant-site/seed-site/tools/make_sowing_calendar.py#L153)) extends past `X0 = 238` and overlaps the `"Dry rest"` band label in January. Reduce the wrap width to ~32 characters or increase `X0`.
   - On Adenium ([L47-L48](plant-site/seed-site/tools/make_sowing_calendar.py#L47-L48)), `Outdoors` ends on `LOW50[1]` (inclusive via `x(b + 1)` → `814.2`) while `Dry rest` begins on `LOW50[1]` (`812.2`), causing a 2 px overlap at October 12.
2. **Invalid HTML5 (`<p><figure>...</figure></p>`) and brittle regex in [build.py](plant-site/seed-site/build.py#L187-L197):**
   - Python-Markdown wraps standalone images in `<p><img ... /></p>`. Replacing only the `<img>` tag with `<figure>...</figure>` outputs `<p><figure>...</figure></p>`, which is invalid HTML5 and leaves stray empty `<p></p>` elements. Match `<p><img ... /></p>` (or use a small Markdown treeprocessor) and avoid relying on exact `alt`-before-`src` attribute order.
   - `split_front_matter` ([L134-L141](plant-site/seed-site/build.py#L134-L141)) assumes LF-only line endings (`---\n`) and doesn't strip optional YAML quotes.
   - `style.css` is copied twice (`public/style.css` and `public/seed-adventure/style.css` at [L276-L278](plant-site/seed-site/build.py#L276-L278)), even though `seed-adventure/` already links `../brand/...` and `../index.html`. Linking `../style.css` eliminates the duplicate file and simplifies [deploy.sh](plant-site/seed-site/deploy.sh#L47-L49).
   - Generate [404.html](plant-site/seed-site/static/404.html) in [build.py](plant-site/seed-site/build.py) so its header, icons, manifest link, and footer stay in sync with the rest of the site (it is currently missing the 16×16 favicon, webmanifest link, and footer).
3. **Sticky header occludes anchor targets in [style.css](plant-site/seed-site/static/style.css#L150-L153):**
   - On desktop (`>= 900px`), `.site-header` is `position: sticky; top: 0;`, so jumping to glossary letters, `#water-tap-rainwater-and-ro-di`, or footnote backlinks scrolls the target underneath the header. Add `scroll-margin-top: 6.5rem;` for `h2, h3, [id]` inside `@media (min-width: 900px)`.
4. **Mobile navigation footprint:** The header's 13 pill links wrap onto 4–5 lines on phones. Using a pure-HTML `<details>` toggle (or compact scrollable strip) on small viewports keeps content above the fold without adding JavaScript.
5. **Printable Growth Diary layout ([style.css](plant-site/seed-site/static/style.css#L155-L167), [diary.md](plant-site/seed-site/content/diary.md)):**
   - The diary tables have 7–8 columns; printed in portrait at `12pt`, each column is under an inch wide and cramped for handwriting. Consider `@page { size: landscape; }` (or smaller print table text around `9pt` and section page breaks). Also merge the duplicate `@media print` blocks ([L155](plant-site/seed-site/static/style.css#L155) and [L228](plant-site/seed-site/static/style.css#L228)).
6. **Accessibility & metadata quick wins:**
   - [faq.md](plant-site/seed-site/content/faq.md#L7) jumps directly from `h1` to `h3`, skipping `h2`; promote the questions to `##` (or group under `##` headings).
   - Add a visually-hidden-until-focused `<a class="skip-link" href="#main">Skip to content</a>` before the 14-link header in [build.py](plant-site/seed-site/build.py#L109-L122).
   - Add general `:focus-visible` styles for links and nav pills in [style.css](plant-site/seed-site/static/style.css) (currently only logo links have explicit `:focus-visible` outlines).
   - Add `<link rel="canonical" href="{url}">` alongside `og:url` in [build.py](plant-site/seed-site/build.py#L52-L67).

---

## 4. Hosting, deploy scripts & CI polish

1. **Remaining hosting items from [SITE-REVIEW.md](SITE-REVIEW.md#L10):** If not yet resolved out-of-band, HTTP `www` serving directly (instead of redirecting to HTTPS), bare `https://plantkillersclubnursery.com` timing out, and missing pages returning HTTP 403 instead of 404 remain worth fixing. Placing Cloudflare's free tier in front of the bucket resolves all three and eliminates manual 90-day Let's Encrypt renewals.
2. **Certificate renewal safety in [tools/https-cert.sh](plant-site/seed-site/tools/https-cert.sh#L60-L69):**
   - Validate that `$live/fullchain.pem` and `$live/privkey.pem` exist and are non-empty *before* calling `DELETE` on the active Linode bucket certificate; otherwise a failed `POST` leaves the site without TLS.
   - Consider registering an email with Certbot (instead of `--register-unsafely-without-email` at [L38](plant-site/seed-site/tools/https-cert.sh#L38)) as a fallback expiry alert if the local systemd desktop timer stops running.
3. **Shell quoting & caching in [deploy.sh](plant-site/seed-site/deploy.sh):**
   - `$S3` is expanded unquoted in [deploy.sh](plant-site/seed-site/deploy.sh#L25-L55) and [tools/acme-http-hook.sh](plant-site/seed-site/tools/acme-http-hook.sh#L17-L28); prefer a bash array `S3=(s3cmd ...)` with `"${S3[@]}"` (or a helper function).
   - Set explicit `Cache-Control` headers on upload (short TTL for `.html`, longer TTL for `.svg`/`.webp`/`.png`/`.css`) to improve repeat load speed and avoid stale page caching.
4. **CI external-link double fetch in [check.yml](.github/workflows/check.yml#L57-L67):**
   - Running both online `lychee` and [check_redirects.py](plant-site/seed-site/tools/check_redirects.py) fetches every external URL twice per push, increasing bot-blocking/403 risk. Consider letting `check_redirects.py` own external checks while keeping offline `lychee` as the internal-link gate.
   - In [tools/check_redirects.py](plant-site/seed-site/tools/check_redirects.py#L69), `h1.split(".")[-2:] == h2.split(".")[-2:]` treats unrelated domains sharing a two-part public suffix (e.g., `.org.uk`, `.co.uk`, `.ac.za`) as sibling hosts if their paths match.
