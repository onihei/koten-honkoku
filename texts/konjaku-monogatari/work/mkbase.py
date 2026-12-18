#!/usr/bin/env python3
"""起こした底本 (ページで切った作業場ごとのファイル) → 巻ごとの底本 src/base/NN.txt。cd $W && python3 mkbase.py

組み立ての決め (notes/ocr-state.md の「巻の境」):
- 國史大系 の作業場 01〜16 (p.1〜976) と 22〜31 (p.977〜1542) はページの順につなぎ、巻の見出し「今昔物語(集)卷(之)第N」の行で切る。
  見出しの前の行は前の巻の終わり (巻十五 の頭の 1 行 → 巻十四、巻廿二 の頭 9 行 → 巻十六 (國史大系 は 十七〜廿一 を載せない)、
  巻廿三・廿六・廿七・廿八・三十 の頭も同じ)。巻廿六 の頭の「（文缺）」は巻廿五 の終わりの話の注。
- 巻十七・十九・二十 は『攷証今昔物語集』中 (kosho-chu/genbun/17・19・20)。巻二十 の終わりの 第四十五・四十六 は HathiTrust の本
  (kosho-chu/ht/20-tail.txt、ページ印は〔p.1091〕〜〔p.1094〕を足す)。
- 巻廿九 は 國史大系 の 第九 の題から 第十七 の終わりまで (p.1392〜1409 の間の紙が無い) を、攷証 上 の 第九〜十七 (kosho/genbun/29k、
  最初の 9 行は 第八 の終わりで 國史大系 と重なるので外す) に入れ替える。
- 字の数を確かめる: 入れたファイルの字 (ページ印・空白を除く) = 出した巻の字 + 外した字 (29k の頭・29 の入れ替えた所・巻の見出しは数えて残す)。
"""
import os, re
W = os.path.dirname(os.path.abspath(__file__))
KOKUSHI_A = ['01', '02', '03', '04', '05', '06', '07', '09', '10', '11', '12', '13', '14', '15', '16']
KOKUSHI_B = ['22', '23', '24', '25', '26', '27', '28', '29', '30', '31']
NUM = '一二三四五六七八九十廿卅'
HEAD = re.compile(r'^今昔物語集?卷之?第([' + NUM + r']+)$')
KAN = {'一': 1, '二': 2, '三': 3, '四': 4, '五': 5, '六': 6, '七': 7, '八': 8, '九': 9}


def k2i(s):
    s = s.replace('廿', '二十').replace('卅', '三十')
    n = cur = 0
    for c in s:
        if c == '十': n += (cur or 1) * 10; cur = 0
        else: cur = KAN[c]
    return n + cur


def chars(t): return len(re.sub(r'〔p\.[^〕]*〕|\s', '', t))


def lines(path): return [l.rstrip('\n') for l in open(f'{W}/{path}', encoding='utf-8') if l.strip()]


def split_stream(names):
    """ファイルをつないで巻の見出しで切る。(見出しの前の行, {巻: 行})"""
    ls = []
    for n in names:
        src = lines(f'genbun/{n}/{n}.txt')
        if n == '29':
            src = splice29(src)
        ls += src
    pre, vols, cur = [], {}, None
    page = None
    for l in ls:
        if l.startswith('〔p.'):
            page = l
            continue
        m = HEAD.match(l.strip())
        if m:
            cur = k2i(m.group(1))
            vols[cur] = [page, l] if page else [l]
            page = None
            continue
        if page:
            (vols[cur] if cur else pre).append(page)
            page = None
        (vols[cur] if cur else pre).append(l)
    return pre, vols


DROPPED = 0


def splice29(src):
    global DROPPED
    k = lines('kosho/genbun/29k/29k.txt')
    ki = next(i for i, l in enumerate(k) if l.endswith('語第九'))
    a = next(i for i, l in enumerate(src) if re.search(r'語第九。$', l))
    b = next(i for i, l in enumerate(src) if re.search(r'語第十八。$', l))
    DROPPED += chars('\n'.join(k[:ki])) + chars('\n'.join(src[a:b]))
    # 入れ替えた所の後ろに p.1409 の印があれば残す (第十八 の題の前)
    keep = [l for l in src[a:b] if l == '〔p.1409〕']
    return src[:a] + k[ki:] + keep + src[b:]


def main():
    out = {}
    preA, A = split_stream(KOKUSHI_A)
    preB, B = split_stream(KOKUSHI_B)
    assert not preA, preA[:3]
    out.update(A)
    # 巻廿二 の頭 (見出しの前) は 巻十六 の終わり
    out[16] = out[16] + [l for l in preB]
    out.update(B)
    # 各巻の見出しの前の行は B の split で前の巻に入っている (split_stream は見出しの前の行を前の巻に足す)
    for v in ('17', '19', '20'):
        ls = lines(f'kosho-chu/genbun/{v}/{v}.txt')
        if v == '20':
            ls += ['〔p.1091〕'] + lines('kosho-chu/ht/20-tail.txt')
        if not any(HEAD.match(l) for l in ls[:3]):
            ls.insert(1, f'今昔物語集卷第{ {"19": "十九", "20": "二十"}[v] }'.replace(' ', ''))
        out[int(v)] = ls
    os.makedirs(f'{W}/src/base', exist_ok=True)
    total_out = 0
    for v in sorted(out):
        t = '\n'.join(out[v]) + '\n'
        open(f'{W}/src/base/{v:02d}.txt', 'w', encoding='utf-8').write(t)
        total_out += chars(t)
        first = next(l for l in out[v] if not l.startswith('〔p.'))
        print(f'{v:02d}', chars(t), first[:20], '…', out[v][-1][-20:])
    src = sum(chars(open(f'{W}/genbun/{n}/{n}.txt', encoding='utf-8').read()) for n in KOKUSHI_A + KOKUSHI_B)
    src += sum(chars(open(f'{W}/kosho-chu/genbun/{v}/{v}.txt', encoding='utf-8').read()) for v in ('17', '19', '20'))
    src += chars(open(f'{W}/kosho/genbun/29k/29k.txt', encoding='utf-8').read()) + chars(open(f'{W}/kosho-chu/ht/20-tail.txt', encoding='utf-8').read())
    added = len('今昔物語集卷第十九') + len('今昔物語集卷第二十')
    print('入れた字', src, '出した字', total_out, '外した字', DROPPED, '足した見出し', added,
          'OK' if src - DROPPED + added == total_out else 'NG')


main()
