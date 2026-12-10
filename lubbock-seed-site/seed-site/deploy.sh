#!/usr/bin/env bash
# Deploy the Plant Killers Club Nursery site (home page plus /seed-adventure/)
# to Linode (Akamai) Object Storage.
#
# Before the first run:
#   1. Install s3cmd and run "s3cmd --configure" with your Object Storage
#      access key, secret key and the cluster host (see README.md).
#   2. Set BUCKET and REGION below (or export them before running).
#
# Usage:  ./deploy.sh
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
S3="s3cmd --host=${HOST} --host-bucket=%(bucket)s.${HOST}"

cd "$(dirname "$0")"

echo "==> Building site"
python3 build.py

echo "==> Creating bucket s3://${BUCKET} (skipped if it exists)"
$S3 mb "s3://${BUCKET}" 2>/dev/null || true

echo "==> Turning on static website hosting"
$S3 ws-create --ws-index=index.html --ws-error=404.html "s3://${BUCKET}"

echo "==> Uploading files (public-read)"
$S3 sync --acl-public --delete-removed --no-mime-magic --guess-mime-type \
  public/ "s3://${BUCKET}/"

# Make sure browsers get the right content types.
$S3 modify --recursive --add-header="Content-Type:text/html; charset=utf-8" \
  --exclude="*" --include="*.html" "s3://${BUCKET}/" >/dev/null
for css in style.css seed-adventure/style.css; do
  $S3 modify --add-header="Content-Type:text/css; charset=utf-8" "s3://${BUCKET}/${css}" >/dev/null
done
$S3 modify --recursive --add-header="Content-Type:image/svg+xml" \
  --exclude="*" --include="*.svg" "s3://${BUCKET}/" >/dev/null

echo
echo "Done. Test it here first:"
echo "  http://${BUCKET}.website-${REGION}.linodeobjects.com/"
echo "  https://${BUCKET}/"
echo
echo "Then point DNS at it with a CNAME record:"
echo "  ${BUCKET}  CNAME  ${BUCKET}.website-${REGION}.linodeobjects.com"
