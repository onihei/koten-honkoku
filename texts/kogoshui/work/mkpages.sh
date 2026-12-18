#!/bin/sh
# 校本の PDF (NDL pid 1055312 をダウンロードしたもの) から、起こしと校正に使ったページの画像 pages/kNN-R.png・kNN-L.png を作り直す。
# 使い方: cd $W && sh mkpages.sh <PDF>
# 本文はコマ 5〜17 (ノンブル 7〜31)。コマ NN の右ページ = kNN-R、左ページ = kNN-L。110 dpi で、左右のページが少し重なるように切る。
set -e
P="$1"
R=110; W=4764; H=3703
mkdir -p pages
for n in $(seq 5 17); do
  nn=$(printf %02d "$n")
  pdftoppm -r $R -png -f "$n" -l "$n" -singlefile -x $((W*44/100)) -y $((H*5/100)) -W $((W*46/100)) -H $((H*88/100)) "$P" "pages/k$nn-R"
  pdftoppm -r $R -png -f "$n" -l "$n" -singlefile -x $((W*6/100)) -y $((H*5/100)) -W $((W*46/100)) -H $((H*88/100)) "$P" "pages/k$nn-L"
done
