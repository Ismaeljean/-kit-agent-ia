#!/usr/bin/env bash
# Fetch the font files listed in a brand config (assets/brand/*.json) via
# npm @fontsource packages, and copy the needed weights into a flat fonts/
# directory as .woff2 files ready for build_html.py / build_docx.js.
#
# Only needed if assets/fonts/ doesn't already have the files a given brand
# config requires (the bundled Synelia fonts already cover the default
# brand — check there first, this script is for a NEW brand/font).
#
# Usage: ./fetch_fonts.sh <brand.json> <output-fonts-dir>
set -euo pipefail

BRAND_JSON="${1:?Usage: fetch_fonts.sh <brand.json> <output-fonts-dir>}"
OUT_DIR="${2:?Usage: fetch_fonts.sh <brand.json> <output-fonts-dir>}"

mkdir -p "$OUT_DIR"
TMP_DIR="$(mktemp -d)"
cd "$TMP_DIR"
npm init -y >/dev/null 2>&1

PACKAGES=$(python3 -c "
import json
b = json.load(open('$BRAND_JSON'))
print(' '.join(spec['npmPackage'] for spec in b['fonts'].values()))
")

echo "Installing: $PACKAGES"
npm install $PACKAGES >/dev/null 2>&1

python3 -c "
import json, shutil, pathlib
b = json.load(open('$BRAND_JSON'))
tmp = pathlib.Path('.')
out = pathlib.Path('$OUT_DIR')
for role, spec in b['fonts'].items():
    slug = spec['family'].lower().replace(' ', '-')
    pkg_dir = tmp / 'node_modules' / spec['npmPackage'] / 'files'
    for w in spec['weights']:
        fname = f'{slug}-latin-{w}-normal.woff2'
        src = pkg_dir / fname
        if src.exists():
            shutil.copy(src, out / fname)
            print('copied', fname)
        else:
            print('MISSING', src)
"

cd - >/dev/null
rm -rf "$TMP_DIR"
echo "Done. Fonts in $OUT_DIR"
