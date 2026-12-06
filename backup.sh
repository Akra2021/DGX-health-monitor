#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
out="$HOME/DGX_widgets-backup-$(date +%Y%m%d-%H%M%S).tar.gz"
tar --exclude=node_modules --exclude=.venv --exclude=.git --exclude=dist --exclude=__pycache__ -czf "$out" .
chmod 600 "$out"
echo "$out"
