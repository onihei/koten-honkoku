# mkprompt.py JOB... : ocr-jobs.tsv の起こし係の起動文を TRANSCRIBE.md から作って表示する (主翻訳者が Agent に渡す)
import os, sys
H = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(f'{H}/../..')
SCRATCH = '<SCRATCH>'  # 拡大の切り抜きを置く一時ディレクトリ
T = open(f'{H}/TRANSCRIBE.md').read().split('\n', 2)[2]
jobs = {l.split('\t')[0]: l.rstrip('\n').split('\t') for l in open(f'{H}/ocr-jobs.tsv')}
for j in sys.argv[1:]:
    _, name, pages = jobs[j]
    ps = pages.split()
    if name in ('29k', '17', '19', '20'):
        W = f'{H}/kosho/genbun/29k' if name == '29k' else f'{H}/kosho-chu/genbun/{name}'
        kosho = f'3. {ROOT}/translation/konjaku-monogatari/kosho/OCR-NOTES.md (このページは國史大系ではなく『攷証今昔物語集』のページ。句点が無い・考証の段は写さない など)'
    else:
        W = f'{H}/genbun/{name}'; kosho = ''
    s = (T.replace('{{ROOT}}', ROOT).replace('{{WORKDIR}}', W).replace('{{PAGES}}', pages).replace('{{N}}', str(len(ps)))
         .replace('{{SCRATCH}}', SCRATCH).replace('{{FIRST}}', f'{name}-{ps[0]}').replace('{{KOSHO}}\n', kosho + '\n' if kosho else ''))
    print(f'=== {j}\n{s}')
