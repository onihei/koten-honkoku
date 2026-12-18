#!/usr/bin/env python3
"""判定の「?」のうち、解像度で見分けられない字の組 (玆/茲、麽/麼、尶/尷) だけの食い違いを B に決める (第 4 冊で足した。kyuji.py の FOLD にも足したので、あとから作る突き合わせには出てこない)。
使い方: python3 vol4/resolve.py genbun/9-7 …"""
import json, sys, glob
PAIRS = [set('玆茲'), set('麽麼'), set('尶尷')]
for W in sys.argv[1:]:
    d = {}
    for f in glob.glob(f'{W}/disputes*.json'): d.update({x['id']: x for x in json.load(open(f))})
    for f in glob.glob(f'{W}/verdicts*.json'):
        v = json.load(open(f)); n = 0
        for x in v:
            dd = d.get(x['id'], {})
            if x['pick'] == '?' and any(set(dd.get('ndl', '') + dd.get('opus', '')) <= p for p in PAIRS):
                x['pick'] = 'B'; x['note'] = x.get('note', '') + ' (主翻訳者: 見分けられない字の組なので B)'; n += 1
        json.dump(v, open(f, 'w'), ensure_ascii=False, indent=0); print(f, n)
