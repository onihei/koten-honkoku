#!/bin/sh
# ocr.sh WORK : WORK/spreads/*.jpg を NDLOCR-Lite v2 で起こし、WORK/genbun/ndl/ に txt と xml を書く (見開き 1 枚 1 秒ほど、無料)
# NDLOCR-Lite (国立国会図書館、CC BY 4.0、https://github.com/ndl-lab/ndlocr-lite) は、環境変数 NDLOCR に ndlocr-lite のコマンドを渡す。
# 無ければ .tools/ndlocr-venv に入れる (uv venv -p 3.12 に pip install ndlocr-lite==2.0.0)。.tools はリポジトリに入れない。
set -e
T=$(cd "$(dirname "$0")/../.." && pwd)/.tools/ndlocr-venv
if [ -z "$NDLOCR" ]; then
  if [ ! -x "$T/bin/ndlocr-lite" ]; then
    mkdir -p "$(dirname "$T")"; uv venv -q -p 3.12 "$T"; uv pip install -q -p "$T/bin/python" ndlocr-lite==2.0.0
  fi
  NDLOCR=$T/bin/ndlocr-lite
fi
W=$(cd "$1" && pwd); mkdir -p "$W/genbun/ndl"
"$NDLOCR" --sourcedir "$W/spreads" --output "$W/genbun/ndl" >/dev/null 2>&1
rm -f "$W"/genbun/ndl/*.json; ls "$W"/genbun/ndl/*.txt | wc -l
