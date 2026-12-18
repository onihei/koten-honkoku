# kdiff.py [SUB] : Opus の起こし (genbun/all/SUB/ID.txt、既定 opus) と zh.wikisource の本文 (raw/wikisource-N.txt) の漢字の並びを比べ、
# 食い違いを genbun/all/kdiff.json と kdiff.tsv に書く (SUB が opus 以外なら kdiff-SUB.*)。句読点・括弧・割注の〔〕の位置は比べない (字だけ)。
# この本では NDLOCR が訓点付きの漢文を読めなかったので、もう一つの読み手として別の系統 (真福寺本に拠る) の本文を使う。
# 系統の違い・字体の違いだけのもの (邪/耶、爾/尒 ほか) は FOLD で同じとみなし、残りを判定係が画像で決める。
# tsv の列: 番号 ⇥ ページID ⇥ A=ウィキソース ⇥ B=起こし ⇥ 前の字［ ］後の字 (前後は起こしの字)
# json の locs: B の字のページとファイルの中の位置 (B が無いときは次の字の位置。kapply.py が使う)
import sys, os, re, difflib, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../scripts/ocr'))
from kyuji import key as kkey

D = os.path.dirname(os.path.abspath(__file__))
G = f'{D}/genbun/all'
FOLD = {}
for p in '''耶邪 尒爾 尓爾 迩邇 吕呂 与與 宫宮 豊豐 嶋島 嶌島 毗毘 為爲 礼禮 弥彌 遅遲 迟遲 余餘 坂阪 冝宜 㕝事 叓事 舩船
          効效 斉齊 斎齋 国國 尽盡 変變 来來 枩松 栢柏 竜龍 亀龜 戸戶 内內 万萬 号號 帋紙 秡祓 䒭等 并幷 蘓蘇 徳德 恵惠
          侣侶 叁參 羣群 沉沈 釼劒 劔劒 剱劒 剣劒 虵蛇 頽頹 潛濳 凌淩 賷賫 辞辭 録錄 塩鹽 随隨 処處 拝拜 弁辨 辯辨
          霊靈 尓爾 㠯以 歳歲 葛葛 皷鼓 獦獵 猟獵 誓誓 涙淚 険險 隠隱 稲稻 剗剗 姫姬 媛媛 乗乘 蔵藏 黒黑 栄榮 駆驅'''.split():
    FOLD[p[0]] = p[1]
SKIP = set('。、，；：「」『』？！（）()〔〕〘〙 　\n・')


def key(c):
    return kkey(FOLD.get(c, c))


def ws_text(i):
    t = open(f'{D}/raw/wikisource-{i}.txt').read()
    t = t.split('\n', 1)[1]
    # 上卷の 97〜98 行は、すぐ後 (100 行〜) の段落と同じ所の別の版の重ね (字づかいが 邪・爾・劔、句点が「。」)。外す
    t = '\n'.join(l for l in t.split('\n') if not l.startswith(('於是伊邪那岐命。拔所御佩', '上件自石拆神以下。闇御津羽神以前。')))
    t = re.sub(r'<ref[^>]*>.*?</ref>', '', t, flags=re.S)
    t = re.sub(r'<ref[^>]*/>', '', t)
    t = re.sub(r'\{\{header2.*?\n\}\}', '', t, flags=re.S)
    t = re.sub(r'==[^=\n]*==', '', t)
    t = re.sub(r'\{\{reflist\}\}|\{\{right[^}]*\}\}', '', t)
    for _ in range(3):
        t = re.sub(r'\{\{另\|([^|{}]*)\|[^{}]*\}\}', r'\1', t)
        t = re.sub(r'\{\{ul\|([^{}]*)\}\}', r'\1', t)
        t = re.sub(r'\{\{\*\|([^{}]*)\}\}', r'〔\1〕', t)
    t = re.sub(r'<[^>]+>', '', t)
    return t


def opus_chars(sub='opus'):
    out = []  # (字, ページID, ファイルの中の位置)
    for line in open(f'{G}/pages.tsv'):
        pid = line.split('\t')[0]
        p = f'{G}/{sub}/{pid}.txt'
        if not os.path.exists(p):
            print('missing', pid); continue
        s = open(p).read()
        i = 0
        while i < len(s):
            if s.startswith('〔？〕', i): i += 3; continue
            if s[i] == '（':  # 底本の小さい（神武）の類 (校訂者の注) は比べない
                j = s.find('）', i); i = j + 1 if j > 0 else i + 1; continue
            if s[i] not in SKIP: out.append((s[i], pid, i))
            i += 1
    return out


VOL_START = ('s045L', 's077R')  # 「古事記中卷」「古事記下卷」の題の行のあるページ (どちらもページの頭)


def volumes(B):
    """起こしを巻の題のページで 3 つに分ける"""
    b = [0] + [next(k for k, x in enumerate(B) if x[1] == p) for p in VOL_START if any(x[1] == p for x in B)] + [len(B)]
    return [B[b[i]:b[i + 1]] for i in range(len(b) - 1)]


def keys(seq):
    """比べるための字の列。々 は前の字に開く (ウィキソースは 々、この本は字をくり返すことがある)"""
    out = []
    for c in seq:
        k = out[-1] if c == '々' and out else key(c)
        out.append(k)
    return out


def main():
    sub = sys.argv[1] if len(sys.argv) > 1 else 'opus'
    Bv = volumes(opus_chars(sub))
    only = int(sys.argv[2]) if len(sys.argv) > 2 else None  # 試しに 1 巻だけ (起こしが途中のとき)
    rows = []
    nA = nB = 0
    for vi, B in enumerate(Bv, 1):
        if only and vi != only: continue
        A = [c for c in ws_text(vi) if c not in SKIP and not c.isascii()]
        nA += len(A); nB += len(B)
        rows += compare(A, B, len(rows))
    suf = '' if sub == 'opus' else '-' + sub
    json.dump(rows, open(f'{G}/kdiff{suf}.json', 'w'), ensure_ascii=False, indent=0)
    with open(f'{G}/kdiff{suf}.tsv', 'w') as f:
        for r in rows:
            f.write(f"{r['id']}\t{r['page']}\tA={r['ws'] or '(なし)'}\tB={r['opus'] or '(なし)'}\t{r['ctx']}\n")
    print(len(Bv), 'volumes,', nA, 'ws chars,', nB, 'opus chars,', len(rows), 'diffs')


def compare(A, B, base):
    ka = keys(A); kb = keys([x[0] for x in B])
    sm = difflib.SequenceMatcher(None, ka, kb, autojunk=False)
    rows = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal': continue
        a = ''.join(A[i1:i2]); b = ''.join(x[0] for x in B[j1:j2])
        j = min(j1, len(B) - 1)
        pre = ''.join(x[0] for x in B[max(0, j1 - 6):j1]); post = ''.join(x[0] for x in B[j2:j2 + 6])
        locs = [(x[1], x[2]) for x in B[j1:j2]] or [(B[j][1], B[j][2] if j1 < len(B) else None)]
        rows.append({'id': base + len(rows) + 1, 'page': B[j][1], 'ws': a, 'opus': b, 'ctx': f'{pre}［ ］{post}', 'locs': locs})
    return rows


if __name__ == '__main__':
    main()
