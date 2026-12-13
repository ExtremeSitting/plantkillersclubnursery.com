#!/usr/bin/env bash
# Certbot manual hook for the HTTP-01 challenge.
#
# Let's Encrypt proves we control www.plantkillersclubnursery.com by fetching
#   http://www.plantkillersclubnursery.com/.well-known/acme-challenge/<token>
# "auth" uploads that file to the bucket (public-read); "cleanup" deletes it.
# Certbot sets CERTBOT_TOKEN and CERTBOT_VALIDATION; https-cert.sh sets BUCKET and REGION.
set -euo pipefail

S3=(s3cmd "--host=${REGION}.linodeobjects.com" "--host-bucket=%(bucket)s.${REGION}.linodeobjects.com")

key="s3://${BUCKET}/.well-known/acme-challenge/${CERTBOT_TOKEN}"

case "${1:-}" in
  auth)
    tmp="$(mktemp)"
    trap 'rm -f "$tmp"' EXIT
    printf '%s' "$CERTBOT_VALIDATION" > "$tmp"
    "${S3[@]}" put --acl-public --mime-type=text/plain --no-guess-mime-type "$tmp" "$key" >/dev/null
    # Wait until the website endpoint actually serves the file.
    url="http://${BUCKET}.website-${REGION}.linodeobjects.com/.well-known/acme-challenge/${CERTBOT_TOKEN}"
    for _ in $(seq 1 20); do
      [[ "$(curl -s --max-time 5 "$url")" == "$CERTBOT_VALIDATION" ]] && exit 0
      sleep 2
    done
    echo "Challenge file not visible at $url" >&2
    exit 1
    ;;
  cleanup)
    "${S3[@]}" del "$key" >/dev/null || true
    ;;
  *)
    echo "usage: $0 auth|cleanup" >&2
    exit 2
    ;;
esac
