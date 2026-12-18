# assemble.py WORKDIR NAME : 校正係の fixed/ID.txt を ids.txt の順につなぎ、WORKDIR/NAME.txt に書く (各半丁の前に 〔ID〕 の行)。
# 校正の一覧 fixed/ID.tsv を WORKDIR/NAME.fixes.tsv に (ID を先頭の列に足して) まとめる。
# 欠けている半丁、〓・〔？〕の数、〔画中：〕の数を出す。
import sys, os, re

W, name = sys.argv[1], sys.argv[2]
ids = open(f'{W}/ids.txt').read().split()
out, fx, miss = [], [], []
for pid in ids:
    p = f'{W}/fixed/{pid}.txt'
    if not os.path.exists(p): miss.append(pid); continue
    out.append(f'〔{pid}〕'); out += [l for l in open(p).read().splitlines() if l.strip()]
    t = f'{W}/fixed/{pid}.tsv'
    if os.path.exists(t): fx += [f'{pid}\t{l}' for l in open(t).read().splitlines() if l.strip()]
s = '\n'.join(out) + '\n'
open(f'{W}/{name}.txt', 'w').write(s); open(f'{W}/{name}.fixes.tsv', 'w').write('\n'.join(fx) + '\n')
body = re.sub(r'〔[^〕]*〕|《[^》]*》|[｜\n]', '', s)
print(f'{len(ids) - len(miss)}/{len(ids)} 半丁、本文 {len(body)} 字、直し {len(fx)}、〓 {s.count("〓")}、〔？〕 {s.count("〔？〕")}、画中 {s.count("〔画中：")}')
if miss: print('欠け:', ' '.join(miss))
