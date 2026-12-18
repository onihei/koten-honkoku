# 適用のあとに、判定に出なかった (A・B が同じに読んだ) 寄せ字などを刷りの字に戻す行を fixes.tsv に足す。
# python3 mkfix.py WORKDIR 'from=to=理由' ['from=to=理由' ...]
#   from は 1 字か短い文字列。ページの中で一意になるまで前後の字を足して「直す前」を作る (行はまたがない)。
#   そのあと apply.py WORKDIR NAME と ocrnorm.py を走らせる。
import glob, os, sys
W = sys.argv[1].rstrip('/')
rules = []
for a in sys.argv[2:]:
    f, t, why = a.split('=', 2)
    rules.append((f, t, why))
rows = []
for path in sorted(glob.glob(f'{W}/final/*.txt')):
    p = os.path.basename(path)[:-4]
    t = open(path).read()
    for f, to, why in rules:
        i = t.find(f)
        while i >= 0:
            l = t.rfind('\n', 0, i) + 1
            r = t.find('\n', i)
            r = len(t) if r < 0 else r
            for w in range(1, 15):
                s = t[max(l, i - w):min(r, i + len(f) + w)]
                if t.count(s) == 1:
                    break
            rows.append((p, s, s.replace(f, to, 1), why))
            i = t.find(f, i + len(f))
out = f'{W}/fixes.tsv'
new = not os.path.exists(out)
with open(out, 'a') as o:
    if new:
        o.write('# ページ ID\t直す前\t直した後\t理由\n')
    for row in rows:
        o.write('\t'.join(row) + '\n')
print(len(rows), 'rows')
