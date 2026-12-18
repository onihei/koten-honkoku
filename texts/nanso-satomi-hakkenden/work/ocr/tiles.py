# tiles.py WORKDIR [PER]
# disputes.json の各項目の行を細く切り抜き (行 + ふりがな、前後 3〜4 字)、番号を付けて 1 枚に PER 個ずつ並べる (tiles/tNN.jpg)。
# 判定係は 1 枚の画像で多くの項目を見られる (切り抜き 1 つずつの画像より安い)。tiles/index.json に番号と項目 ID。
import sys, json, os
from PIL import Image, ImageDraw, ImageFont

W = sys.argv[1]; PER = int(sys.argv[2]) if len(sys.argv) > 2 else 24
SUF = sys.argv[3] if len(sys.argv) > 3 else ''  # disputes-SUFFIX.json → tiles-SUFFIX/
d = json.load(open(f'{W}/disputes{"-" + SUF if SUF else ""}.json')); meta = json.load(open(f'{W}/ndlp/meta.json'))
os.makedirs(f'{W}/tiles{"-" + SUF if SUF else ""}', exist_ok=True)
font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 28)
CW, CH = 150, 520
crops = []
for n, x in enumerate(d):
    pid = x['page']; lines = meta[pid]['lines']
    # disputes.py と同じ位置の見積もり: NDL の字の通し番号 i1 → 行と行内の位置
    li, pos, L = x['loc']
    l = lines[li]
    cy = l['y'] + int(l['h'] * pos / max(1, L))
    x0 = l['x'] - int(l['w'] * 0.25); x1 = l['x'] + l['w'] + int(l['w'] * 0.75)
    n_ch = max(len(x['ndl']), len(x['opus']), 1)
    y0 = cy - 170; y1 = cy + 170 + 45 * n_ch
    im = Image.open(f'{W}/spreads/{pid[:4]}.jpg')
    c = im.crop((max(0, x0), max(0, y0), x1, min(im.size[1], y1)))
    s = min(CW / c.width, (CH - 40) / c.height, 1.4)
    c = c.resize((int(c.width * s), int(c.height * s)), Image.LANCZOS)
    crops.append((n + 1, x['id'], c))
idx = []
for t in range(0, len(crops), PER):
    part = crops[t:t + PER]; cols = 12
    rows = (len(part) + cols - 1) // cols
    T = Image.new('RGB', (cols * CW, rows * CH), 'white'); dr = ImageDraw.Draw(T)
    for j, (num, did, c) in enumerate(part):
        X = (j % cols) * CW; Y = (j // cols) * CH
        dr.rectangle([X, Y, X + CW - 1, Y + CH - 1], outline='red')
        dr.text((X + 6, Y + 4), str(num), fill='red', font=font)
        T.paste(c, (X + (CW - c.width) // 2, Y + 40))
        idx.append(dict(n=num, id=did, tile=f't{t // PER + 1:02d}.jpg'))
    T.save(f'{W}/tiles{"-" + SUF if SUF else ""}/t{t // PER + 1:02d}.jpg', quality=90)
json.dump(idx, open(f'{W}/tiles{"-" + SUF if SUF else ""}/index.json', 'w'), ensure_ascii=False, indent=0)
with open(f'{W}/tiles{"-" + SUF if SUF else ""}/list.txt', 'w') as f:
    cur = None
    for it, x in zip(idx, d):
        if it['tile'] != cur:
            cur = it['tile']; f.write(f'## {cur}\n')
        f.write(f"{it['n']}\t{x['id']}\tA={x['ndl'] or '(なし)'}\tB={x['opus'] or '(なし)'}\t{x['before']}［ ］{x['after']}\n")
print(len(crops), 'items,', (len(crops) + PER - 1) // PER, 'tiles')
