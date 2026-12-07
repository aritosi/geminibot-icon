<p align="center">
  <img src="assets/brand/mark.svg" width="96" alt="GeminiBot Icon">
</p>

<h1 align="center">GeminiBot Icon</h1>

<p align="center"><b>像素头像，以可编辑 SVG 绘制。</b><br>
只有一种风格：实测栅格、霓虹光环、厚实吉祥物、超大名字。</p>

<p align="center">
  <a href="README.md">English</a> · <b>中文</b> · <a href="README.ja.md">日本語</a>
</p>

<p align="center">
  <img src="assets/badges/pixel-only.svg" height="22" alt="pixel only">
  <img src="assets/badges/svg-native.svg" height="22" alt="SVG native">
  <img src="assets/badges/tests.svg" height="22" alt="29 tests passing">
  <img src="assets/badges/langs.svg" height="22" alt="EN 中文 日本語">
</p>

<p align="center">
  <img src="assets/samples/gallery.png" width="880" alt="六张像素头像卡">
</p>

## 这是什么

GeminiBot Icon 是一个制作像素头像的 Agent Skill：读取参考图，折叠到 16 格精灵栅格，渲染
GeminiBot 卡片——深色舞台、霓虹光环、最近邻像素、清晰可读的名字。

```text
参考图 ──► 调色板 + 栅格 ──► 精灵矩阵 ──► 卡片 SVG ──► PNG / WebP
```

全部是矢量几何：不嵌入位图、不引用远程字体。精灵以 JSON 矩阵保存，改一个字段即可生成变体。

## 可以做什么

<table>
<tr>
<td width="33%" valign="top">
  <img src="assets/icons/image.svg" width="26" alt=""><br>
  <b>读取参考</b><br>
  <sub>一张图提取配色、剪影、栅格与像素可用性判断。</sub>
</td>
<td width="33%" valign="top">
  <img src="assets/icons/grid.svg" width="26" alt=""><br>
  <b>对齐 16 格栅格</b><br>
  <sub>1080 下 33px 一格；一条描边、三阶材质、无抗锯齿。</sub>
</td>
<td width="33%" valign="top">
  <img src="assets/icons/motion.svg" width="26" alt=""><br>
  <b>让眼睛动起来</b><br>
  <sub>眨眼、呼吸、悬浮、描边——CSS 实现，带减弱动效保护。</sub>
</td>
</tr>
<tr>
<td valign="top">
  <img src="assets/icons/palette.svg" width="26" alt=""><br>
  <b>切换心情</b><br>
  <sub>Ember、Ice、Aura、Aurora：只换光环，精灵不变。</sub>
</td>
<td valign="top">
  <img src="assets/icons/check.svg" width="26" alt=""><br>
  <b>逐张验收</b><br>
  <sub>语法、路径预算、渲染与剪影检查，合格再交付。</sub>
</td>
<td valign="top">
  <img src="assets/icons/download.svg" width="26" alt=""><br>
  <b>随处导出</b><br>
  <sub>SVG 母版，以及 96/256/512/1024 的 PNG 与 WebP。</sub>
</td>
</tr>
</table>

## 风格

<table>
<tr>
<td align="center"><img src="assets/samples/femi.png" width="190" alt="Femi"><br><sub><b>Femi</b> · Ice · 045/200</sub></td>
<td align="center"><img src="assets/samples/sapa.png" width="190" alt="Sapa"><br><sub><b>Sapa</b> · Aurora · 193/200</sub></td>
<td align="center"><img src="assets/samples/wita.png" width="190" alt="Wita"><br><sub><b>Wita</b> · Ember · 023/200</sub></td>
</tr>
<tr>
<td align="center"><img src="assets/samples/zunk.png" width="190" alt="Zunk"><br><sub><b>Zunk</b> · Ember · 101/200</sub></td>
<td align="center"><img src="assets/samples/mika.png" width="190" alt="Mika"><br><sub><b>Mika</b> · Aura · 007/200</sub></td>
<td align="center"><img src="assets/samples/live.png" width="190" alt="Femi live"><br><sub><b>Femi · 动效</b> · 眨眼</sub></td>
</tr>
</table>

| 令牌 | 数值 |
| --- | --- |
| 栅格 | 1080 下 33px · 画幅宽度的 3.05% |
| 配色 | 7–12 色，含描边 `#09090F` |
| 精灵 | 16 格宽、8–12 格高、左右对称 |
| 光环 | 中心 540,546 · rx 292 · ry 232 |
| 名字 | Inter 800 · 119px · 基线 947 |

## 上手

```bash
# 1 · 安装
pip install numpy pillow

# 2 · 读取参考图
python3 skill/scripts/style_analyze.py ref.png --json brief.json

# 3 · 精灵 → 卡片
python3 skill/scripts/pixel_avatar_svg.py \
  --spec skill/assets/avatars/femi.json --out card.svg

# 4 · 验收
python3 skill/scripts/svg_lint.py card.svg --strict
python3 skill/scripts/qa_check.py card.svg --strict

# 5 · 动效与导出
python3 skill/scripts/svg_animate.py card.svg --preset blink \
  --target eyes --wrap-fill "#9febfa" --out live.svg
python3 skill/scripts/svg_export.py live.svg --outdir dist \
  --sizes 96,512 --formats png,webp
```

把 `skill/` 复制到你的 Agent 技能目录，即可用 `geminibot-pixel-avatar` 调用。

## 流程

<table>
<tr>
<td align="center"><img src="assets/icons/image.svg" width="24" alt=""><br><b>分析</b><br><sub>配色 · 栅格 · 剪影</sub></td>
<td align="center"><img src="assets/icons/grid.svg" width="24" alt=""><br><b>绘制</b><br><sub>矩阵 → 分层 SVG</sub></td>
<td align="center"><img src="assets/icons/check.svg" width="24" alt=""><br><b>验收</b><br><sub>语法 · 渲染 · 相似度</sub></td>
<td align="center"><img src="assets/icons/download.svg" width="24" alt=""><br><b>交付</b><br><sub>动效 · 导出 · 嵌入</sub></td>
</tr>
</table>

## 输出

| 格式 | 用途 | 说明 |
| --- | --- | --- |
| `SVG` | 母版 | 可编辑、任意尺寸、具名图层 |
| `PNG` | 头像、图标 | 透明通道、精确尺寸 |
| `WebP` | 网页 | 体积约为 PNG 的 1/10 |
| `CSS` | 动效 | 眨眼 / 呼吸 / 悬浮，适配减弱动效 |

## 仓库结构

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
    ├── references/   风格规范 · 参考解读 · 绘制 · 动效 · 验收
    ├── scripts/      12 个命令行工具
    ├── assets/       调色板、预设、头像矩阵、示例
    └── tests/        29 项测试
```

## 文档

- [Skill 入口](skill/SKILL.md)
- [风格规范](skill/references/style-spec.md)
- [参考图到精灵](skill/references/understanding.md)
- [矢量构造](skill/references/vector-drawing.md)
- [动效](skill/references/motion.md)
- [验收](skill/references/qa.md) · [导出](skill/references/export.md)

```bash
cd skill && python3 -m unittest discover -s tests -v   # 29 项测试
```

<p align="center"><sub>GeminiBot Icon · 真正的矢量像素头像</sub></p>
