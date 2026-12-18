# offsets.py : genbun/ndl/ の NDLOCR の柱 (「今昔物語卷十六…語第卅八九百七十六」の末のページ番号) から、
# コマとページ番号のずれ (右ページ = 2(k−OFFSET)) が変わる所を出す。
# この本は同じ見開きを 2 度写したコマ・飛んだコマがあり、OFFSET が一つでない。巻の作業ディレクトリを作るときの OFFSET はこの出力で決める。
# NDLOCR v2 のノンブルの行には字が入らないので柱を使う。柱の末の数は 百・千 を含むもの (p.100 以降) だけを見る。
import re, os
H = os.path.dirname(os.path.abspath(__file__))
d = '一二三四五六七八九'
R = re.compile(f'((?:[{d}]?千)?(?:[{d}]?百)?(?:[{d}]?十)?[{d}]?)$')
V = {c: i + 1 for i, c in enumerate(d)}


def val(s):
    t = c = 0
    for ch in s:
        if ch in V: c = V[ch]
        else: t += (c or 1) * {'十': 10, '百': 100, '千': 1000}[ch]; c = 0
    return t + c


seq = []
for k in range(33, 805):
    x = open(f'{H}/genbun/ndl/s{k:03d}.xml').read()
    for m in re.finditer(r'<LINE TYPE="[^"]*" X="(\d+)"[^>]*STRING="([^"]*)"', x):
        X, s = m.groups()
        if not s.startswith('今昔物語卷'): continue
        mm = R.search(s.strip())
        if not mm or not re.search('[百千]', mm.group(1)): continue
        n = val(mm.group(1)); side = 'R' if int(X) > 2394 else 'L'
        if side == 'R' and n % 2 == 0: off = k - n // 2
        elif side == 'L' and n % 2 == 1: off = k - (n - 1) // 2
        else: continue
        seq.append((k, side, n, off))
prev = None
for i, (k, side, n, off) in enumerate(seq):
    if off != prev and i + 2 < len(seq) and seq[i + 1][3] == off and seq[i + 2][3] == off:
        print(f's{k:03d}{side}', n, 'OFFSET', off); prev = off
print(len(seq), 'readings')
