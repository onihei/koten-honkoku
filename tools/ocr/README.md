# 活字本の起こし (共通の道具)

NDL のデジタルコレクションの活字本 (有朋堂文庫ほか) から、底本のテキストを起こす道具。
『東海道中膝栗毛』で作り、『南総里見八犬伝』で直した (判定を並べた切り抜きで) ものを、『宇治拾遺物語』(2026-12-06) から共通の版にした。
済んだ作品の `ocr/` は当時の記録として残す (写さない)。

二つの読み手が別々に読み、食い違いだけを画像で決める:
NDLOCR-Lite (機械) と Opus (画像だけを見て写す) の誤りはほとんど重ならない。OCR を土台に Opus に直させると、もっともらしい誤読が残りやすいので、そうしない。
(崩し字の版本は Opus が独力で読めないので、別の型: 『春色梅児誉美』の README。)

`TOOLS` はこのディレクトリ (`tools/ocr/`)。もとは非公開のリポジトリの `translation/scripts/ocr/` に置いて動かしていた。

作業ディレクトリ WORK = 作品の作業ディレクトリ (このリポジトリでは `texts/<作品ID>/work/`)。巻 (起こしの単位) ごとに `WORK/genbun/<巻>/`。

| 段 | コマンド | 出力 |
|---|---|---|
| 1 | `sh $TOOLS/extract.sh PDF .` | `spreads/sNNN.jpg` (NNN = コマ番号。git に入れない) |
| 2 | `sh $TOOLS/ocr.sh .` (環境変数 `NDLOCR` に ndlocr-lite のコマンド。無ければ `.tools/ndlocr-venv` に入れる) | `genbun/ndl/sNNN.{txt,xml}` |
| 3 | `OFFSET=k python $TOOLS/setup.py . <巻> 9R 14L` (コマ k の右ページ = 2(k−OFFSET)) | `genbun/<巻>/` に ndlp/ (NDLOCR の本文と頭注)、pages/ (1 ページの画像、上 a・下 b)、pages.tsv、range.txt |
| 4 | Opus の起こし係 (`transcribe-brief.md` + 作品の `OCR-NOTES.md`)。1 本に 8〜10 ページ | `genbun/<巻>/opus/ID.txt` |
| 5 | `python $TOOLS/disputes.py genbun/<巻>` | `autos.json` (機械で決めた)、`disputes.json` (残り) |
| 6 | `python $TOOLS/tiles.py genbun/<巻> 36` | `tiles/tNN.jpg` と `tiles/list.txt` |
| 7 | Opus の判定係 (`judge-brief.md` + `OCR-NOTES.md`) | `verdicts-*.json` |
| 8 | `python $TOOLS/apply.py genbun/<巻> <名>`、`tochu.py`、`dupscan.py` | `final/`、`<名>.txt` (〔p.N〕の行つき)、`<名>.shin.txt` (新字体)、`<名>.tochu.txt` (頭注、NDLOCR だけ) |

- python は Pillow の入ったもの (`uv venv` で作る)。
- `disputes.json` と判定・`fixes.tsv` は組で固定。判定のあとに `disputes.py` を走らせ直さない (番号がずれる)。組み直すときは `apply.py` だけ。遅れてそろったページは `disputes.py WORK SUFFIX p1,p2` で別の組に。
- 手直しは `genbun/<巻>/fixes.tsv` (ページ ID ⇥ 直す前 ⇥ 直した後 ⇥ 理由)。
- 比べるときに同じとみなす字は `kyuji.py` の FOLD。新字体の表は PAIRS。
- NDLOCR-Lite v2 は行に TYPE (本文・タイトル本文・ルビ・割注・柱・ノンブル・図版) を付ける。`split.py` はルビ・割注・柱・ノンブルを本文から外す (v1 の出力ではそれらが本文に混ざり、`disputes.py` の機械の規則で外していた。v1 の柱の規則は環境変数 `OCR_PILLAR`)。
