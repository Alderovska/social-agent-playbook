#!/usr/bin/env bash
# Packs each skill in skills/ into its own ZIP for Claude → Customize → Skills → Upload.
# Run from the repository root: bash skills/build-zips.sh
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
out="$root/dist/skills"
mkdir -p "$out"
cd "$root/skills"
for dir in */; do
  name="${dir%/}"
  [ -f "$name/SKILL.md" ] || continue
  rm -f "$out/$name.zip"
  zip -qr "$out/$name.zip" "$name" -x '*.DS_Store'
  echo "ok  $out/$name.zip"
done
