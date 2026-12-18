#!/bin/sh
# 第 4 冊の巻の作業ディレクトリを作る (ページの式のずれ 6: s006L = p.1)
set -e
cd "$(dirname "$0")"
PY=$(cd .. && pwd)/.venv/bin/python
while read n a b; do OFFSET=6 "$PY" ocr/setup.py "$n" "$a" "$b"; done <<'T'
9-fu1 006L 013R
9-7 013L 033R
9-8 033L 057L
9-9 058R 081L
9-10 082R 107L
9-11 108R 135L
9-12a 136R 151R
9-12b 151L 173L
9-fu2 174R 175L
9-13 176R 195R
9-15 195L 218R
9-16 218L 238R
9-17 238L 262R
9-18 262L 281L
9-zei 282R 284R
9-19 284L 307R
9-20 307L 330L
9-21 331R 360R
T
