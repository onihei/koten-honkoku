#!/bin/sh
# 第 6 冊の巻の作業ディレクトリを作る (ページの式のずれ 6: s006L = p.1、第 4・5 冊と同じ)
set -e
cd "$(dirname "$0")"
PY=$(cd .. && pwd)/.venv/bin/python
while read n a b; do OFFSET=6 "$PY" ocr/setup.py "$n" "$a" "$b"; done <<'Y'
9-37 006L 026L
9-38 027R 039L
9-39 040R 055L
9-40 056R 075L
9-go 076R 078R
9-41 078L 097R
9-42a 097L 112L
9-42b 113R 125R
9-43 125L 147R
9-45 147L 167L
9-fu 168R 168L
9-46 169R 192L
9-47a 193R 205L
9-47b 206R 216R
9-48 216L 236L
9-49 237R 257R
9-50 257L 282L
9-51 283R 303R
9-52 303L 317R
9-53a 317L 329L
9-53b 330R 349R
Y
