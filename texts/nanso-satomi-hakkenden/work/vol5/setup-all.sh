#!/bin/sh
# 第 5 冊の巻の作業ディレクトリを作る (ページの式のずれ 6: s006L = p.1、第 4 冊と同じ)
set -e
cd "$(dirname "$0")"
PY=$(cd .. && pwd)/.venv/bin/python
while read n a b; do OFFSET=6 "$PY" ocr/setup.py "$n" "$a" "$b"; done <<'X'
9-22 006L 029L
9-23 030R 054L
9-in 055R 060R
9-24 060L 078R
9-25 078L 100L
9-26 101R 125R
9-27 125L 145R
9-28 145L 168R
9-zei 168L 170R
9-29 170L 189L
9-30 190R 213R
9-31 213L 238L
9-32 239R 257R
9-hyo 257L 262R
9-33 262L 282R
9-34 282L 308L
9-35 309R 336L
9-fu 337R 338L
9-36 339R 359R
X
