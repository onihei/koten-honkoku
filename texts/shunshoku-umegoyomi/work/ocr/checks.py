# checks.py WORKDIR NAME START_ANCHOR END_ANCHOR : 組み上げた本文の確かめ
# 1. 隣り合う半丁に同じ 10 字の並びが二重にないか (のどのずれで隣の列を写した所の見つけ出し)
# 2. 明治本 (ndl-878632/ のコマ 41〜115) の START〜END の範囲を 80 字の窓に分け、仮名の 3 字の並びのうちこちらの本文にあるものの割合が低い窓を出す (落とした列の見つけ出し)
import sys, re, glob
W, name, a, b = sys.argv[1:5]
ids = open(f'{W}/ids.txt').read().split()
def body(p):
    return re.sub(r'《[^》]*》|[｜\s。「」〔〕：？]|割注|画中', '', open(f'{W}/fixed/{p}.txt').read())
for x, y in zip(ids, ids[1:]):
    s, t = body(x), body(y)
    h = {s[i:i + 10] for i in range(len(s) - 9) if s[i:i + 10] in t}
    if h: print('二重?', x, y, sorted(h)[:3])
K = re.compile(r'[ぁ-ゖァ-ヺ]')
def kana(s): return ''.join(chr(ord(c) - 0x60) if 'ァ' <= c <= 'ヶ' else c for c in s if K.match(c))
ok = kana(re.sub(r'《[^》]*》', '', open(f'{W}/{name}.txt').read())); G = {ok[i:i + 3] for i in range(len(ok) - 2)}
T = ''.join(open(f).read().replace('\n', '') for f in sorted(glob.glob('ndl-878632/s*.txt')) if 41 <= int(f[-7:-4]) <= 115)
i0 = T.find(a); i1 = T.find(b, i0 + 1) if b != '-' else len(T); T = T[i0:i1]
print('明治本の範囲', len(T), '字')
for p in range(0, len(T), 80):
    w = T[p:p + 80]; k = kana(w); g = [k[i:i + 3] for i in range(len(k) - 2)]
    if len(g) < 15 or re.search(r'[A-Za-z]{3}', w): continue
    r = sum(x in G for x in g) / len(g)
    if r < 0.4: print('低', p, round(r, 2), w)
