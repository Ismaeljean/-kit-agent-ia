#!/usr/bin/env bash
# Génère le PDF et le .docx d'un document markdown à la charte Leamsi.
# Usage : ./scripts/generer-contrat.sh <fichier.md> [--brand <charte.json>] [--pdf|--docx]
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if [ "$#" -lt 1 ]; then
  echo "Usage : ./scripts/generer-contrat.sh <fichier.md> [--brand <charte.json>] [--pdf|--docx]" >&2
  exit 1
fi

MD="$(realpath "$1")"
shift
BRAND="$ROOT/interface-contract-generator/assets/brand/leamsi.json"
FORMAT="both"

while [ "$#" -gt 0 ]; do
  case "$1" in
    --brand) BRAND="$(realpath "$2")"; shift 2 ;;
    --pdf) FORMAT="pdf"; shift ;;
    --docx) FORMAT="docx"; shift ;;
    *) echo "Option inconnue : $1" >&2; exit 1 ;;
  esac
done

[ -f "$MD" ] || { echo "Fichier introuvable : $MD" >&2; exit 1; }
[ -f "$BRAND" ] || { echo "Charte introuvable : $BRAND" >&2; exit 1; }

PY="${ICG_PYTHON:-$ROOT/.venv/bin/python}"
[ -x "$PY" ] || PY="python3"
export NODE_PATH="${ICG_NODE_PATH:-$ROOT/.tools/node_modules}"

GEN="$ROOT/interface-contract-generator"
FONTS="$GEN/assets/fonts"
BASE="${MD%.md}"
BUILD="$(mktemp -d)"
trap 'rm -rf "$BUILD"' EXIT

if [ "$FORMAT" != "docx" ]; then
  "$PY" "$GEN/scripts/build_html.py" --md "$MD" --brand "$BRAND" --fonts-dir "$FONTS" --outdir "$BUILD"
  "$PY" "$GEN/scripts/render_pdf.py" --outdir "$BUILD" --brand "$BRAND" --meta "$BUILD/meta.json" --out "$BASE.pdf"
  echo "PDF  : $BASE.pdf"
fi

if [ "$FORMAT" != "pdf" ]; then
  node "$GEN/scripts/build_docx.js" --md "$MD" --brand "$BRAND" --fonts-dir "$FONTS" --out "$BASE.docx"
  echo "DOCX : $BASE.docx"
fi
