#!/bin/sh
# ocr.sh WORKDIR : WORKDIR/spreads/*.jpg を NDLOCR-Lite で起こし、WORKDIR/ndl/ に txt と xml を書く
# NDLOCR-Lite (国立国会図書館、CC BY 4.0) は初回に ../.tools/ndlocr-lite に入れる (Python 3.10 以上、uv を使う)
set -e
D=$(cd "$(dirname "$0")/.." && pwd); T=$D/.tools/ndlocr-lite
if [ ! -d "$T" ]; then
  mkdir -p "$D/.tools"; git clone --depth 1 https://github.com/ndl-lab/ndlocr-lite.git "$T"
  (cd "$T" && uv venv -q -p 3.12 .venv && uv pip install -q -p .venv/bin/python -r requirements.txt)
fi
W=$(cd "$1" && pwd); mkdir -p "$W/ndl"
(cd "$T/src" && ../.venv/bin/python ocr.py --sourcedir "$W/spreads" --output "$W/ndl" >/dev/null 2>&1)
rm -f "$W"/ndl/*.json; ls "$W"/ndl/*.txt | wc -l
