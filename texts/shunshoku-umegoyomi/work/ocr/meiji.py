# meiji.py WORKDIR ID... : 半丁ごとに、明治 20 年の翻刻 (NDLOCR-Lite v2 の読み、ndl-878632/ のコマ 41〜115) の同じ箇所を探して WORKDIR/meiji/ID.txt に書く。
# 版本は仮名が多く、明治本は漢字に直しているので、仮名だけ (片仮名は平仮名に) の 3 字の並びで比べる。
# ID は読む順に渡す (前に @文字列 を置くと、明治本のその文字列の所から探し始める)。前の半丁の当たりの少し前から先を探し (順に進む)、明治本の窓 (半丁の仮名の 1.4 倍) に含まれる 3 字の並びの種類の数で最良の位置を取る。
# 当たりが弱い (半丁の並びの 18% 未満、または並びが 20 種類未満の短い半丁) ときは位置を進めず、「当たりなし」と書く (序・跋など明治本に無い所)。
# 書くのは当たった範囲の前後 80 字を足した明治本の文 (校正係の手がかりで、底本ではない)。
import sys, os, re, glob

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = sys.argv[1]; os.makedirs(f'{W}/meiji', exist_ok=True)
# 2 つ目の引数が @文字列 なら、明治本でその文字列が最初に出る所から探し始める (例 @卷之二。二編以降)
ANCHOR = sys.argv[2][1:] if len(sys.argv) > 2 and sys.argv[2].startswith('@') else None
ARGS = sys.argv[3:] if ANCHOR else sys.argv[2:]
T = ''.join(open(f).read().replace('\n', '') for f in sorted(glob.glob(f'{R}/ndl-878632/s*.txt')) if 41 <= int(f[-7:-4]) <= 115)
KANA = re.compile(r'[ぁ-ゖァ-ヺ]')


def kana(s):
    pos = [i for i, c in enumerate(s) if KANA.match(c)]
    k = ''.join(chr(ord(s[i]) - 0x60) if 'ァ' <= s[i] <= 'ヶ' else s[i] for i in pos)
    return k, pos


tk, tpos = kana(T)
prev = 0
if ANCHOR:
    a0 = T.find(ANCHOR); assert a0 >= 0, ANCHOR
    prev = next(i for i, p in enumerate(tpos) if p >= a0)
for pid in ARGS:
    s = re.sub(r'\s', '', open(f'{W}/kotenp/{pid}.txt').read())
    sk, _ = kana(s)
    g = {sk[j:j + 3] for j in range(len(sk) - 2)}
    L = int(len(sk) * 1.4) + 10
    best = (0, prev)
    for st in range(max(0, prev - 300), min(len(tk), prev + 4000), 8):
        w = tk[st:st + L]
        sc = len(g & {w[j:j + 3] for j in range(len(w) - 2)})
        if sc > best[0]: best = (sc, st)
    sc, st = best
    ok = len(g) >= 20 and sc >= 0.18 * len(g)
    if not ok:
        open(f'{W}/meiji/{pid}.txt', 'w').write('(明治本に当たりなし。序・跋・口絵、または明治本の読みが崩れている所)\n')
        print(pid, f'none {sc}/{len(g)}'); continue
    en = min(len(tpos) - 1, st + L)
    a, z = max(0, tpos[st] - 80), min(len(T), tpos[en] + 80)
    open(f'{W}/meiji/{pid}.txt', 'w').write(T[a:z] + '\n')
    prev = st + len(sk) * 3 // 4
    print(pid, f'{sc}/{len(g)}', T[tpos[st]:tpos[st] + 25])
