# tochu.py WORKDIR NAME : NDLOCR が「割注」とした頭注を、TEXTBLOCK (1 つの注) ごとに 1 行にして NAME.tochu.txt に書く
# 頭注は NDLOCR だけの読みで、Opus と突き合わせていない (未照合)。各ページの前に「〔p.N〕」。
import sys, re, json
W, NAME = sys.argv[1], sys.argv[2]
meta = json.load(open(f'{W}/ndlp/meta.json'))
pno = dict(l.rstrip('\n').split('\t')[:2] for l in open(f'{W}/pages.tsv'))
rng = [l.split()[0] for l in open(f'{W}/range.txt') if l.strip() and not l.startswith('#')]
out = []
for pid in rng:
    g = meta.get(pid, {}).get('gutter')
    if g is None: continue
    x = open(f'{W}/ndl/{pid[:4]}.xml').read()
    notes = []
    for blk in re.findall(r'<TEXTBLOCK[^>]*>(.*?)</TEXTBLOCK>', x, re.S):
        ls = re.findall(r'<LINE TYPE="割注" X="(\d+)" Y="\d+" WIDTH="(\d+)"[^>]*STRING="([^"]*)"', blk)
        ls = [s for X, Wd, s in ls if (int(X) + int(Wd) // 2 > g) == (pid[4] == 'R')]
        if ls: notes.append(''.join(s.strip() for s in ls))
    if notes: out.append(f'〔p.{pno.get(pid, "?")}〕\n' + '\n'.join(notes))
open(f'{W}/{NAME}.tochu.txt', 'w').write('\n'.join(out) + '\n')
print(sum(len(o.split('\n')) - 1 for o in out), 'notes')
