<p align="center">
  <img src="assets/brand/mark.svg" width="96" alt="GeminiBot Icon">
</p>

<h1 align="center">GeminiBot Icon</h1>

<p align="center"><b>ピクセルアバターを、編集できる SVG で。</b><br>
スタイルはひとつ。実測グリッド、ネオンのオーラ、厚みのあるマスコット、大きな名前。</p>

<p align="center">
  <a href="README.md">English</a> · <a href="README.zh-CN.md">中文</a> · <b>日本語</b>
</p>

<p align="center">
  <img src="assets/badges/pixel-only.svg" height="22" alt="pixel only">
  <img src="assets/badges/svg-native.svg" height="22" alt="SVG native">
  <img src="assets/badges/tests.svg" height="22" alt="29 tests passing">
  <img src="assets/badges/langs.svg" height="22" alt="EN 中文 日本語">
</p>

<p align="center">
  <img src="assets/samples/gallery.png" width="880" alt="6枚のピクセルアバターカード">
</p>

## これは何か

GeminiBot Icon はピクセルアバターをつくるための Agent Skill です。参考画像を読み取り、
16セルのスプライトグリッドに落とし込み、GeminiBot カードとして描画します。暗いステージ、
ネオンのオーラ、ニアレストネイバーのピクセル、読みやすい名前。

```text
参考画像 ──► パレット + グリッド ──► スプライト行列 ──► カード SVG ──► PNG / WebP
```

すべてがベクター図形です。ラスターの埋め込みも、外部フォントもありません。スプライトは
JSON 行列なので、1行の変更でバリエーションを生成できます。

## できること

<table>
<tr>
<td width="33%" valign="top">
  <img src="assets/icons/image.svg" width="26" alt=""><br>
  <b>参考を読む</b><br>
  <sub>1枚の画像から配色、シルエット、グリッド、ピクセル化の可否を判定。</sub>
</td>
<td width="33%" valign="top">
  <img src="assets/icons/grid.svg" width="26" alt=""><br>
  <b>16セルグリッドに揃える</b><br>
  <sub>1080 で 1セル 33px。罫線1本、3トーン、アンチエイリアスなし。</sub>
</td>
<td width="33%" valign="top">
  <img src="assets/icons/motion.svg" width="26" alt=""><br>
  <b>目を動かす</b><br>
  <sub>まばたき、呼吸、浮遊、描画。CSS と低減モーション対応。</sub>
</td>
</tr>
<tr>
<td valign="top">
  <img src="assets/icons/palette.svg" width="26" alt=""><br>
  <b>ムードを変える</b><br>
  <sub>Ember / Ice / Aura / Aurora。オーラだけが変わり、スプライトは同じ。</sub>
</td>
<td valign="top">
  <img src="assets/icons/check.svg" width="26" alt=""><br>
  <b>1枚ずつ検証</b><br>
  <sub>構文、パス上限、レンダリング、シルエットを確認してから渡す。</sub>
</td>
<td valign="top">
  <img src="assets/icons/download.svg" width="26" alt=""><br>
  <b>どこへでも書き出す</b><br>
  <sub>SVG マスターと 96 / 256 / 512 / 1024 の PNG・WebP。</sub>
</td>
</tr>
</table>

## スタイル

<table>
<tr>
<td align="center"><img src="assets/samples/femi.png" width="190" alt="Femi"><br><sub><b>Femi</b> · Ice · 045/200</sub></td>
<td align="center"><img src="assets/samples/sapa.png" width="190" alt="Sapa"><br><sub><b>Sapa</b> · Aurora · 193/200</sub></td>
<td align="center"><img src="assets/samples/wita.png" width="190" alt="Wita"><br><sub><b>Wita</b> · Ember · 023/200</sub></td>
</tr>
<tr>
<td align="center"><img src="assets/samples/zunk.png" width="190" alt="Zunk"><br><sub><b>Zunk</b> · Ember · 101/200</sub></td>
<td align="center"><img src="assets/samples/mika.png" width="190" alt="Mika"><br><sub><b>Mika</b> · Aura · 007/200</sub></td>
<td align="center"><img src="assets/samples/live.png" width="190" alt="Femi live"><br><sub><b>Femi · ライブ</b> · まばたき</sub></td>
</tr>
</table>

