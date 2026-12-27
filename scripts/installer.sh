#!/usr/bin/env bash
# Installe une seule fois les dépendances du générateur de contrats.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

echo "1/3 Environnement Python (.venv)..."
if [ ! -x .venv/bin/python ]; then
  python3 -m venv .venv
fi
.venv/bin/python -m pip install -q markdown pypdf playwright

echo "2/3 Navigateur Chromium (rendu PDF)..."
.venv/bin/python -m playwright install chromium

echo "3/3 Dépendance Node (.tools)..."
npm install --prefix .tools --no-fund --no-audit docx

echo ""
echo "Installation terminée. Pour vérifier :"
echo "  ./scripts/generer-contrat.sh docs/features/_template/contrat-interface.md"
