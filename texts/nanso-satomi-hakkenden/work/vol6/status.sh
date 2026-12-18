#!/bin/sh
# 巻ごとに、range.txt のページのうち opus がまだ無い数を出す (0 なら disputes.py を走らせてよい)
cd "$(dirname "$0")/genbun"
for d in 9-37 9-38 9-39 9-40 9-go 9-41 9-42a 9-42b 9-43 9-45 9-fu 9-46 9-47a 9-47b 9-48 9-49 9-50 9-51 9-52 9-53a 9-53b; do
  n=0; for p in $(grep -v '^#' $d/range.txt); do [ -f $d/opus/$p.txt ] || n=$((n+1)); done
  printf '%s:%s%s ' $d $n "$( [ -f $d/disputes.json ] && echo '(d)')"
done; echo
