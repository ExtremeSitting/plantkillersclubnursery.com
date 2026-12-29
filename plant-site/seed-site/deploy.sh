#!/usr/bin/env bash
# Deploy the Plant Killers Club Nursery site (home page plus /seed-adventure/)
# to Linode (Akamai) Object Storage.
#
# Needs s3cmd, with S3CMD_CONFIG pointing at the repo's s3cfg and the
# Object Storage keys in AWS_ACCESS_KEY_ID / AWS_SECRET_ACCESS_KEY
# (both set by .envrc locally, and by GitHub Actions in CI).
#
# Usage:  ./deploy.sh
#         SKIP_BUCKET_SETUP=1 ./deploy.sh   # upload only; don't create the
#                                           # bucket or change website settings
set -euo pipefail

# The bucket name MUST equal the full hostname visitors will type.
# Object Storage can't serve the bare domain, so use www and forward
# plantkillersclubnursery.com to it at the registrar (see README.md).
BUCKET="${BUCKET:-www.plantkillersclubnursery.com}"

# Cluster ID where the bucket lives, e.g. us-east-1 (Newark), us-southeast-1 (Atlanta),
# us-ord-1 (Chicago), us-iad-1 (Washington). Static websites need a legacy
# E0/E1 endpoint cluster.
REGION="${REGION:-us-ord-1}"

HOST="${REGION}.linodeobjects.com"
S3=(s3cmd "--host=${HOST}" "--host-bucket=%(bucket)s.${HOST}")

# Pages are re-checked after 5 minutes; images, CSS and icons after a day.
# File names aren't versioned, so keep both short enough that updates show up.
PAGE_CACHE="Cache-Control:public, max-age=300"
ASSET_CACHE="Cache-Control:public, max-age=86400"

cd "$(dirname "$0")"

echo "==> Deploying the site to s3://${BUCKET} (region ${REGION})"
if ! command -v s3cmd >/dev/null 2>&1; then
  echo "error: s3cmd is not installed or not on PATH." >&2
  echo "       Install it with: python3 -m pip install --user s3cmd" >&2
  exit 1
fi

echo "==> Building site"
python3 build.py

if [ "${SKIP_BUCKET_SETUP:-0}" != 1 ]; then
  if "${S3[@]}" info "s3://${BUCKET}" >/dev/null 2>&1; then
    echo "==> Bucket s3://${BUCKET} already exists; leaving it alone"
  else
    echo "==> Creating bucket s3://${BUCKET}"
    if ! "${S3[@]}" mb "s3://${BUCKET}"; then
      # info can fail for reasons other than a missing bucket (network, ACL read);
      # carry on only if the bucket turns out to exist after all.
      "${S3[@]}" info "s3://${BUCKET}" >/dev/null || { echo "Could not create or find s3://${BUCKET}" >&2; exit 1; }
    fi
  fi

  echo "==> Turning on static website hosting"
  "${S3[@]}" ws-create --ws-index=index.html --ws-error=404.html "s3://${BUCKET}"
fi

echo "==> Uploading files (public-read)"
"${S3[@]}" sync --acl-public --delete-removed --no-mime-magic --guess-mime-type \
  public/ "s3://${BUCKET}/"

# Set each file type's content type and cache lifetime in one pass, so no
# object is rewritten twice.
set_headers() {  # set_headers <type> <cache> <pattern>
  "${S3[@]}" modify --recursive --add-header="Content-Type:$1" --add-header="$2" \
    --exclude="*" --include="$3" "s3://${BUCKET}/" >/dev/null
}
set_headers "text/html; charset=utf-8" "$PAGE_CACHE" "*.html"
set_headers "text/css; charset=utf-8" "$ASSET_CACHE" "*.css"
set_headers "image/svg+xml" "$ASSET_CACHE" "*.svg"
set_headers "image/webp" "$ASSET_CACHE" "*.webp"
set_headers "image/png" "$ASSET_CACHE" "*.png"
set_headers "image/x-icon" "$ASSET_CACHE" "*.ico"
set_headers "application/manifest+json" "$ASSET_CACHE" "site.webmanifest"

echo
echo "Done. Test it here first:"
echo "  http://${BUCKET}.website-${REGION}.linodeobjects.com/"
echo "  https://${BUCKET}/"
echo
echo "Then point DNS at it with a CNAME record:"
echo "  ${BUCKET}  CNAME  ${BUCKET}.website-${REGION}.linodeobjects.com"
