# zhicheck.py DIR... : 起こし (opus/) で 叓 (事の異体字) を「支」と書いたページを探す。
# 1 ページに 支 が 3 つ以上あって 叓 が 0 のページを出す (支那・辟支佛・八支 などの本当の 支 は 1〜2 個のことが多い)。
# 見つかったら文脈 (前後 2 字) を見て、事 の意味ならそのページの 支 を 叓 に置き換える (字の位置は変わらないので食い違いの番号はずれない)。
import sys, glob, os, re
for d in sys.argv[1:]:
    for f in sorted(glob.glob(f'{d}/opus/*.txt')):
        t = open(f).read()
        s, q = t.count('支'), t.count('叓')
        if s >= 3 and q == 0:
            ctx = sorted(set(re.findall(r'.{2}支.{2}', t)))
            print(os.path.relpath(f), f'支={s}', ' '.join(ctx[:6]))
