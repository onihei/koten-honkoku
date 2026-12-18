# mkjobs.py : 巻の作業ディレクトリ genbun/NN/ のうち、まだ opus/ の無いページを 1 本 8 ページ前後に割り、ocr-jobs.tsv を書く。
# 列: 起こし係の ID ⇥ 巻 ⇥ ページ (空白区切り)。巻の終わりの端数は前の組に足す (5 ページ未満なら)。
import os, glob
H = os.path.dirname(os.path.abspath(__file__))
N = 8
import sys
APPEND = sys.argv[1:2] == ['append']
rows = []
dirs = sorted(d for d in glob.glob(f'{H}/genbun/[0-9][0-9]') if os.path.isdir(d))
dirs.append(f'{H}/kosho/genbun/29k')
if APPEND:
    dirs = [f'{H}/kosho-chu/genbun/{v}' for v in ('17', '19', '20')]
    done = {l.split('\t')[1] for l in open(f'{H}/ocr-jobs.tsv')}
    start = sum(1 for _ in open(f'{H}/ocr-jobs.tsv'))
    dirs = [d for d in dirs if os.path.basename(d) not in done]
for W in dirs:
    name = os.path.basename(W)
    ids = [l.strip() for l in open(f'{W}/range.txt') if l.strip() and not l.startswith('#')]
    todo = [i for i in ids if not os.path.exists(f'{W}/opus/{i}.txt')]
    groups = [todo[i:i + N] for i in range(0, len(todo), N)]
    if len(groups) > 1 and len(groups[-1]) < 5:
        last = groups.pop(); groups[-1] = groups[-1] + last
    for g in groups: rows.append((name, g))
with open(f'{H}/ocr-jobs.tsv', 'a' if APPEND else 'w') as f:
    for n, (name, g) in enumerate(rows, start + 1 if APPEND else 1):
        f.write(f'o{n:03d}\t{name}\t{" ".join(g)}\n')
print(len(rows), 'jobs,', sum(len(g) for _, g in rows), 'pages')
# 後から足す巻 (攷証 中の 巻十七・十九・二十) は、すでにある番号を変えないよう `mkjobs.py append` で表の末尾に足す (上の表は書き直さない)
