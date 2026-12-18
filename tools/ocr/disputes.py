# disputes.py WORKDIR
# range.txt に並べたページについて、NDLOCR の本文 (ndlp/meta.json) と Opus の起こし (opus/ID.txt) を字の列で突き合わせる。
# 旧字/新字・小書きかな・〻/ゝ は同じ字とみなす (kyuji.key)。決まった癖の食い違いは機械で決め (autos.json)、
# 残りを disputes.json に書く (loc = NDL の行番号・行内の位置・行の字数)。切り抜きは tiles.py が並べて作る。判定は judge-brief.md、当てるのは apply.py。
# 注意: 判定を済ませた後でこのスクリプトを走らせ直すと番号がずれる (disputes.json と判定・fixes.tsv は組で固定。組み直すときは apply.py だけを走らせる)。
import sys, re, json, os, difflib, unicodedata
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kyuji import key

W = sys.argv[1]
# 柱の形 (作品ごと): 環境変数 OCR_PILLAR に正規表現。膝栗毛は (膝栗毛)?([初二三四五六七八九十]編)?(卷|巻)?(之)?[上中下]?[〇一二三四五六七八九十]*
PILLAR = os.environ.get('OCR_PILLAR', '')
# 追加の突き合わせ: disputes.py WORKDIR SUFFIX p1,p2,… → disputes-SUFFIX.json / autos-SUFFIX.json (ID は ページ-SUFFIXnn)。先に作った disputes.json の番号を変えずに、遅れてそろったページだけを足す
SUF = sys.argv[2] if len(sys.argv) > 2 else ''
ONLY = set(sys.argv[3].split(',')) if len(sys.argv) > 3 else None
meta = json.load(open(f'{W}/ndlp/meta.json'))
os.makedirs(f'{W}/crops', exist_ok=True)


def nn(s):
    s = unicodedata.normalize('NFC', s)  # 互換漢字 (U+F900〜) を通常の字に
    s = s.replace('〳〵', '〱').replace('〴〵', '〲').replace('／＼', '〱')
    return s.replace('.', '。').replace(',', '、')


def auto_rule(na, ob, nxt, Bk_empty):
    # 発端の判定で、毎回同じ側が正しかった食い違い
    if na in ('。', '、', '') and ob in ('」', '', '「') and (ob or nxt == '」'): return 'opus:bracket'  # NDL は「」を「。」に読み、「 を落とす
    if na and set(na) <= set('よょ') and set(ob) <= set('ゝ'): return 'opus:ゝ'  # NDL は ゝ を よ と読む
    if PILLAR and ob == '' and len(na) >= 2 and re.fullmatch(PILLAR, na): return 'opus:pillar'  # 柱の混入 (NDLOCR v1。v2 は柱を TYPE で分ける)
    if ob == '' and re.search(r'[―-]', na): return 'opus:tochu'  # 頭注 (「語―説明」) の混入
    # 「NDL の句・行の脱落 (Opus にだけ 4 字以上) は Opus を採る」規則 (膝栗毛の発端で 7/7) は、宇治拾遺物語 (NDLOCR v2) から外した。
    # v2 は行の途中の句をよく落とす (1 巻に 10〜30) ので、機械で採ると Opus だけの読み (記憶から補った句も見分けられない) が残る。判定に回す。
    if os.environ.get('OCR_NDL_DROP_AUTO') and na == '' and len(ob) >= 4: return 'opus:ndl-drop'
    if '★' in na: return 'opus:star'  # NDL が読めない字に ★ を出す
    if na == '' and ob and set(ob) <= set('〔〕'): return 'opus:warichu-mark'  # 割注を〔〕で囲む印 (NDLOCR には無い)
    # 「ゐ / る は NDL を採る」規則 (発端 3/3 から) は、起こしの指示で ゐ に気をつけさせたあとの巻では外れが多かったので外した (README)
    return None


rng = [l.split()[0] for l in open(f'{W}/range.txt') if l.strip() and not l.startswith('#')]
out = []; autos = []; stats = {}; ac = {}
for pid in rng:
    if ONLY is not None and pid not in ONLY: continue
    if not os.path.exists(f'{W}/opus/{pid}.txt'): continue
    lines = meta.get(pid, {}).get('lines', [])
    A = []; pos = []
    for li, l in enumerate(lines):
        s = nn(l['s'])
        for k, c in enumerate(s):
            if c.isspace(): continue
            A.append(c); pos.append((li, k, len(s)))
    braw = nn(re.sub(r'〔？〕', '', open(f'{W}/opus/{pid}.txt').read()))
    Bk = [c for c in braw if not c.isspace()]
    if not Bk: stats[pid] = (len(A), 0, 0); continue  # 挿絵だけのページ
    sm = difflib.SequenceMatcher(None, [key(c) for c in A], [key(c) for c in Bk], autojunk=False)
    n = 0
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == 'equal': continue
        na = ''.join(A[i1:i2]); ob = ''.join(Bk[j1:j2])
        r = auto_rule(na, ob, ''.join(Bk[j2:j2 + 1]), False)
        if r:
            autos.append(dict(page=pid, j1=j1, j2=j2, ndl=na, opus=ob, rule=r)); ac[r] = ac.get(r, 0) + 1; continue
        n += 1; did = f'{pid}-{SUF}{n:02d}'
        li, k, L = pos[min(i1, len(A) - 1)]; l = lines[li]
        out.append(dict(id=did, page=pid, j1=j1, j2=j2, ndl=na, opus=ob, loc=[li, k, L],
                        before=''.join(Bk[max(0, j1 - 8):j1]), after=''.join(Bk[j2:j2 + 8])))
    stats[pid] = (len(A), len(Bk), n)
json.dump(out, open(f'{W}/disputes{"-" + SUF if SUF else ""}.json', 'w'), ensure_ascii=False, indent=1)
json.dump(autos, open(f'{W}/autos{"-" + SUF if SUF else ""}.json', 'w'), ensure_ascii=False, indent=1)
for p, v in stats.items(): print(p, *v)
print('auto', ac)
print('disputes', len(out), 'chars', sum(v[1] for v in stats.values()))
