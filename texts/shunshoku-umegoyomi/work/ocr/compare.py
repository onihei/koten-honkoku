# compare.py WORKDIR ID... : 古典籍 OCR-Lite (kotenp/ID.txt) と Opus (opus/ID.txt) の本文を字の列で突き合わせ、食い違いを出す。
# Opus のふりがな (｜…《…》) と 〔？〕 は外し、〔割注：…〕 は中の字だけ残す。。・「」 と字間の空きは比べない (句読点の食い違いは数だけ出す)。
import sys, re, difflib

W = sys.argv[1]
PUNCT = set('。、「」『』〽・ 　')


def norm(s):
    s = re.sub(r'《[^》]*》', '', s).replace('｜', '').replace('〔？〕', '')
    s = re.sub(r'〔割注：([^〕]*)〕', r'\1', s)
    return s


tot = dict(n=0, d=0, p=0)
for pid in sys.argv[2:]:
    k = norm(open(f'{W}/kotenp/{pid}.txt').read()); o = norm(open(f'{W}/opus/{pid}.txt').read())
    kc = ''.join(c for c in k if c not in PUNCT and c != '\n'); oc = ''.join(c for c in o if c not in PUNCT and c != '\n')
    kp = sum(c == '。' for c in k); op = sum(c == '。' for c in o)
    sm = difflib.SequenceMatcher(None, kc, oc, autojunk=False)
    ds = [(t, kc[i1:i2], oc[j1:j2], oc[max(0, j1 - 6):j1], oc[j2:j2 + 6]) for t, i1, i2, j1, j2 in sm.get_opcodes() if t != 'equal']
    print(f'== {pid}: koten {len(kc)} 字 / opus {len(oc)} 字、食い違い {len(ds)}、「。」 koten {kp} / opus {op}')
    for t, a, b, pre, post in ds:
        print(f'  {pre}[{a} | {b}]{post}')
    tot['n'] += len(oc); tot['d'] += len(ds)
print(f'計 {tot["n"]} 字、食い違い {tot["d"]}')
