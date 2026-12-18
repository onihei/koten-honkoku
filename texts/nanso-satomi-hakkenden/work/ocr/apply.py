# apply.py WORKDIR NAME
# Opus の起こし (opus/ID.txt) に、判定 (verdicts*.json) と機械の決め (autos.json の ndl:* の規則) を当て、
#   final/ID.txt      … ページごとの本文 (底本の 1 行 = 1 行、底本の字形は読み手の見たまま)
#   NAME.txt          … range.txt の順に組み立てた本文。各ページの前に「〔p.N〕」の行 (N は pages.tsv の刷られたページ番号)
#   NAME.shin.txt     … 同じものを新字体に揃えたもの (kyuji.KANJI だけを当てる。小書きかな・踊り字はそのまま)
import sys, json, re, os, unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kyuji import shin_text

W, NAME = sys.argv[1], sys.argv[2]
d = []; autos = []
for f in sorted(os.listdir(W)):  # disputes.json と、遅れてそろったページの disputes-SUFFIX.json
    if re.fullmatch(r'disputes(-\w+)?\.json', f): d += json.load(open(f'{W}/{f}'))
    if re.fullmatch(r'autos(-\w+)?\.json', f): autos += json.load(open(f'{W}/{f}'))
v = {}
for f in sorted(os.listdir(W)):
    if f.startswith('verdicts') and f.endswith('.json'):
        for x in json.load(open(f'{W}/{f}')): v[x['id']] = x
pno = {}
for line in open(f'{W}/pages.tsv'):
    f = line.rstrip('\n').split('\t'); pno[f[0]] = f[1]
rng = [l.split()[0] for l in open(f'{W}/range.txt') if l.strip() and not l.startswith('#')]
os.makedirs(f'{W}/final', exist_ok=True)
fixes = [l.rstrip('\n').split('\t') for l in open(f'{W}/fixes.tsv') if l.strip() and not l.startswith('#')] if os.path.exists(f'{W}/fixes.tsv') else []
fixes = [(f[0], f[1].replace('\\n', '\n'), f[2].replace('\\n', '\n'), f[3] if len(f) > 3 else '') for f in fixes]
cnt = {}; parts = []
for pid in rng:
    raw = open(f'{W}/opus/{pid}.txt').read()
    raw = unicodedata.normalize('NFC', re.sub(r'〔？〕', '', raw)).replace('〳〵', '〱').replace('〴〵', '〲')
    idx = [i for i, c in enumerate(raw) if not c.isspace()]
    edits = []
    todo = [(x['j1'], x['j2'], x, v.get(x['id'])) for x in d if x['page'] == pid]
    todo += [(x['j1'], x['j2'], x, {'pick': 'A'}) for x in autos if x['page'] == pid and x['rule'].startswith('ndl:')]
    for j1, j2, x, r in todo:
        pk = r['pick'] if r else 'none'; cnt[pk] = cnt.get(pk, 0) + 1
        if pk == 'A': new = x['ndl']
        elif pk == 'X': new = r['text']
        elif pk == '?': new = x['opus'] + '〔？〕'
        else: continue
        a = idx[j1] if j1 < len(idx) else len(raw)
        b = idx[j2 - 1] + 1 if j2 > j1 else a
        edits.append((a, b, new))
    for a, b, new in sorted(edits, reverse=True):
        span = raw[a:b]
        if new and '\n' in span and '\n' not in new:  # 置きかえる範囲が行の切れ目をまたぐときは、切れ目を同じ字の位置に残す
            k = min(len(new), len(span[:span.index('\n')].replace(' ', '')))
            new = new[:k] + '\n' + new[k:]
        raw = raw[:a] + new + raw[b:]
    raw = '\n'.join(re.sub(r'[ 　]', '', l) for l in raw.split('\n')).strip('\n')
    for pg, a, b, why in fixes:  # 主翻訳者の手直し (fixes.tsv: ページ ID、直す前、直した後、理由。直す前の字の並びはそのページに 1 回だけあること)
        if pg != pid: continue
        assert raw.count(a) == 1, (pid, a, raw.count(a))
        raw = raw.replace(a, b)
    open(f'{W}/final/{pid}.txt', 'w').write(raw + ('\n' if raw else ''))
    if raw: parts.append(f'〔p.{pno.get(pid, "?")}〕\n{raw}')
text = '\n'.join(parts) + '\n'
open(f'{W}/{NAME}.txt', 'w').write(text)
open(f'{W}/{NAME}.shin.txt', 'w').write(shin_text(text))
print(cnt, sum(len(re.sub(r'\s', '', p.split('\n', 1)[1])) for p in parts), 'chars')
