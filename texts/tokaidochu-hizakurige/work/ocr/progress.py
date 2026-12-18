# progress.py : genbun/*/ の記録から README の進み具合の表の行を作る
import os, json, re, glob
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMES = {'0-jo': ('一九の序 (前付)', 'jo'), 'hottan': ('初編卷之上 (発端)', 'hottan'), '1-2': ('初編卷之中', 'shohen-chu'), '1-3': ('初編卷之下', 'shohen-ge'),
         '2-1': ('二編卷之上', 'nihen-jo'), '2-2': ('二編卷之中', 'nihen-chu'), '2-3': ('二編卷之下', 'nihen-ge'),
         '3-1': ('三編卷之上', 'sanpen-jo'), '3-2': ('三編卷之中', 'sanpen-chu'), '3-3': ('三編卷之下', 'sanpen-ge'),
         '4-1': ('四編卷之上', 'yonhen-jo'), '4-2': ('四編卷之下', 'yonhen-ge'), '5-1': ('五編卷之上', 'gohen-jo'), '5-2': ('五編卷之下', 'gohen-ge'),
         '6-1': ('六編卷之上', 'rokuhen-jo'), '6-2': ('六編卷之下', 'rokuhen-ge'), '7-1': ('七編卷之上', 'nanahen-jo'), '7-2': ('七編卷之下', 'nanahen-ge'),
         '8-1': ('八編卷之上', 'hachihen-jo'), '8-2': ('八編卷之下', 'hachihen-ge'), '9-1': ('九編卷之上', 'kyuhen-jo'), '9-2': ('九編卷之下', 'kyuhen-ge'),
         '10-1': ('十編卷之上', 'juhen-jo'), '10-2': ('十編卷之下', 'juhen-ge')}
for k, (title, name) in NAMES.items():
    W = f'{D}/genbun/{k}'
    if not os.path.exists(f'{W}/{name}.txt'): continue
    pages = [l.split()[0] for l in open(f'{W}/range.txt') if l.strip() and not l.startswith('#')]
    pno = dict(l.rstrip('\n').split('\t')[:2] for l in open(f'{W}/pages.tsv'))
    t = open(f'{W}/{name}.txt').read()
    chars = len(re.sub(r'\s|〔p\.[^〕]+〕', '', t))
    autos = len(json.load(open(f'{W}/autos.json')))
    c = {'A': 0, 'B': 0, 'X': 0, '?': 0}
    for f in glob.glob(f'{W}/verdicts*.json'):
        for x in json.load(open(f)): c[x['pick']] += 1
    print(f"| {title} | `genbun/{k}` (`{name}`) | p.{pno[pages[0]]}〜{pno[pages[-1]]} | {chars:,} | {autos} | {c['A']} / {c['B']} / {c['X']} / {c['?']} |")
