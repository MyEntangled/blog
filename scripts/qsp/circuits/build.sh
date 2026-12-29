#!/usr/bin/env bash
# Compiles the quantikz circuits of this folder and writes them as SVG files to public/qsp/figures/.
# Needs XeLaTeX with the packages standalone and quantikz (both in TeX Live) and pdftocairo (poppler).
# Usage: bash scripts/qsp/circuits/build.sh [name ...]      for example: build.sh qsvt-circuit
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
out="$here/../../../public/qsp/figures"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
cp "$here"/*.tex "$tmp/"
cd "$tmp"

names=("$@")
if [ "$#" -eq 0 ]; then
  names=()
  for f in *.tex; do
    [ "$f" = style.tex ] || names+=("${f%.tex}")
  done
fi

for name in "${names[@]}"; do
  if ! xelatex -interaction=nonstopmode -halt-on-error "$name.tex" > "$name.out"; then
    tail -n 30 "$name.out"
    exit 1
  fi
  pdftocairo -svg "$name.pdf" "$name.svg"
  cp "$name.svg" "$out/$name.svg"
  echo "wrote $name.svg"
done
