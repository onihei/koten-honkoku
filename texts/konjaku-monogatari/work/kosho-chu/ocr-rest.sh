#!/bin/sh
# ocr-rest.sh : ocr.sh が途中で止まったとき、genbun/ndl/ に txt の無いコマだけを NDLOCR-Lite にかけ直す
cd "$(dirname "$0")"
T=$(mktemp -d)
for f in spreads/*.jpg; do b=$(basename "$f" .jpg); [ -f "genbun/ndl/$b.txt" ] || ln -s "$PWD/$f" "$T/"; done
ls "$T" | wc -l
../../.tools/ndlocr-venv/bin/ndlocr-lite --sourcedir "$T" --output "$PWD/genbun/ndl" 2>&1 | tail -3
rm -f genbun/ndl/*.json; rm -rf "$T"
ls genbun/ndl/*.txt | wc -l
