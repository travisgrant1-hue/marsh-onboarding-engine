#!/usr/bin/env bash
# Copy the beta front end (single-file app) and its published OpenAPI draft into web/,
# which the API serves at "/". Re-run whenever the beta changes.
#   BETA_DIR defaults to ../beta (i.e. /home/claude/onboarding/beta next to this repo).
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BETA_DIR="${BETA_DIR:-$HERE/../beta}"
for f in index.html openapi.json; do
  [[ -f "$BETA_DIR/$f" ]] || { echo "Missing $BETA_DIR/$f" >&2; exit 1; }
done
mkdir -p "$HERE/web"
cp "$BETA_DIR/index.html" "$HERE/web/index.html"
cp "$BETA_DIR/openapi.json" "$HERE/web/openapi.json"
echo "Synced web/ from $BETA_DIR:"
( cd "$HERE/web" && sha256sum index.html openapi.json )
