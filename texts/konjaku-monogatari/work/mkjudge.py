# mkjudge.py VOL N : genbun/VOL/tiles を 4 枚ずつ判定係に分けたときの N 番目 (1 から) の起動文を表示する (主翻訳者が Agent に渡す)
# 出力は WORKDIR/verdicts-NN.json。分け方: t01–t04 → 01、t05–t08 → 02 …、最後の組が 2 枚以下なら前の組に足す
import os, re, sys
H = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(f'{H}/../..')
SCRATCH = '<SCRATCH>'  # 拡大の切り抜きを置く一時ディレクトリ
vol, n = sys.argv[1], int(sys.argv[2])
W = f'{H}/kosho-chu/genbun/{vol}' if vol in ('17', '19', '20') else (f'{H}/kosho/genbun/29k' if vol == '29k' else f'{H}/genbun/{vol}')
tiles = sorted(f for f in os.listdir(f'{W}/tiles') if re.match(r't\d+\.jpg$', f))
groups = [tiles[i:i + 4] for i in range(0, len(tiles), 4)]
if len(groups) > 1 and len(groups[-1]) <= 2:
    last = groups.pop(); groups[-1] = groups[-1] + last
if n == 0:
    print(len(groups)); sys.exit()
g = groups[n - 1]
items = 0; cur = None
for l in open(f'{W}/tiles/list.txt'):
    if l.startswith('## '): cur = l[3:].strip(); continue
    if cur in g and l.strip(): items += 1
kosho = W.find('kosho') >= 0
src = '『攷証今昔物語集』(芳賀矢一 編、冨山房) で國史大系を補うページ' if kosho else '國史大系 第十六卷 (明治 34) の'
extra = f'3. {H}/kosho/OCR-NOTES.md (攷証の本: 句点が無い・考証の段は写さない・片仮名がやや小さく右寄り)\n' if kosho else ''
print(f'''あなたは活字本の文字起こしの判定係です。『今昔物語集』{src} 巻 {vol} で、2 つの読み手の食い違いを画像で決めます。

まず読む (この順で。後のものが優先):
1. {ROOT}/translation/scripts/ocr/judge-brief.md
2. {H}/OCR-NOTES.md (片仮名は本文・返り点と傍訓と「・」は写さない・□ と「」の扱い・見分けにくい字・枠で囲まれた補いの字は枠を外して字を写す)
{extra}
- WORKDIR: {W}
- 担当: tiles/{g[0]}〜{g[-1]} の全 {items} 項目 (一覧は tiles/list.txt)
- 出力: WORKDIR/verdicts-{n:02d}.json (ほかの判定係の verdicts-*.json は開かない・書かない)
- 拡大の切り抜きが要るときは {SCRATCH}/judge-{vol}-{n:02d}/ の下に。Pillow の入った python: {ROOT}/translation/.venv/bin/python

A は NDLOCR、B は Opus の起こし。この本ならではの注意 (試しの 288 項目では B が 96% 正しかった。ただし B を無条件に採らず、1 項目ずつ画像で見る):
- 本文に平仮名は無い (片仮名だけ)。A が平仮名 (には・の・を・へ) で B が同じ音の片仮名なら、刷りが片仮名である限り B。
- A に柱 (「今昔物語卷一…」) や頭注 (「…、一本作…」「原本頭注云…」)、ページ番号が混ざることがある。本文の枠の外なので B の「(なし)」が正しい。
- A が「」」「レ」「・」「ニ」「シ」だけで B が (なし) のとき: 返り点 (一・二・レ)・標注の点・傍訓を A が拾ったものなら B。本文の中に衍文の印の「 」や本文の片仮名が刷られていれば A。
- 「叓」(事の異体字) は刷りに多い。A は 夏・克・支・吏・妄・交・度・哀 などに読み誤る。
- A の癖: ケ→ク、ヌ→ス、ヲ→テ/ラ、ヨ→コ、聞→開、問→間、宣→宜、濁点の落ち。B の癖: 意味の通る字に直す (刷りが 開 なのに 聞 と書く)、異体字をそろえる (陁→陀・淂→得 など)、傍訓を本文に入れる。どちらも刷りの形で決める。
- 聞/開: この活字は 聞 の門の中が 开 に近い形に潰れることが多い。耳の横画が見えれば 聞、开 の形なら 開。見分けられなければ ? にせず、より近いほうを選んで note に「聞開不明」と書く。
- B の「メ」は、シテの合字 (〆に近い形) なら シテ を X で書く。普通の片仮名 メ なら メ。
- B が「〓」と書いた所は B が読めなかった字。字を決めて X で書く。

終わったら A / B / X / ? の数と、目立った傾向を 2 行で報告。''')
