# kpages.py WORK FIRST LAST : WORK/spreads/sNNN.jpg (extract.sh の出力) を綴じ目で割り、WORK/genbun/all/pages/ に 1 ページの画像を作る。
# 環境変数 OFFSET (コマ k の右ページ = 2(k−OFFSET))。『古事記』の mkpages.py (OFFSET=14) を共通にしたもの (『日本書紀』2026-12-06 から)。
# 共通の setup.py は NDLOCR の行の枠でページを切るが、この本 (訓点付きの漢文) は NDLOCR がほとんど読めず、枠も当てにならないので、
# 見開きの中ほどでいちばん暗い縦の帯 (綴じ目) を探して左右に割る。
# 出力: IDa.jpg (上 55%)、IDb.jpg (下 55%)、ID.jpg (全体を縮めたもの)。ID = sNNNR / sNNNL (R が右ページ = 先)。
# pages.tsv に ID とページ番号を書く。FIRST/LAST は 16L 96L の形。
# Pillow の入った python で走らせる。
import sys, os
from PIL import Image, ImageOps

D = os.path.abspath(sys.argv[1])
OFFSET = int(os.environ['OFFSET'])
first, last = sys.argv[2], sys.argv[3]
key = lambda k, s: (k, s == 'L')
lo, hi = key(int(first[:-1]), first[-1]), key(int(last[:-1]), last[-1])
out = f'{D}/genbun/all/pages'; os.makedirs(out, exist_ok=True)
rows = []
for k in range(lo[0], hi[0] + 1):
    im = Image.open(f'{D}/spreads/s{k:03d}.jpg').convert('L')
    w, h = im.size
    small = im.resize((w // 8, h // 8))
    sw, sh = small.size
    px = small.load()
    best, bx = None, sw // 2
    for x in range(int(sw * 0.4), int(sw * 0.6)):
        v = sum(px[x, y] for y in range(sh // 5, sh * 4 // 5))
        if best is None or v < best: best, bx = v, x
    g = bx * 8
    for side in ('R', 'L'):
        if not (lo <= key(k, side) <= hi): continue
        page = im.crop((g + 20, 0, w, h)) if side == 'R' else im.crop((0, 0, g - 20, h))
        pid = f's{k:03d}{side}'
        pw, ph = page.size
        page.crop((0, 0, pw, int(ph * 0.55))).save(f'{out}/{pid}a.jpg', quality=88)
        page.crop((0, int(ph * 0.45), pw, ph)).save(f'{out}/{pid}b.jpg', quality=88)
        page.resize((pw // 2, ph // 2)).save(f'{out}/{pid}.jpg', quality=85)
        rows.append(f'{pid}\t{2 * (k - OFFSET) + (side == "L")}')
open(f'{D}/genbun/all/pages.tsv', 'w').write('\n'.join(rows) + '\n')
print(len(rows), 'pages')
