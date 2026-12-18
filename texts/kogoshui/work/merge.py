#!/usr/bin/env python3
"""起こし係 4 本の raw/kohon-0N.txt → raw/kohon.txt (段落 1 行、ページの印 ⟨pN⟩ を段落の中に残す)。cd $W && python3 merge.py
継ぎ目: 01 の末で開いた割注を 02 の頭が開き直しているので、02 の頭の 〔 を落とす。頭注 (NOTE) は raw/kohon-notes.txt へ。"""
import glob, re
paras, notes, cur = [], [], ''
for k, f in enumerate(sorted(glob.glob('raw/kohon-0[1-4].txt'))):
    first = True
    for l in open(f, encoding='utf-8').read().split('\n'):
        l = l.strip()
        if not l: continue
        if l.startswith('NOTE'): notes.append(l); continue
        m = re.match(r'## p(\d+)', l)
        if m: cur += f'⟨p{m.group(1)}⟩'; pg = True; continue
        if k == 1 and first and l.startswith('〔') and cur.count('〔') > cur.count('〕'): l = l[1:]
        if first or pg:  # ページの頭はつなぐ
            cur += l
        else:
            paras.append(cur); cur = l
        first = pg = False
paras.append(cur)
paras = [p for p in paras if p]
# ページの印だけの段落を次へ寄せる
out = []
for p in paras:
    if out and re.fullmatch(r'(⟨p\d+⟩)+', out[-1]): out[-1] += p
    else: out.append(p)
open('raw/kohon.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
open('raw/kohon-notes.txt', 'w', encoding='utf-8').write('\n'.join(notes) + '\n')
for i, p in enumerate(out, 1): print(i, len(p), p[:40])
