# Thaumonomicon 和訳の手引き（翻訳担当向け）

`work/in/<チャンク>.lang` の各行（`キー=英語`）を日本語にして、`work/out/<チャンク>_p01.lang` に UTF-8 で保存する。

## 形式
- 1 行 1 キー。キーは一字も変えない。行の順番も同じ。全キーを訳す（抜けなし）。
- 値の中で改行しない。

## 残す書式（数・中身を変えない）
- `<BR>`（改行）、`<LINE>`（区切り線）、`<IMG>…</IMG>`（画像。中身ごとそのまま）
- `%s` `%d` `%%`、`\n`
- `§l` `§n` `§r` `§0`〜`§f` など色・装飾コード。訳文の対応する語句を囲むように置く。行頭の空白で中央寄せしている箇所（`§l         §nHourglass§r`）は空白も残す。

## 文体
- 公式の Thaumcraft 日本語訳に合わせて **常体（だ・である調）**。例：「より効率的に研究を進める方法を発見した。」
- 研究名（`research_name`）は短い名詞句、副題（`research_text`）は短い一言。
- 本文は研究者の手記らしい落ち着いた文。説明的になりすぎない。
- ゲーム内の文なので《訳／原文》のような併記はしない。

## 用語
- `work/in/<チャンク>.glossary.tsv` は、公式訳の付いたアイテム名・研究名（英語<TAB>日本語）。その語がそのアイテムを指すときは必ずこの訳を使う（多少ノイズもあるので、文意に合わないものは無視）。
- 用語集に無い Thaumcraft の基本語：Aspect＝相、Essentia＝エッセンシア、Vis＝Vis、Wand＝杖、Wand Focus＝杖星（「Wand Focus: Fire」＝「炎の杖星」）、Node＝節（オーラ節）、Taint＝汚染、Warp＝歪み、Thaumaturge＝魔導師、Infusion＝注入、Arcane Worktable＝神秘の作業台、Golem＝ゴーレム、Research Table＝研究テーブル。
- 用語集に無い他 mod のアイテム（Blood Magic・Witchery・Botania など）は、`src/names/<mod>.ja.lang` と `src/<mod>.ja.lang` を grep して公式名を使う。自分で訳語を作るのは公式名が見つからないときだけ。
- mod 名・人名・学名など固有名はそのまま英語でよい。

## 検査
保存後に `python check.py <チャンク名の一部>` を実行し、`OK` になるまで直す。
