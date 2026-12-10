#!/usr/bin/env bash
# Get or renew the Let's Encrypt certificate for www.plantkillersclubnursery.com
# and install it on the Linode Object Storage bucket.
#
# Run it from a shell where direnv has loaded ../../../.envrc (it needs
# LINODE_TOKEN, AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY and S3CMD_CONFIG):
#
#   ./tools/https-cert.sh            # get a certificate, or renew one due within 30 days
#   ./tools/https-cert.sh --force    # renew now regardless
#
# It runs as your normal user. Certbot keeps its account, keys and certificates in
#   ~/.local/share/plantkillersclub-letsencrypt   (private: never commit or share it)
# The certificate lasts 90 days, so run this at least every 60 days (see README.md).
set -euo pipefail

DOMAIN="www.plantkillersclubnursery.com"
export BUCKET="$DOMAIN"
export REGION="us-ord-1"
export S3="s3cmd --host=${REGION}.linodeobjects.com --host-bucket=%(bucket)s.${REGION}.linodeobjects.com"
STATE="${XDG_DATA_HOME:-$HOME/.local/share}/plantkillersclub-letsencrypt"
API="https://api.linode.com/v4/object-storage/buckets/${REGION}/${BUCKET}/ssl"
HERE="$(cd "$(dirname "$0")" && pwd)"
export PATH="$HOME/.local/bin:$PATH"

for v in LINODE_TOKEN AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY; do
  [[ -n "${!v:-}" ]] || { echo "$v is not set. Load the project's .envrc first (direnv allow)." >&2; exit 1; }
done
command -v certbot >/dev/null || { echo "certbot not found: python3 -m pip install --user certbot" >&2; exit 1; }
command -v s3cmd >/dev/null   || { echo "s3cmd not found: python3 -m pip install --user s3cmd" >&2; exit 1; }

renew_flag="--keep-until-expiring"
[[ "${1:-}" == "--force" ]] && renew_flag="--force-renewal"

mkdir -p "$STATE"
chmod 700 "$STATE"

echo "==> Requesting certificate for $DOMAIN (HTTP-01 challenge through the bucket)"
certbot certonly --non-interactive --agree-tos --register-unsafely-without-email \
  --config-dir "$STATE/config" --work-dir "$STATE/work" --logs-dir "$STATE/logs" \
  --manual --preferred-challenges http \
  --manual-auth-hook "$HERE/acme-http-hook.sh auth" \
  --manual-cleanup-hook "$HERE/acme-http-hook.sh cleanup" \
  --key-type rsa --rsa-key-size 2048 \
  $renew_flag -d "$DOMAIN"

live="$STATE/config/live/$DOMAIN"
fingerprint="$(openssl x509 -in "$live/cert.pem" -noout -fingerprint -sha256)"
installed="$STATE/installed-fingerprint"
if [[ -f "$installed" && "$(cat "$installed")" == "$fingerprint" ]] && [[ "$renew_flag" != "--force-renewal" ]]; then
  echo "==> Bucket already has this certificate; nothing to upload."
  exit 0
fi

# Pass the token through a private header file, not the command line.
hdr="$(mktemp)"
trap 'rm -f "$hdr"' EXIT
chmod 600 "$hdr"
printf 'Authorization: Bearer %s\n' "$LINODE_TOKEN" > "$hdr"

echo "==> Installing certificate on the bucket"
# Linode replaces a certificate by deleting the old one first.
if curl -sf -H @"$hdr" "$API" | jq -e '.ssl == true' >/dev/null; then
  curl -sf -X DELETE -H @"$hdr" "$API" >/dev/null
fi
jq -n --rawfile c "$live/fullchain.pem" --rawfile k "$live/privkey.pem" \
  '{certificate: $c, private_key: $k}' \
  | curl -sf -X POST -H @"$hdr" -H "Content-Type: application/json" --data @- "$API" >/dev/null \
  || { echo "Upload failed. The token needs Object Storage read/write scope." >&2; exit 1; }
printf '%s' "$fingerprint" > "$installed"

echo "==> Done. Expires: $(openssl x509 -in "$live/cert.pem" -noout -enddate | cut -d= -f2)"
echo "    Check: curl -I https://$DOMAIN/"
