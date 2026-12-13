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

live="$STATE/config/live/$DOMAIN"
installed="$STATE/installed-fingerprint"
# A private copy of the certificate and key that are on the bucket now, so a
# failed upload can put them back.
previous="$STATE/installed-cert"
mkdir -p "$previous"
chmod 700 "$previous"
fingerprint_of() { openssl x509 -in "$1" -noout -fingerprint -sha256; }

# Before certbot replaces the live files, keep a copy if they're what the
# bucket is serving and no copy exists yet.
if [[ ! -s "$previous/fullchain.pem" && -f "$installed" && -f "$live/cert.pem" ]] \
   && [[ "$(cat "$installed")" == "$(fingerprint_of "$live/cert.pem")" ]]; then
  install -m 600 "$live/fullchain.pem" "$previous/fullchain.pem"
  install -m 600 "$live/privkey.pem" "$previous/privkey.pem"
fi

echo "==> Requesting certificate for $DOMAIN (HTTP-01 challenge through the bucket)"
certbot certonly --non-interactive --agree-tos --register-unsafely-without-email \
  --config-dir "$STATE/config" --work-dir "$STATE/work" --logs-dir "$STATE/logs" \
  --manual --preferred-challenges http \
  --manual-auth-hook "$HERE/acme-http-hook.sh auth" \
  --manual-cleanup-hook "$HERE/acme-http-hook.sh cleanup" \
  --key-type rsa --rsa-key-size 2048 \
  $renew_flag -d "$DOMAIN"

fingerprint="$(fingerprint_of "$live/cert.pem")"
if [[ -f "$installed" && "$(cat "$installed")" == "$fingerprint" ]] && [[ "$renew_flag" != "--force-renewal" ]]; then
  echo "==> Bucket already has this certificate; nothing to upload."
  exit 0
fi

# Pass the token through a private header file, not the command line.
hdr="$(mktemp)"
trap 'rm -f "$hdr"' EXIT
chmod 600 "$hdr"
printf 'Authorization: Bearer %s\n' "$LINODE_TOKEN" > "$hdr"

# Check the new files before touching the bucket: both must exist, and the
# key must belong to the certificate.
for f in fullchain.pem privkey.pem; do
  [[ -s "$live/$f" ]] || { echo "$live/$f is missing or empty; the bucket was not changed." >&2; exit 1; }
done
if [[ "$(openssl x509 -in "$live/fullchain.pem" -noout -pubkey)" != "$(openssl pkey -in "$live/privkey.pem" -pubout)" ]]; then
  echo "The new private key doesn't match the certificate; the bucket was not changed." >&2
  exit 1
fi

upload() {  # upload <fullchain> <privkey>
  jq -n --rawfile c "$1" --rawfile k "$2" '{certificate: $c, private_key: $k}' \
    | curl -sf -X POST -H @"$hdr" -H "Content-Type: application/json" --data @- "$API" >/dev/null
}
upload_with_retries() {  # three tries, 10 then 20 seconds apart
  local i
  for i in 1 2 3; do
    upload "$@" && return 0
    [[ $i -lt 3 ]] && { echo "    Upload attempt $i failed; retrying in $((i * 10)) s." >&2; sleep $((i * 10)); }
  done
  return 1
}

echo "==> Installing certificate on the bucket"
# Linode replaces a certificate by deleting the old one first.
if curl -sf -H @"$hdr" "$API" | jq -e '.ssl == true' >/dev/null; then
  curl -sf -X DELETE -H @"$hdr" "$API" >/dev/null
fi
if ! upload_with_retries "$live/fullchain.pem" "$live/privkey.pem"; then
  echo "Upload failed. The token needs Object Storage read/write scope." >&2
  if [[ -s "$previous/fullchain.pem" && -s "$previous/privkey.pem" ]]; then
    echo "==> Putting the previous certificate back" >&2
    if upload_with_retries "$previous/fullchain.pem" "$previous/privkey.pem"; then
      echo "    Restored the previous certificate (expires $(openssl x509 -in "$previous/fullchain.pem" -noout -enddate | cut -d= -f2))." >&2
      echo "    HTTPS still works. Fix the problem, then run this again." >&2
      exit 1
    fi
  fi
  echo "The bucket has NO certificate now, so https://$DOMAIN/ is down. Fix the problem and run this again." >&2
  exit 1
fi
install -m 600 "$live/fullchain.pem" "$previous/fullchain.pem"
install -m 600 "$live/privkey.pem" "$previous/privkey.pem"
printf '%s' "$fingerprint" > "$installed"

echo "==> Done. Expires: $(openssl x509 -in "$live/cert.pem" -noout -enddate | cut -d= -f2)"
echo "    Check: curl -I https://$DOMAIN/"
