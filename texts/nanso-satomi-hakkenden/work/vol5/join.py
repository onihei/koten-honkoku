#!/usr/bin/env python3
"""第 5 冊の巻ごとの本文 (genbun/<巻>/<巻>.txt・.shin.txt) を 1 本につなぐ → genbun/hakkenden5.txt・hakkenden5.shin.txt。
巻の前に「〔巻 NAME〕」の行。まだ組み上がっていない巻は飛ばす (prep.py は回ごとに段を数えるので、あとから巻が足されても先の回の番号は変わらない)。
"""
import os, sys
S = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, f'{S}/ocr')
from kyuji import shin_text
ORDER = ['9-22', '9-23', '9-in', '9-24', '9-25', '9-26', '9-27', '9-28', '9-zei', '9-29', '9-30', '9-31', '9-32', '9-hyo', '9-33', '9-34', '9-35', '9-fu', '9-36']
out = []
for v in ORDER:
    p = f'{S}/genbun/{v}/{v}.txt'
    if not os.path.exists(p): print('skip', v); continue
    t = open(p, encoding='utf-8').read().rstrip('\n')
    out.append(f'〔巻 {v}〕\n{t}')
text = '\n'.join(out) + '\n'
open(f'{S}/genbun/hakkenden5.txt', 'w', encoding='utf-8').write(text)
open(f'{S}/genbun/hakkenden5.shin.txt', 'w', encoding='utf-8').write(shin_text(text))
print(len(text), 'chars')
