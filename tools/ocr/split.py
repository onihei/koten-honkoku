# split.py WORKDIR FIRST LAST [OFFSET]
# 見開き sNNN の NDLOCR の行を右ページ (R) と左ページ (L) に分け、本文と頭注 (TYPE="割注") に分ける。
# NDLOCR-Lite v2 は ルビ・柱・ノンブル も TYPE で分けるので、それらは本文に入れない (v1 の出力ではそれらの TYPE が無く、本文に混ざる)。
# 出力: WORKDIR/ndlp/sNNNX.txt ([本文] / [頭注])、ndlp/meta.json (本文の行の座標)、pages/sNNNX{,a,b}.jpg (Opus に渡す 1 ページの画像。a = 上 55%、b = 下 55%)、
#       pages.tsv (id、底本の刷られたページ番号の見込み、柱から読めた番号)。
# ページ番号の見込みは OFFSET (発端では 7) から: コマ k の右 = 2(k−OFFSET)、左 = 2(k−OFFSET)+1。柱の番号と合わない行は「!」を付ける。
import sys, re, os, json
from PIL import Image

W = sys.argv[1]; a, b = int(sys.argv[2]), int(sys.argv[3]); off = int(sys.argv[4]) if len(sys.argv) > 4 else 7
os.makedirs(f'{W}/pages', exist_ok=True); os.makedirs(f'{W}/ndlp', exist_ok=True)
pat = re.compile(r'<LINE TYPE="([^"]*)" X="(\d+)" Y="(\d+)" WIDTH="(\d+)" HEIGHT="(\d+)" CONF="([\d.]+)"[^>]*ORDER="(\d+)" STRING="([^"]*)"')
NOTBODY = ('割注', 'ルビ', '柱', 'ノンブル')
KN = dict(zip('〇一二三四五六七八九', range(10)))


def kanum(s):
    # 「一二三」のような位取りの漢数字 (底本のページ番号の書き方) を数に
    if not s or any(c not in KN for c in s): return None
    n = 0
    for c in s: n = n * 10 + KN[c]
    return n


mp = f'{W}/ndlp/meta.json'
meta = json.load(open(mp)) if os.path.exists(mp) else {}
rows = []
for n in range(a, b + 1):
    sid = f's{n:03d}'
    L = [dict(t=m[0], x=int(m[1]), y=int(m[2]), w=int(m[3]), h=int(m[4]), c=float(m[5]), o=int(m[6]), s=m[7])
         for m in pat.findall(open(f'{W}/ndl/{sid}.xml').read())]
    im = Image.open(f'{W}/spreads/{sid}.jpg'); Wd, H = im.size
    # のど = 真ん中あたり (幅の 40〜60%) で行の中心どうしがいちばん離れている所。柱やページ番号の行 (CONF の無い行) も位置には使う。
    # 片側が挿絵だけだと、本文の行間をのどと取り違えるので、離れ方が 150px に満たなければ、のどの標準の位置 (幅の 49.3%) を使う。
    allx = [int(m[0]) + int(m[1]) // 2 for m in re.findall(r'<LINE [^>]*X="(\d+)" Y="\d+" WIDTH="(\d+)"', open(f'{W}/ndl/{sid}.xml').read())]
    xs = sorted(set(allx))
    best = (0, int(Wd * 0.493))
    for p, q in zip(xs, xs[1:]):
        if Wd * 0.4 < (p + q) / 2 < Wd * 0.6 and q - p > best[0]: best = (q - p, (p + q) // 2)
    g = best[1] if best[0] >= 150 else int(Wd * 0.493)
    for k, side in enumerate('RL'):
        ls = sorted([l for l in L if (l['x'] + l['w'] // 2 > g) == (side == 'R')], key=lambda l: l['o'])
        pid = f'{sid}{side}'; expect = 2 * (n - off) + k
        if not ls:
            rows.append((pid, expect, '')); continue
        # 柱のページ番号: 行の末尾の漢数字 (「膝栗毛四」「初編卷之上五」「一三」)
        hit = ''
        for l in [l for l in ls if l['t'] in ('柱', 'ノンブル')] or ls:
            m = re.search(r'([〇一二三四五六七八九]+)$', l['s'].strip())
            if m and len(l['s'].strip()) <= 12 and kanum(m.group(1)) is not None: hit = str(kanum(m.group(1)))
        body = [l for l in ls if l['t'] not in NOTBODY]; head = [l for l in ls if l['t'] == '割注']
        x0 = max(0, min(l['x'] for l in ls) - 45); x1 = min(Wd, max(l['x'] + l['w'] for l in ls) + 45)
        y0 = max(0, min(l['y'] for l in ls) - 45); y1 = min(H, max(l['y'] + l['h'] for l in ls) + 45)
        pg = im.crop((x0, y0, x1, y1)); pg.save(f'{W}/pages/{pid}.jpg', quality=92)
        w, h = pg.size
        pg.crop((0, 0, w, h * 55 // 100)).save(f'{W}/pages/{pid}a.jpg', quality=92)
        pg.crop((0, h * 45 // 100, w, h)).save(f'{W}/pages/{pid}b.jpg', quality=92)
        with open(f'{W}/ndlp/{pid}.txt', 'w') as f:
            f.write('[本文]\n' + '\n'.join(l['s'] for l in body) + '\n[頭注]\n' + '\n'.join(l['s'] for l in head) + '\n')
        meta[pid] = dict(off=[x0, y0], gutter=g, lines=[{k2: l[k2] for k2 in 'txywhcs'} for l in body])
        rows.append((pid, expect, hit))
json.dump(meta, open(mp, 'w'), ensure_ascii=False)
old = {}
if os.path.exists(f'{W}/pages.tsv'):
    for line in open(f'{W}/pages.tsv'):
        f = line.rstrip('\n').split('\t'); old[f[0]] = line
for pid, e, hit in rows:
    old[pid] = f'{pid}\t{e}\t{hit}{"" if not hit or int(hit) == e else " !"}\n'
with open(f'{W}/pages.tsv', 'w') as f:
    for k in sorted(old, key=lambda p: (p[:4], p[4] == 'L')): f.write(old[k])
bad = [r for r in rows if r[2] and int(r[2]) != r[1]]
print(len(rows), 'pages;', len(bad), 'page-number mismatches')
