# wsauto.py WORK : wsdiff.py の食い違い (genbun/all/kdiff.json) のうち、WORK/wsconf.py の auto(行, 巻) が決めるものを
# genbun/all/verdicts-auto.json に書き、残りを genbun/all/kdiff-judge.tsv (判定係に回す分。列は kdiff.tsv と同じ) に書く。
import sys, os, json, importlib.util
W = os.path.abspath(sys.argv[1]); G = f'{W}/genbun/all'
os.chdir(W)
spec = importlib.util.spec_from_file_location('wsconf', f'{W}/wsconf.py')
C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
rows = json.load(open(f'{G}/kdiff.json'))
autos, rest = [], []
for r in rows:
    p = C.auto(r, r.get('vol')) if hasattr(C, 'auto') else None
    if p: autos.append({'id': r['id'], 'pick': p, 'note': 'auto'})
    else: rest.append(r)
json.dump(autos, open(f'{G}/verdicts-auto.json', 'w'), ensure_ascii=False, indent=0)
with open(f'{G}/kdiff-judge.tsv', 'w') as f:
    for r in rest:
        f.write(f"{r['id']}\t{r['page']}\tA={r['ws'] or '(なし)'}\tB={r['opus'] or '(なし)'}\t{r['ctx']}\n")
print(len(rows), 'diffs,', len(autos), 'auto,', len(rest), 'to judge')
