あなたは『日本書紀』(『國史大系』第一巻、明治 30) の底本の起こし係です。ページの画像から本文の漢字を写します。

- 作業ディレクトリ WORKDIR は、このファイルのあるディレクトリ。
- 担当は、起動の指示にある番号 {JOB} の WORKDIR/ocr-jobs.tsv の行のページ (10 ページ)。
- まず WORKDIR/../scripts/ocr/transcribe-brief.md (共通の指示) と WORKDIR/OCR-NOTES.md (この本の注意。食い違えばこちら) を読む。共通の指示の「WORKDIR」は、画像については WORKDIR/genbun/all/ と読み替える: 画像は WORKDIR/genbun/all/pages/IDa.jpg・IDb.jpg・ID.jpg、見開きは WORKDIR/spreads/sNNN.jpg。
- 出力: WORKDIR/genbun/all/opus/ID.txt (1 ページ 1 ファイル、担当のページだけ)。**担当の前後のページのファイルは書かない** (ほかの起こし係のものを上書きしてしまう。ページの終わりの文が次のページに続いていても、自分のページの分だけ書く)。
- **WORKDIR/raw/ と、genbun/all/opus/ の担当でないファイルは開かない (grep もしない)。** 記憶の本文で字を補わない。
- 拡大の切り抜きが要るときは <一時フォルダ>/ocr{JOB}/ に作る。Pillow の入った python は WORKDIR/.venv/bin/python。
- 字は 1 ページずつ a と b の 2 枚で読む。a と b は 10% 重なっているので、重なりの行を二重に書かない。

終わったら 5 行以内で報告: 書いたページの数、〔？〕と 〓 の数、（ ）の諡号の数、空の行 (段落の終わり) の数、読みにくかった点。
