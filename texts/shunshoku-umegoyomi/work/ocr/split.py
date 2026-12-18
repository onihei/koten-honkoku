# split.py WORKDIR ID... : 見開き (spreads/ID.jpg、例 v01-010) を右 (R)・左 (L) の半丁に分ける。
# 古典籍 OCR-Lite の行 (koten/ID.xml) から、のど = 真ん中あたり (幅の 35〜65%) で行の中心どうしがいちばん離れている所を取る。
# 出力: WORKDIR/pages/IDX{,a,b}.jpg (半丁全体・上 55%・下 55%)、WORKDIR/kotenp/IDX.txt (その半丁の OCR の行、読む順)、WORKDIR/kotenp/meta.json (行の座標)。
# スクリプトは作業場の外 (ocr/) に置き、画像はリポジトリに入れない。
import sys, re, os, json
from PIL import Image

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = sys.argv[1]
os.makedirs(f'{W}/pages', exist_ok=True); os.makedirs(f'{W}/kotenp', exist_ok=True)
pat = re.compile(r'<LINE TYPE="([^"]*)" X="(\d+)" Y="(\d+)" WIDTH="(\d+)" HEIGHT="(\d+)" CONF="([\d.]+)" ORDER="(\d+)" STRING="([^"]*)"')
mp = f'{W}/kotenp/meta.json'
meta = json.load(open(mp)) if os.path.exists(mp) else {}
for sid in sys.argv[2:]:
    L = [dict(t=m[0], x=int(m[1]), y=int(m[2]), w=int(m[3]), h=int(m[4]), c=float(m[5]), o=int(m[6]), s=m[7])
         for m in pat.findall(open(f'{R}/koten/{sid}.xml').read())]
    im = Image.open(f'{R}/spreads/{sid}.jpg'); Wd, H = im.size
    # のど: 撮影の綴じ押さえの黒い帯 (幅の 42〜58% で、縦の 20〜75% の 6 割以上が暗い列) の真ん中。
    # 見つからなければ、行の中心どうしがいちばん離れている所 (初編はこれだけで切り、v01-023・v01-026・v02-008・v02-011 などで 400〜500px ずれた)。
    sm = im.convert('L').resize((Wd // 4, H // 4)); sw, sh = sm.size; px = sm.load()
    ys = range(int(sh * .2), int(sh * .75))
    dark = [x * 4 for x in range(int(sw * .42), int(sw * .58)) if sum(px[x, y] < 110 for y in ys) / len(ys) > 0.6]
    if dark:
        g = sum(dark) // len(dark)
    else:
        xs = sorted(set(l['x'] + l['w'] // 2 for l in L))
        best = (0, Wd // 2)
        for p, q in zip(xs, xs[1:]):
            if Wd * 0.35 < (p + q) / 2 < Wd * 0.65 and q - p > best[0]: best = (q - p, (p + q) // 2)
        g = best[1]
    for side in 'RL':
        ls = sorted([l for l in L if (l['x'] + l['w'] // 2 > g) == (side == 'R')], key=lambda l: l['o'])
        pid = f'{sid}{side}'
        if not ls:
            open(f'{W}/kotenp/{pid}.txt', 'w').close(); continue
        x0 = max(0, min(l['x'] for l in ls) - 80); x1 = min(Wd, max(l['x'] + l['w'] for l in ls) + 80)
        y0 = max(0, min(l['y'] for l in ls) - 80); y1 = min(H, max(l['y'] + l['h'] for l in ls) + 80)
        pg = im.crop((x0, y0, x1, y1)); pg.save(f'{W}/pages/{pid}.jpg', quality=92)
        w, h = pg.size
        pg.crop((0, 0, w, h * 55 // 100)).save(f'{W}/pages/{pid}a.jpg', quality=92)
        pg.crop((0, h * 45 // 100, w, h)).save(f'{W}/pages/{pid}b.jpg', quality=92)
        open(f'{W}/kotenp/{pid}.txt', 'w').write('\n'.join(l['s'] for l in ls) + '\n')
        meta[pid] = dict(off=[x0, y0], gutter=g, lines=[{k: l[k] for k in 'txywhcs'} for l in ls])
        print(pid, len(ls), 'lines', pg.size)
json.dump(meta, open(mp, 'w'), ensure_ascii=False)
