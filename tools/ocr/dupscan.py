# dupscan.py WORKDIR... : 組み上げた本文 (final/) で、NDLOCR の読みより多く出る 8 字以上の並びを探す (突き合わせで句が二重になった所の見つけ出し)
import sys, re, json, os, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kyuji import key
for W in sys.argv[1:]:
    meta = json.load(open(f'{W}/ndlp/meta.json'))
    for f in sorted(os.listdir(f'{W}/final')):
        pid = f[:-4]
        fin = ''.join(key(c) for c in re.sub(r'[\s「」『』。、・]', '', open(f'{W}/final/{f}').read()))
        ndl = ''.join(key(c) for c in re.sub(r'[\s「」『』。、・]', '', unicodedata.normalize('NFC', ''.join(l['s'] for l in meta.get(pid, {}).get('lines', [])))).replace('〳〵', '〱').replace('〴〵', '〲'))
        seen = set()
        for i in range(len(fin) - 8):
            s = fin[i:i + 8]
            if s in seen or re.fullmatch(r'[ヽゝ〱。、」「ハ]+', s): continue
            if fin.count(s) > max(1, ndl.count(s)):
                seen.add(s); print(W, pid, s, fin.count(s), ndl.count(s))
