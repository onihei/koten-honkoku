#!/usr/bin/env python3
"""第 6 冊の巻ごとの本文 (genbun/<巻>/<巻>.txt・.shin.txt) を 1 本につなぐ → genbun/hakkenden6.txt・hakkenden6.shin.txt。
巻の前に「〔巻 NAME〕」の行。まだ組み上がっていない巻は飛ばす (prep.py は回ごとに段を数えるので、あとから巻が足されても先の回の番号は変わらない)。
"""
import os, sys
S = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, f'{S}/ocr')
from kyuji import shin_text
ORDER = ['9-37', '9-38', '9-39', '9-40', '9-go', '9-41', '9-42a', '9-42b', '9-43', '9-45', '9-fu', '9-46', '9-47a', '9-47b', '9-48', '9-49', '9-50', '9-51', '9-52', '9-53a', '9-53b']
out = []
for v in ORDER:
    p = f'{S}/genbun/{v}/{v}.txt'
    if not os.path.exists(p): print('skip', v); continue
    t = open(p, encoding='utf-8').read().rstrip('\n')
    out.append(f'〔巻 {v}〕\n{t}')
text = '\n'.join(out) + '\n'
open(f'{S}/genbun/hakkenden6.txt', 'w', encoding='utf-8').write(text)
open(f'{S}/genbun/hakkenden6.shin.txt', 'w', encoding='utf-8').write(shin_text(text))
print(len(text), 'chars')
