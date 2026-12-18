# wsapply.py WORK NAME : Opus の起こし (WORK/genbun/all/opus/ID.txt) に、判定 (genbun/all/verdicts-*.json) と主翻訳者の直し (genbun/all/fixes.tsv) を当てて、
#   genbun/all/final/ID.txt  … ページごとの本文
#   genbun/all/NAME.txt      … pages.tsv の順に組み立てた本文。各ページの前に「〔p.N〕」の行
# 『古事記』の kapply.py を共通にしたもの (『日本書紀』2026-12-06 から)。wsdiff.py の kdiff.json を読む。
# WORK/wsconf.py に post(s) があれば、ページの本文を最後にそれに通す (作品ごとの字の戻しなど)。
# を作る。判定は kdiff.json の番号で: pick A (ウィキソースの字) / X (text の字) なら起こしを直す、B / ? なら起こしのまま。
# 字の数が同じなら 1 字ずつ置き換える (間の句読点を残す)。違えば起こしの字の範囲を置き換える (範囲の中の句読点は消えるので、
# 範囲に句読点・〔〕があれば警告を出す。判定係の X の text に句読点を入れて直す)。
# fixes.tsv: ページID ⇥ 直す前 ⇥ 直した後 ⇥ 理由 (ページの中で 1 か所だけ当たること)
import os, json, re, sys, importlib.util

D = os.path.abspath(sys.argv[1]); NAME = sys.argv[2]
G = f'{D}/genbun/all'
spec = importlib.util.spec_from_file_location('wsconf', f'{D}/wsconf.py')
C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
rows = {r['id']: r for r in json.load(open(f'{G}/kdiff.json'))}
v = {}
for f in sorted(os.listdir(G)):
    if f.startswith('verdicts') and f.endswith('.json'):
        for x in json.load(open(f'{G}/{f}')): v[int(x['id'])] = x
pages = [l.split('\t') for l in open(f'{G}/pages.tsv').read().split('\n') if l]
text = {pid: open(f'{G}/opus/{pid}.txt').read() for pid, _ in pages if os.path.exists(f'{G}/opus/{pid}.txt')}
pages = [p for p in pages if p[0] in text]
edits = {pid: [] for pid, _ in pages}  # (start, end, new)
cnt = {'A': 0, 'B': 0, 'X': 0, '?': 0, 'none': 0}
for i, r in rows.items():
    x = v.get(i)
    if not x: cnt['none'] += 1; continue
    pick = x['pick']; cnt[pick] = cnt.get(pick, 0) + 1
    if pick in ('B', '?'): continue
    new = r['ws'] if pick == 'A' else x.get('text', '')
    locs = r['locs']
    if r['opus'] and len(new) == len(locs):
        for (pid, off), c in zip(locs, new): edits[pid].append((off, off + 1, c))
    elif r['opus']:
        pid = locs[0][0]
        if any(p != pid for p, _ in locs): print('skip (ページをまたぐ)', i, r); continue
        s, e = locs[0][1], locs[-1][1] + 1
        mid = text[pid][s:e]
        if re.search(r'[。、〔〕〘〙（）\n]', mid) and pick == 'A': print('warn (範囲に句読点)', i, repr(mid), '→', new)
        edits[pid].append((s, e, new))
    else:
        pid, off = locs[0]
        if off is None: off = len(text[pid].rstrip('\n'))
        edits[pid].append((off, off, new))
os.makedirs(f'{G}/final', exist_ok=True)
fixes = [l.split('\t') for l in open(f'{G}/fixes.tsv').read().split('\n') if l.strip() and not l.startswith('#')] if os.path.exists(f'{G}/fixes.tsv') else []
out = []
for pid, pno in pages:
    s = text[pid]
    for a, b, new in sorted(edits[pid], key=lambda e: (e[0], e[1]), reverse=True):
        s = s[:a] + new + s[b:]
    for f in fixes:
        if f[0] != pid: continue
        old, nw = f[1].replace('\\n', '\n'), f[2].replace('\\n', '\n')
        if s.count(old) != 1: print('fix が 1 か所に当たらない', f); continue
        s = s.replace(old, nw)
    s = s.replace('〔？〕', '')
    if hasattr(C, 'post'): s = C.post(s)
    open(f'{G}/final/{pid}.txt', 'w').write(s)
    out.append(f'〔p.{pno}〕\n' + s.rstrip('\n') + '\n')
open(f'{G}/{NAME}.txt', 'w').write(''.join(out))
print(cnt, len(fixes), 'fixes')
