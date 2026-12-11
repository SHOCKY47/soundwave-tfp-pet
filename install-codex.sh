#!/usr/bin/env bash
# One-line installer for Codex Desktop (macOS / Linux)
# Installs Soundwave (Transformers: Prime · S5) Codex v2 pet (1536x2288, 360° visor tracking)
# into ~/.codex/pets/
set -euo pipefail

DEST="${CODEX_PETS_DIR:-$HOME/.codex/pets}"
BASE_URL="https://raw.githubusercontent.com/SHOCKY47/soundwave-tfp-pet/main/pets/codex-v2"
SLUG="${1:-soundwave-tfp-s5}"

mkdir -p "$DEST/$SLUG"
echo "Installing $SLUG -> $DEST/$SLUG ..."
curl -fsSL "$BASE_URL/$SLUG/pet.json" -o "$DEST/$SLUG/pet.json"
curl -fsSL "$BASE_URL/$SLUG/spritesheet.webp" -o "$DEST/$SLUG/spritesheet.webp"

echo ""
echo "Done! Installed to $DEST/$SLUG"
echo "Restart or refresh Codex Desktop pet picker to select Soundwave (TFP · S5)."
