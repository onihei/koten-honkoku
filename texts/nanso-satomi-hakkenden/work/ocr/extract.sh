#!/bin/sh
# extract.sh PDF WORKDIR FIRST LAST
# PDF のコマ FIRST〜LAST の見開き画像を WORKDIR/spreads/sNNN.jpg に取り出す (NNN = PDF のページ番号 = NDL のコマ番号)
set -e
PDF=$1; W=$2; A=$3; B=$4
mkdir -p "$W/spreads"; tmp=$(mktemp -d)
pdfimages -j -f "$A" -l "$B" "$PDF" "$tmp/f"
i=$A; for f in $(ls "$tmp"/f-*.jpg | sort); do mv "$f" "$W/spreads/$(printf s%03d $i).jpg"; i=$((i+1)); done
rmdir "$tmp"; ls "$W/spreads" | wc -l
