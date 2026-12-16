#!/usr/bin/env bash
# Builds paper.pdf from paper.tex and references.bib (needs a TeX distribution with latexmk, e.g. MacTeX or TeX Live).
set -euo pipefail
cd "$(dirname "$0")"
python3 make_figure4.py
latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir=build paper.tex
cp build/paper.pdf paper.pdf
pdfinfo paper.pdf 2>/dev/null | grep Pages || true
