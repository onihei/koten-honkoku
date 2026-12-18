# wsdiff.py WORK [SUB] [VOL ...] : Opus の起こし (WORK/genbun/all/SUB/ID.txt、既定 opus) と、電子の対照本 (WORK/wsconf.py の ws_text) の
# 漢字の並びを巻ごとに比べ、食い違いを WORK/genbun/all/kdiff.json と kdiff.tsv に書く (SUB が opus 以外なら kdiff-SUB.*)。
# 句読点・括弧・割注の〔〕の位置は比べない (字だけ)。起こしの（ ）の中 (校訂者の足した諡号など) は比べない。
# 『古事記』の kdiff.py を共通にしたもの (『日本書紀』2026-12-06 から)。作品ごとの設定は WORK/wsconf.py:
#   VOLS (巻の数)、VOL_MARK (起こしの巻の題の行の正規表現。その行から次の巻)、FOLD (この作品だけの字の寄せ)、ws_text(i) (第 i 巻の対照本)
# VOL を並べると、その巻だけ比べる。起こしの無いページで切り、巻の題の無い切れ端は環境変数 SEGVOL の巻と比べる (途中までの試し)。
# tsv の列: 番号 ⇥ ページID ⇥ A=対照本 ⇥ B=起こし ⇥ 前の字［ ］後の字 (前後は起こしの字)
# json の locs: B の字のページとファイルの中の位置 (B が無いときは次の字の位置)
import sys, os, difflib, json, importlib.util
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kyuji import key as kkey

W = os.path.abspath(sys.argv[1])
SUB = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].isdigit() else 'opus'
ONLY = {int(a) for a in sys.argv[2:] if a.isdigit()}
os.chdir(W)
spec = importlib.util.spec_from_file_location('wsconf', f'{W}/wsconf.py')
C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
G = f'{W}/genbun/all'
SKIP = set('。、，；：「」『』？！（）()〔〕〘〙 　\n・“”')


def key(c):
    return kkey(C.FOLD.get(c, c))


def opus_vols(sub):
    """起こしの字を巻ごとに: [(巻の番号 or None, [(字, ページID, 位置)]), ...]。
    巻の題の行 (VOL_MARK) で次の巻に移る。題の行と巻の終わりの行 (「…終」) は比べない"""
    vols = [[None, []]]
    for line in open(f'{G}/pages.tsv'):
        pid = line.split('\t')[0]
        p = f'{G}/{sub}/{pid}.txt'
        if not os.path.exists(p):  # 起こしの無いページで切る (途中までの試し)
            if vols[-1][1]: vols.append([None, []])
            continue
        s = open(p).read()
        pos = 0
        for ln in s.split('\n'):
            t = ln.strip()
            if C.VOL_MARK.match(t):
                if vols[-1][1] or vols[-1][0]: vols.append([None, []])
                vols[-1][0] = vol_no(t)
            if C.VOL_MARK.match(t) or t.endswith('終'):
                pos += len(ln) + 1; continue
            i = 0
            while i < len(ln):
                if ln.startswith('〔？〕', i): i += 3; continue
                if ln[i] == '（':
                    j = ln.find('）', i); i = j + 1 if j > 0 else i + 1; continue
                if ln[i] not in SKIP: vols[-1][1].append((ln[i], pid, pos + i))
                i += 1
            pos += len(ln) + 1
    return vols


def vol_no(head):
    """「日本書紀卷第廿三」の類から巻の番号"""
    num = '一二三四五六七八九'
    k = head.find('卷第')
    if k < 0: return None
    n, t = 0, 0
    for ch in head[k + 2:]:
        if ch in num: t = num.index(ch) + 1
        elif ch == '十': n += (t or 1) * 10; t = 0
        elif ch == '廿': n += 20
        elif ch == '卅': n += 30
        else: break
    return n + t or None


def keys(seq):
    out = []
    for c in seq:
        out.append(out[-1] if c == '々' and out else key(c))
    return out


def compare(A, B, base):
    ka = keys(A); kb = keys([x[0] for x in B])
    sm = difflib.SequenceMatcher(None, ka, kb, autojunk=False)
    rows = []
    ops = sm.get_opcodes()
    # 起こしが巻の途中から・途中までのとき、端の「対照本にだけある」長い並びは比べる範囲の外
    while ops and ops[0][0] == 'delete' and ops[0][2] - ops[0][1] > 30: ops = ops[1:]
    while ops and ops[-1][0] == 'delete' and ops[-1][2] - ops[-1][1] > 30: ops = ops[:-1]
    for tag, i1, i2, j1, j2 in ops:
        if tag == 'equal': continue
        a = ''.join(A[i1:i2]); b = ''.join(x[0] for x in B[j1:j2])
        j = min(j1, len(B) - 1)
        pre = ''.join(x[0] for x in B[max(0, j1 - 6):j1]); post = ''.join(x[0] for x in B[j2:j2 + 6])
        locs = [(x[1], x[2]) for x in B[j1:j2]] or [(B[j][1], B[j][2] if j1 < len(B) else None)]
        rows.append({'id': base + len(rows) + 1, 'page': B[j][1], 'ws': a, 'opus': b, 'ctx': f'{pre}［ ］{post}', 'locs': locs})
    return rows


def main():
    rows = []
    stats = []
    for v, B in opus_vols(SUB):
        if not B: continue
        v = v or (int(os.environ['SEGVOL']) if os.environ.get('SEGVOL') else None)  # 題の無い切れ端は SEGVOL の巻
        if v is None or (ONLY and v not in ONLY): continue
        A = [c for c in C.ws_text(v) if c not in SKIP and not c.isascii()]
        r = compare(A, B, len(rows))
        for x in r: x['vol'] = v
        stats.append(f'卷{v}: ws {len(A)} / opus {len(B)} / diffs {len(r)}')
        rows += r
    suf = '' if SUB == 'opus' else '-' + SUB
    json.dump(rows, open(f'{G}/kdiff{suf}.json', 'w'), ensure_ascii=False, indent=0)
    with open(f'{G}/kdiff{suf}.tsv', 'w') as f:
        for r in rows:
            f.write(f"{r['id']}\t{r['page']}\tA={r['ws'] or '(なし)'}\tB={r['opus'] or '(なし)'}\t{r['ctx']}\n")
    print('\n'.join(stats)); print(len(rows), 'diffs')


if __name__ == '__main__':
    main()
