#!/usr/bin/env python3
"""第 3 冊の巻ごとの本文 (genbun/<巻>/<巻>.txt・.shin.txt) を 1 本につなぐ → genbun/hakkenden3.txt・hakkenden3.shin.txt。
巻の前に「〔巻 NAME〕」の行。まだ組み上がっていない巻は飛ばす (prep.py は回ごとに段を数えるので、あとから巻が足されても先の回の番号は変わらない)。
有朋堂の画像に欠けていた p.345・p.346 は lacuna/merged.txt (明治の活字本から主翻訳者が起こしたもの) を「〔補〕」の行のあとに入れる。"""
import os, sys
S = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, f'{S}/ocr')
from kyuji import shin_text
ORDER = ['8-jo', '8-1', '8-2', '8-3', '8-4a', '8-4b', '8-5', '8-6', '8-7', '8-8a', '8-8b', '9-1', '9-2', '9-3', '9-4', '9-5', '9-6']
lac = {}
for blk in open(f'{S}/lacuna/merged.txt', encoding='utf-8').read().split('## ')[1:]:
    k, body = blk.split('\n', 1); lac[k.strip()] = body.strip()
NOTE = '〔補〕明治の活字本 (NDL pid 879188 コマ {}) から起こした'
out = []
for v in ORDER:
    p = f'{S}/genbun/{v}/{v}.txt'
    if not os.path.exists(p): print('skip', v); continue
    t = open(p, encoding='utf-8').read().rstrip('\n')
    if v == '8-8a':  # p.344 の終わりの「獨」に続く第八十九回の結び (p.345)
        t += '\n〔p.345〕\n' + NOTE.format('32') + '\n' + lac['1']
    if v == '8-8b':  # 巻之八下套の頭と第九十回の書き出し (p.346)
        t = '〔p.346〕\n' + NOTE.format('33') + '\n' + lac['2'] + '\n' + t
    out.append(f'〔巻 {v}〕\n{t}')
text = '\n'.join(out) + '\n'
open(f'{S}/genbun/hakkenden3.txt', 'w', encoding='utf-8').write(text)
open(f'{S}/genbun/hakkenden3.shin.txt', 'w', encoding='utf-8').write(shin_text(text))
print(len(text), 'chars')
