#!/usr/bin/env bash
set -euo pipefail

: "${CLOUDFLARE_ACCOUNT_ID:?Set the Cloudflare account ID}"
: "${AWS_ACCESS_KEY_ID:?Set the R2 access key ID}"
: "${AWS_SECRET_ACCESS_KEY:?Set the R2 secret access key}"
cd "$(dirname "${BASH_SOURCE[0]}")/.."

# Keep previously published image URLs available across catalog versions.
rclone copy public/assets :s3:suiko-manga-images/assets \
  --s3-provider Cloudflare \
  --s3-env-auth \
  --s3-endpoint "https://${CLOUDFLARE_ACCOUNT_ID}.r2.cloudflarestorage.com" \
  --s3-no-check-bucket \
  --checksum --transfers 12 --stats 30s --stats-one-line
