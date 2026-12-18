# setup.py WORK NAME FIRST LAST
# 作品の作業ディレクトリ WORK の下に、巻 (起こしの単位) の作業ディレクトリ WORK/genbun/NAME を作る。
# FIRST / LAST は「24L」「36L」のようにコマ番号 + 側 (R が先、L が後)。
# WORK/genbun/ndl/ (ocr.sh の出力) から NDLOCR の出力を写し、split.py を走らせ、range.txt を書く。
# 本文が 80 バイト未満のページ (挿絵・白紙) は空の opus ファイルを置き、Opus の担当から外す。
# ページの式のずれは環境変数 OFFSET (コマ k の右ページ = 2(k−OFFSET)。既定 0)。
# 見開き画像は WORK/spreads (extract.sh で作る。リポジトリに入れない)。genbun/NAME/spreads にリンクを張る。
import sys, os, shutil, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
D, name, first, last = os.path.abspath(sys.argv[1]), *sys.argv[2:5]
sp = os.path.join(D, 'spreads')
fk, fs = int(first[:-1]), first[-1]; lk, ls = int(last[:-1]), last[-1]
W = os.path.join(D, 'genbun', name); os.makedirs(f'{W}/ndl', exist_ok=True); os.makedirs(f'{W}/opus', exist_ok=True)
if not os.path.exists(f'{W}/spreads'): os.symlink(os.path.relpath(sp, W), f'{W}/spreads')
for k in range(fk, lk + 1):
    for ext in ('txt', 'xml'): shutil.copy(f'{D}/genbun/ndl/s{k:03d}.{ext}', f'{W}/ndl/')
subprocess.run([sys.executable, f'{HERE}/split.py', W, str(fk), str(lk), os.environ.get('OFFSET', '0')], check=True)
ids = [l.split('\t')[0] for l in open(f'{W}/pages.tsv')]
key = lambda i: (int(i[1:4]), i[4] == 'L')
lo, hi = key(f's{fk:03d}{fs}'), key(f's{lk:03d}{ls}')
rng = [i for i in ids if lo <= key(i) <= hi]
plates = []
for i in rng:
    p = f'{W}/ndlp/{i}.txt'
    body = open(p).read().split('[頭注]')[0] if os.path.exists(p) else ''
    if len(body) < 80:
        plates.append(i)
        if not os.path.exists(f'{W}/opus/{i}.txt'): open(f'{W}/opus/{i}.txt', 'w').write('')
open(f'{W}/range.txt', 'w').write(f'# {name}: {first}〜{last}。挿絵・白紙 (本文 80 バイト未満) は空の opus ファイル: {" ".join(plates)}\n' + '\n'.join(rng) + '\n')
work = [i for i in rng if i not in plates]
print(name, len(rng), 'pages,', len(plates), 'plates,', len(work), 'to transcribe')
print(' '.join(work))
