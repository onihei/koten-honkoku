#!/bin/sh
# fetch.sh : 『攷証今昔物語集』中 (冨山房 大正 3、NDL pid 945414、インターネット公開) の巻十七・十九・二十 (コマ 403〜549) を
# IIIF から spreads/sNNN.jpg に取る (NNN = NDL のコマ番号)。底本の國史大系に無い 3 巻を補うため。画像はリポジトリに入れない。
cd "$(dirname "$0")"; mkdir -p spreads
for k in $(seq 403 549); do
  f=spreads/s$k.jpg
  [ -s "$f" ] || curl -s -o "$f" "https://dl.ndl.go.jp/api/iiif/945414/R$(printf %07d $k)/full/full/0/default.jpg"
done
ls spreads | wc -l
