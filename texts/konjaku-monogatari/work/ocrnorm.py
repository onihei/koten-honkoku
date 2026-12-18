# apply.py のあとに必ず走らせる: python3 ocrnorm.py genbun/NN
# 漢字の踊り字は、刷りの形 (ミ の形の二の字点 〻 か 々 か) にかかわらず 々 にそろえる (OCR-NOTES)。
# 巻一〜十 は起こしの段階で 々 だけになっていた。巻十一 から 〻 と 々 が起こし係・判定係で分かれたのでそろえる。
# 漢字の後ろの ゝ (平仮名の踊り字の形で書かれたもの) も 々 にする。片仮名の ヽ・ヾ はそのまま。
# 〻 は漢字 (か、すでに 々 にした字) の後ろだけ 々 にする。仮名の後ろの 〻 は歌の仮名の繰り返し
# (巻卅 s760L「タドル〻〻〻モ」= タドルタドルモ) なので刷りの形のまま残す (巻卅 から。巻廿九 までは全部 々 にしていた)。
import sys, glob, os, re
W = sys.argv[1].rstrip('/')
NN = os.path.basename(W)
files = sorted(glob.glob(f'{W}/final/*.txt')) + [f for f in (f'{W}/{NN}.txt', f'{W}/{NN}.shin.txt') if os.path.exists(f)]
KANJI = '㐀-鿿豈-﫿\U00020000-\U0003134f'
KANJI_GE = re.compile(rf'(?<=[{KANJI}])ゝ')
KANJI_NI = re.compile(rf'(?<=[{KANJI}々])〻')
def ni(t):
    n = 0
    while True:
        t, k = KANJI_NI.subn('々', t)
        if not k:
            return t, n
        n += k
n = m = 0
for f in files:
    t = open(f).read()
    u, c = ni(t)
    u, d = KANJI_GE.subn('々', u)
    if c or d:
        open(f, 'w').write(u)
        n += c
        m += d
left = sum(open(f).read().count('〻') for f in files if f.endswith('.txt') and '/final/' in f)
print(f'{W}: 〻→々 {n}, 漢字の後の ゝ→々 {m}, 仮名の後に残した 〻 {left}')
