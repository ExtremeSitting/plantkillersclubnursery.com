# Plant Killers Club Nursery: static site

The website for plantkillersclubnursery.com. It has a nursery home page and, under it, Stephanie's Christmas Seed Adventure: an overview page plus one page per plant and five grower-resource pages. There's no framework and no JavaScript. Every link names its `.html` file, so links work without relying on folder index pages.

| Page | URL |
| --- | --- |
| Nursery home | `/index.html` |
| Seed adventure | `/seed-adventure/index.html`, `/seed-adventure/adenium.html` and so on |
| Error page | `/404.html` (garden image from [HTTP Gardens](https://http.garden/) by Fili, credited on the page) |

```
home/index.md           Markdown source for the nursery home page
content/                Markdown source for the seed adventure pages (edit these)
static/                 style.css and images (growth charts, sowing calendar)
growth-chart-briefs.md  art briefs for redrawing the growth charts
tools/                  make_sowing_calendar.py redraws the calendar SVG;
                        check_redirects.py reports on external links
build.py                turns home/ + content/ + static/ into public/
requirements.txt        pinned Python dependencies (needs Python 3.11+)
public/                 the finished site; this is what gets uploaded
deploy.sh               builds, then uploads public/ to Linode Object Storage
```

To add a new section to the nursery later, give it its own folder under `public/` the way `seed-adventure/` works, and link to it from `home/index.md`.

## 1. Build and preview locally

Needs Python 3.11 or newer.

```bash
pip install -r requirements.txt   # once
python3 build.py
python3 -m http.server -d public 8000
```

Open http://localhost:8000/index.html for the home page and http://localhost:8000/seed-adventure/index.html for the seed adventure.

## 2. Choose the hostname

Linode Object Storage serves a website from a bucket whose name **is** the hostname, and it can't serve a bare (apex) domain. Pick a subdomain:

- `www.yourdomain.com` (then forward `yourdomain.com` to it at your registrar), or
- `seeds.yourdomain.com`

## 3. One-time Linode setup

1. In Cloud Manager, go to **Object Storage → Access Keys → Create Access Key**. Copy the access key and secret.
2. Pick a region whose cluster supports static websites (legacy E0/E1 endpoints, such as `us-east-1`, `us-southeast-1` or `us-ord-1`). The **Create Bucket** screen shows the endpoint type.
3. Install s3cmd (`brew install s3cmd`, `apt install s3cmd` or `pip install s3cmd`) and run `s3cmd --configure`:
   - Access key / secret: from step 1
   - Default region: `US`
   - S3 endpoint: `us-east-1.linodeobjects.com` (use your region)
   - DNS-style bucket template: `%(bucket)s.us-east-1.linodeobjects.com`
   - Use HTTPS: Yes

## 4. Deploy

```bash
chmod +x deploy.sh
./deploy.sh        # defaults: BUCKET=www.plantkillersclubnursery.com REGION=us-ord-1
```

The script builds the site, creates the bucket, turns on website hosting (`index.html` as the index, `404.html` as the error page), and uploads everything as public-read. Run it again whenever you edit `content/`. It only re-uploads changed files and removes deleted ones.

Check the site at the address the script prints, for example
`http://www.yourdomain.com.website-us-east-1.linodeobjects.com/`

## 5. Point your domain

At your DNS provider (Linode DNS Manager, your registrar, or Cloudflare), add:

| Type | Name | Value |
| --- | --- | --- |
| CNAME | `www` | `www.yourdomain.com.website-us-east-1.linodeobjects.com` |

For the bare domain, set up a URL redirect or forward at your registrar from `yourdomain.com` to `https://www.yourdomain.com/index.html`.

DNS changes usually take minutes, sometimes up to a few hours.

## 6. HTTPS

`https://www.plantkillersclubnursery.com/` uses a free Let's Encrypt certificate installed on the bucket. `tools/https-cert.sh` gets it and installs it:

1. Certbot asks Let's Encrypt for a certificate. To prove you control the site, the script uploads a short-lived file to `/.well-known/acme-challenge/` in the bucket, then deletes it.
2. The script uploads the certificate and key to the bucket through the Linode API (`LINODE_TOKEN` needs Object Storage read/write).

```bash
python3 -m pip install --user certbot s3cmd   # once
./tools/https-cert.sh          # renews only when the certificate is within 30 days of expiry
./tools/https-cert.sh --force  # renew now
```

Run it from a shell where direnv has loaded `.envrc`. Everything runs as your user; nothing needs root. Certbot keeps its account key, certificates and logs in `~/.local/share/plantkillersclub-letsencrypt/`. That folder holds the private key: keep it private and out of any repository.

**Renew before the certificate expires.** Certificates last 90 days. Run the script at least every 60 days, or schedule it. Without a renewal, browsers show a security warning on the expiry date.

A reminder is installed as a systemd user timer. Every day at 10:00, `tools/cert-reminder.sh` reads the live certificate's expiry date and shows a desktop notification once 30 or fewer days are left. It uses no keys and needs no root. Manage it with:

```bash
systemctl --user list-timers pkcn-cert-reminder.timer     # next check
systemctl --user disable --now pkcn-cert-reminder.timer   # turn the reminder off
```

The bare domain (`plantkillersclubnursery.com`) is a Namecheap URL redirect, which only works over plain HTTP. `https://plantkillersclubnursery.com` doesn't load.

## Troubleshooting

- **"NoSuchBucket" on your domain:** The bucket name doesn't exactly match the hostname in the browser, or the CNAME points to the wrong region.
- **The domain root (`/`) doesn't load but `/index.html` does:** Some setups don't serve the index document through a custom domain. Point the apex redirect and any links you share at `/index.html`. Every link inside the site already uses explicit file names.
- **CSS not applied:** Re-run `deploy.sh`. It sets the `Content-Type` headers.
