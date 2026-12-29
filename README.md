# plantkillersclubnursery.com

Source for the Plant Killers Club Nursery website: a small nursery home page with **Stephanie's Christmas Seed Adventure** under it. The adventure is a cited growing guide for eight species started from seed in Lubbock, Texas.

- Live site: https://www.plantkillersclubnursery.com/
- Hosting: a static website bucket on Linode Object Storage (`www.plantkillersclubnursery.com`, region `us-ord-1`)
- DNS: Namecheap. `www` is a CNAME to the bucket's website endpoint, and the bare domain redirects to `www` (over HTTP only).
- HTTPS: a Let's Encrypt certificate on `www`, uploaded to the bucket through the Linode API
- Missing pages: the bucket isn't publicly listable, by design, so a path that isn't there answers **HTTP 403** with the custom 404 page's body.

## Layout

```
.
├── README.md               this file
├── .envrc.example          template for .envrc (credentials; .envrc is git-ignored)
├── s3cfg.example           template for s3cfg (s3cmd config; s3cfg is git-ignored)
├── plantkillers-logo-assets/  logo files the site uses; build.py copies them to public/brand/
└── plant-site/seed-site/
    ├── README.md           full build, deploy, DNS and HTTPS instructions
    ├── build.py            Markdown → public/ (static HTML, no JavaScript)
    ├── deploy.sh           build, then sync public/ to the bucket
    ├── home/               nursery home page and 404 page sources
    ├── content/            seed adventure page sources (one .md per page)
    ├── static/             style.css, images
    └── tools/              sowing-calendar generator, check_redirects.py (external link report), certificate scripts, renewal reminder
```

Not tracked (see `.gitignore`): `.envrc`, `s3cfg`, the generated `public/` folder, `saved sources/` (third-party pages and PDFs kept locally for fact-checking), and the original `.zip` upload.

## First-time setup

Requires Python 3.11 or newer (`plant-site/seed-site/requirements.txt` pins a `markdown` that needs it).

```bash
python3 -m pip install --user -r plant-site/seed-site/requirements.txt s3cmd certbot   # tools go to ~/.local/bin
cp .envrc.example .envrc     # then fill in the Linode token and Object Storage keys
cp s3cfg.example s3cfg       # no secrets in it; keys come from the environment
direnv allow                 # or: source .envrc
```

## Everyday commands

Run these from `plant-site/seed-site/` with `.envrc` loaded:

| Task | Command |
| --- | --- |
| Build | `python3 build.py` |
| Preview | `python3 -m http.server -d public 8000`, then open http://localhost:8000/index.html |
| Redraw the sowing calendar | `python3 tools/make_sowing_calendar.py` (the growth charts are raster art in `static/images`, each with 1000 and 1400 px copies) |
| Deploy | `./deploy.sh` |
| Renew HTTPS certificate | `./tools/https-cert.sh` (add `--force` to renew early). It checks the new certificate and key before changing the bucket, retries the upload, and puts the previous certificate back if the upload still fails. |

A systemd user timer (`pkcn-cert-reminder.timer`) runs `tools/cert-reminder.sh` daily and shows a desktop notification when the live certificate has 30 days or fewer left. It only reminds you; it does not renew.

`deploy.sh` syncs with `--delete-removed`, so the bucket is **deploy-owned**: anything in the bucket that isn't in `public/` is deleted on the next deploy. For the same reason, don't run a deploy while `tools/https-cert.sh` is renewing the certificate — the renewal uploads a short-lived ACME challenge file to the bucket, and a concurrent deploy would delete it mid-flight. Run the two one at a time.

## CI/CD (GitHub Actions)

| Workflow | Runs on | What it does |
| --- | --- | --- |
| [Check](.github/workflows/check.yml) | pushes to `main` and pull requests | builds the site; fails if the sowing-calendar SVG is stale or any internal link or anchor is broken; reports (without failing) dead external links, citations it couldn't verify (timeouts, HTTP 403), and citations that now redirect to a different page; shellchecks the scripts; uploads the built site as a downloadable artifact |
| [Deploy](.github/workflows/deploy.yml) | manual only, on `main`: Actions tab → Deploy → Run workflow, or `gh workflow run deploy.yml --ref main` | builds and uploads to the bucket with `SKIP_BUCKET_SETUP=1`, then checks the live site returns 200 and serves `style.css` and `index.html` with the right content types and cache headers |

One-time setup:

1. In Linode Cloud Manager → Object Storage → Access Keys, create a key with **limited access**: read/write on `www.plantkillersclubnursery.com` only.
2. In GitHub → repo Settings → Environments, create an environment named `production`. Optional: add yourself as a required reviewer to approve each deploy.
3. In that environment, add secrets `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` with the new key's values.

Certificate renewal stays manual (see above). CI never sees the Linode API token.

## Content rules

Every factual claim on the site carries a footnote to a reputable source (university extension services, Kew, SANBI, RHS, the City of Lubbock water reports, CDC/WHO/HRSA for health). Keep it that way: when you add or change a claim, add or update its footnote in the same `.md` file.

See [plant-site/seed-site/README.md](plant-site/seed-site/README.md) for the full instructions.

## License

- **Code** (scripts and build tooling): [MIT](LICENSE), © 2026 Plant Killers Club Nursery.
- **Content** (the site's pages, glossary and growth-chart images): [CC BY 4.0](LICENSE-CONTENT). Reuse it freely, including commercially, with credit to Plant Killers Club Nursery and a link to https://www.plantkillersclubnursery.com/.

The nursery's name and logo (`plantkillers-logo-assets/`) aren't covered by either license: all rights reserved.

Third-party material isn't covered. That includes the HTTP Gardens image shown on the 404 page (loaded from https://http.garden/, by Fili) and the cited sources themselves.
