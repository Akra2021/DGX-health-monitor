#!/usr/bin/env bash
set -euo pipefail
archive=${1:?Provide backup archive}
target=${2:-$HOME/development/DGX_widgets}
tar -xzf "$archive" -C "$target"
cd "$target/frontend"
npm ci
npm run build
echo 'Restart dashboard processes manually.'
