# koten-honkoku — 日本古典の翻刻テキスト

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25376774.svg)](https://doi.org/10.5281/zenodo.25376774)

国立国会図書館デジタルコレクション (NDL) で公開されている明治〜昭和初めの活字本と江戸の版本の画像から、日本の古典の本文を起こしたテキストです。どれもインターネットで自由に読める電子テキストがほとんど無かった本で、研究・教育・ほかの何にでも自由に使えるよう CC0 で公開します。

**本文は OCR と大規模言語モデル (Claude) で起こしたもので、人が全文を校正したものではありません。** その代わり、起こしの途中のデータ (OCR の出力、モデルの独立の起こし、食い違い、判定、手直し) をすべて残しているので、どの字がどうやって決まったかを後からたどれます。手順は [METHOD.md](METHOD.md) にあります。

## 作品

| 作品 | 底本 | NDL | 字数 | フォルダ |
|---|---|---|---|---|
| 古事記 | 國史大系 第七卷 (經濟雜誌社、明治 31) | [991097](https://dl.ndl.go.jp/pid/991097) | 約 5.6 万 | [texts/kojiki](texts/kojiki/) |
| 日本書紀 | 國史大系 第一卷 (經濟雜誌社、明治 30) | [991091](https://dl.ndl.go.jp/pid/991091) | 約 21.5 万 | [texts/nihon-shoki](texts/nihon-shoki/) |
| 古語拾遺 | 校本古訓古語拾遺 (明治聖徳記念学会、昭和 16) | [1055312](https://dl.ndl.go.jp/pid/1055312) | 約 0.6 万 | [texts/kogoshui](texts/kogoshui/) |
| 伊勢物語 | 國文大觀 物語部 (板倉屋書房、明治 36) | [991355](https://dl.ndl.go.jp/pid/991355) | 約 2.4 万 | [texts/ise-monogatari](texts/ise-monogatari/) |
| 今昔物語集 | 國史大系 第十六卷 (經濟雜誌社、明治 34)。欠けた巻は攷証今昔物語集で補う | [991106](https://dl.ndl.go.jp/pid/991106) ほか | 約 99 万 | [texts/konjaku-monogatari](texts/konjaku-monogatari/) |
| 宇治拾遺物語 | 有朋堂文庫 (大正 11) | [977875](https://dl.ndl.go.jp/pid/977875) | 約 17 万 | [texts/uji-shui-monogatari](texts/uji-shui-monogatari/) |
| 東海道中膝栗毛 | 有朋堂文庫 第 54 (明治 44) | [991565](https://dl.ndl.go.jp/pid/991565) | 約 24 万 | [texts/tokaidochu-hizakurige](texts/tokaidochu-hizakurige/) |
| 南総里見八犬伝 | 有朋堂文庫 全 6 冊 (大正 15・昭和 4) | 作品の README | 約 209 万 | [texts/nanso-satomi-hakkenden](texts/nanso-satomi-hakkenden/) |
| 春色梅児誉美 | 天保 3〜4 年の版本 (崩し字) | [2559379](https://dl.ndl.go.jp/pid/2559379) ほか | 約 8 万 | [texts/shunshoku-umegoyomi](texts/shunshoku-umegoyomi/) |

作品ごとの README に、底本の書誌、使ったページ、ファイルの書式、起こし方、食い違いと判定の件数、残った不確かな所を書いています。

## ファイルの形

```
texts/<作品ID>/
  <作品ID>.txt        本文。底本の字のまま (旧字・異体字)。〔p.N〕の行で底本のページを示す
  <作品ID>.shin.txt   同じ本文を機械で新字体にしたもの (ある作品だけ)
  README.md           底本・書式・起こし方・数字・限界
  work/               起こしの途中のデータと、その作品で使った指示書・道具
tools/ocr/            共通の道具 (Python) と、起こし係・判定係への指示書
METHOD.md             共通の手順
```

- 文字コードは UTF-8。1 行は底本の 1 行 (縦の 1 列) に当たります (作品によって違う所は作品の README に)。
- `〓` は読めなかった字、`〔？〕` は直前の字が決めきれなかった印、`〔 〕` は割注です。
- ふりがな・頭注・柱・挿絵は本文に入れていません。
- 画像は入れていません。`〔p.N〕` とコマ番号から NDL のビューアで元の画像を確かめられます。

## 権利とライセンス

- **本文とデータ: [CC0 1.0](LICENSE)** (パブリック・ドメイン)。出典の表示も不要ですが、書いてもらえるとうれしいです。
- **道具 (`tools/`・各作品の `work/` の中のプログラム): [MIT](LICENSE-CODE)**。
- 底本の作品はどれも江戸時代以前のもので、著作権はありません。底本の活字本の編者・校訂者についての判断は、作品の README に書いています。
  - 『東海道中膝栗毛』と『南総里見八犬伝』の有朋堂文庫は、NDL では「著作権法第 67 条第 1 項により文化庁長官裁定を受けて公開」の本です。校訂者の権利の扱いが確かめられないので、作者 (一九・馬琴) の本文だけを起こし、校訂者の書いたもの (頭注・凡例・緒言・「校訂について」) は本文からも途中のデータからも除いています。
- 例外: 照合の記録 (`kdiff.json` など) のうち、ウィキソースの字句が入った列は [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) です。出典 (URL と版) は作品の README にあります。照合に使ったウィキソースの本文そのものは入れていません。
- 画像の出典: 国立国会図書館デジタルコレクション。『今昔物語集』の 4 ページは HathiTrust (慶應義塾大学所蔵本) の画像から起こしました。
- 使った OCR: [NDLOCR-Lite](https://github.com/ndl-lab/ndlocr-lite) と [NDL古典籍OCR-Lite](https://github.com/ndl-lab/ndlkotenocr-lite) (どちらも国立国会図書館、CC BY 4.0)。

## 誤りを見つけたら

issue で知らせてください。作品、`〔p.N〕` のページ、誤っている字と正しい字 (できれば NDL のコマ番号も) があれば直せます。

## この本文から作ったもの

このテキストをもとに、現代語で読める「読み物版」を書き、読書アプリ **ぽよみ (yomipoyo)** で公開しています。
https://susipero.com/yomipoyo/

## 引用

Zenodo に保存しています。DOI: [10.5281/zenodo.25376774](https://doi.org/10.5281/zenodo.25376774) (全バージョン共通。v1.0 は 10.5281/zenodo.25376775)。書き方は [CITATION.cff](CITATION.cff) を見てください (義務ではありません)。
