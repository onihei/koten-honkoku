#!/usr/bin/env python3
"""起こし (raw/kohon.txt) とウィキソース (raw/wikisource.txt) を、字体をならして字の並びで比べる → notes/kdiff.tsv。cd $W && python3 kdiff.py
系統の違う本なので、違いの多くは正しい。校正係が画像で一つずつ判定する材料。"""
import collections, difflib, re, sys
sys.path.insert(0, '../scripts')
from ynorm import MAP
V = dict(zip('奘戔鳴靑卽產彥姬劒劔劍敕歲狹爲歷靈說絕擧與舊來國萬禮經號', '弉戔嗚青即産彦姫剣剣剣勅歳狭為歴霊説絶挙与旧来国万礼経号'))
PUN = re.compile(r'[、。・，．（）〔〕\s「」]')


def nc(c):
    c = V.get(c, c)
    return MAP.get(c, c)


k = open('raw/kohon.txt', encoding='utf-8').read()
K, pg, cur = '', [], 7
for m in re.finditer(r'⟨p(\d+)⟩|\[\?\]|.', k, re.S):
    if m.group(1): cur = int(m.group(1)); continue
    c = m.group(0)
    if c == '[?]' or PUN.match(c): continue
    K += nc(c); pg.append(cur)
w = open('raw/wikisource.txt', encoding='utf-8').read()
w = w[w.find('古語拾遺一卷'):w.find('{{PD-old}}')]
w = re.sub(r'\{\{\*\|', '', w).replace('}}', '')
Wt = ''.join(nc(c) for c in PUN.sub('', w))
sm = difflib.SequenceMatcher(None, K, Wt, autojunk=False)
out = []
for op, a1, a2, b1, b2 in sm.get_opcodes():
    if op == 'equal': continue
    kind = {'insert': '起こしに無い', 'delete': '起こしにだけある', 'replace': '字が違う'}[op]
    out.append(f'{len(out) + 1}\tp{pg[min(a1, len(pg) - 1)]}\t{kind}\t…{K[max(0, a1 - 8):a1]}【{K[a1:a2]}】{K[a2:a2 + 6]}…\tウィキソース【{Wt[b1:b2]}】')
open('notes/kdiff.tsv', 'w', encoding='utf-8').write('番号\tページ\t種類\t起こし (新字にならした形)\tウィキソース\n' + '\n'.join(out) + '\n')
print(len(out), collections.Counter(o.split('\t')[1] for o in out))
