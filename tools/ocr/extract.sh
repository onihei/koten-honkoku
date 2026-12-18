#!/bin/sh
# extract.sh PDF... WORK : NDL のビューアから落とした PDF の全コマの画像を WORK/spreads/sNNN.jpg に取り出す (NNN = PDF のページ番号 = NDL のコマ番号)
# ビューアは 1 度に 500 コマまでなので、PDF が分かれていたらコマの順に並べて渡す (今昔物語集: …_0001_1.pdf …_0001_2.pdf)。
# 画像はリポジトリに入れない (作品の .gitignore に spreads を書く)。
set -e
[ $# -ge 2 ] || { echo "usage: extract.sh PDF... WORK" >&2; exit 1; }
for W; do :; done
mkdir -p "$W/spreads"; tmp=$(mktemp -d)
n=0
while [ $# -gt 1 ]; do
  n=$((n+1)); pdfimages -j "$1" "$tmp/$(printf p%02d $n)"; shift
done
i=1; for f in $(ls "$tmp"/p*-*.jpg | sort); do mv "$f" "$W/spreads/$(printf s%03d $i).jpg"; i=$((i+1)); done
rmdir "$tmp"; ls "$W/spreads" | wc -l
