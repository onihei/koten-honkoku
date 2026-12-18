#!/usr/bin/env python3
"""第 4 冊の巻ごとの本文 (genbun/<巻>/<巻>.txt・.shin.txt) を 1 本につなぐ → genbun/hakkenden4.txt・hakkenden4.shin.txt。
巻の前に「〔巻 NAME〕」の行。まだ組み上がっていない巻は飛ばす (prep.py は回ごとに段を数えるので、あとから巻が足されても先の回の番号は変わらない)。
"""
import os, sys
S = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, f'{S}/ocr')
from kyuji import shin_text
ORDER = ['9-fu1', '9-7', '9-8', '9-9', '9-10', '9-11', '9-12a', '9-12b', '9-fu2', '9-13', '9-15', '9-16', '9-17', '9-18', '9-zei', '9-19', '9-20', '9-21']
out = []
for v in ORDER:
    p = f'{S}/genbun/{v}/{v}.txt'
    if not os.path.exists(p): print('skip', v); continue
    t = open(p, encoding='utf-8').read().rstrip('\n')
    out.append(f'〔巻 {v}〕\n{t}')
text = '\n'.join(out) + '\n'
open(f'{S}/genbun/hakkenden4.txt', 'w', encoding='utf-8').write(text)
open(f'{S}/genbun/hakkenden4.shin.txt', 'w', encoding='utf-8').write(shin_text(text))
print(len(text), 'chars')
