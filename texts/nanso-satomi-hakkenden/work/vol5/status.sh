#!/bin/sh
# 巻ごとに、range.txt のページのうち opus がまだ無い数を出す (0 なら disputes.py を走らせてよい)
cd "$(dirname "$0")/genbun"
for d in 9-22 9-23 9-in 9-24 9-25 9-26 9-27 9-28 9-zei 9-29 9-30 9-31 9-32 9-hyo 9-33 9-34 9-35 9-fu 9-36; do
  n=0; for p in $(grep -v '^#' $d/range.txt); do [ -f $d/opus/$p.txt ] || n=$((n+1)); done
  printf '%s:%s%s ' $d $n "$( [ -f $d/disputes.json ] && echo '(d)')"
done; echo