| トークン | 値 |
| --- | --- |
| セル | 1080 で 33px · 幅の 3.05% |
| パレット | 罫線 `#09090F` を含む 7〜12色 |
| スプライト | 幅16セル、高さ8〜12セル、左右対称 |
| オーラ | 中心 540,546 · rx 292 · ry 232 |
| 名前 | Inter 800 · 119px · ベースライン 947 |

## はじめかた

```bash
# 1 · インストール
pip install numpy pillow

# 2 · 参考画像を読む
python3 skill/scripts/style_analyze.py ref.png --json brief.json

# 3 · スプライト → カード
python3 skill/scripts/pixel_avatar_svg.py \
  --spec skill/assets/avatars/femi.json --out card.svg

# 4 · 検証
python3 skill/scripts/svg_lint.py card.svg --strict
python3 skill/scripts/qa_check.py card.svg --strict

# 5 · モーションと書き出し
python3 skill/scripts/svg_animate.py card.svg --preset blink \
  --target eyes --wrap-fill "#9febfa" --out live.svg
python3 skill/scripts/svg_export.py live.svg --outdir dist \
  --sizes 96,512 --formats png,webp
```

`skill/` をエージェントのスキルディレクトリにコピーし、`geminibot-pixel-avatar` で呼び出します。

## ワークフロー

<table>
<tr>
<td align="center"><img src="assets/icons/image.svg" width="24" alt=""><br><b>分析</b><br><sub>配色 · グリッド · シルエット</sub></td>
<td align="center"><img src="assets/icons/grid.svg" width="24" alt=""><br><b>描画</b><br><sub>行列 → レイヤー SVG</sub></td>
<td align="center"><img src="assets/icons/check.svg" width="24" alt=""><br><b>検証</b><br><sub>構文 · レンダリング · 類似度</sub></td>
<td align="center"><img src="assets/icons/download.svg" width="24" alt=""><br><b>リリース</b><br><sub>モーション · 書き出し · 埋め込み</sub></td>
</tr>
</table>

## 出力

| 形式 | 用途 | 補足 |
| --- | --- | --- |
| `SVG` | マスター | 編集可能、任意サイズ、名前付きレイヤー |
| `PNG` | アバター、アイコン | アルファ付き、正確なサイズ |
| `WebP` | Web | PNG の約 1/10 |
| `CSS` | モーション | まばたき / 呼吸 / 浮遊、低減設定対応 |

## リポジトリ

```text
geminibot-icon/
├── README.md · README.zh-CN.md · README.ja.md
├── assets/
│   ├── brand/mark.svg
│   ├── badges/*.svg
│   ├── icons/*.svg
│   └── samples/*.png
└── skill/
    ├── SKILL.md
    ├── references/   スタイル仕様 · 参考解釈 · 描画 · モーション · QA
    ├── scripts/      12 の CLI
    ├── assets/       パレット、プリセット、アバター行列、作例
    └── tests/        29 テスト
```

## ドキュメント

- [Skill エントリ](skill/SKILL.md)
- [スタイル仕様](skill/references/style-spec.md)
- [参考画像からスプライトへ](skill/references/understanding.md)
- [ベクター構築](skill/references/vector-drawing.md)
- [モーション](skill/references/motion.md)
- [QA](skill/references/qa.md) · [書き出し](skill/references/export.md)

```bash
cd skill && python3 -m unittest discover -s tests -v   # 29 テスト
```

<p align="center"><sub>GeminiBot Icon · 本物のベクターでつくるピクセルアバター</sub></p>
