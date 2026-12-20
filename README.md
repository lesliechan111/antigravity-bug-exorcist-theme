# 急急如律令 · Bug Exorcist

> AI 写代码，我画符。一款给 **Antigravity App** 的「赛博道观」主题。

阴阳双模式：浅色是「阳 · 黄符白昼」，深色是「阴 · 子时开坛」。配朱砂语法高亮和动态 SVG 壁纸，对话页的输入框上还站着一个会跑来跑去的 Gemini 小人。

| 阳 · 黄符白昼 | 阴 · 子时开坛 |
|---|---|
| ![阳 Home](preview/shots/yang-home.png) | ![阴 Home](preview/shots/yin-home.png) |
| ![阳 Chat](preview/shots/yang-chat.png) | ![阴 Chat](preview/shots/yin-chat.png) |
| ![小道长](preview/shots/yang-composer-closeup.png) | ![小僵尸](preview/shots/yin-composer-closeup.png) |

- **Home 壁纸：** 阳是四道悬符（「永无BUG」「编译通过」「需求冻结」「准时下班」），配二进制八卦罗盘和祥云；阴是对联「三更上线不回滚 / 一键合并无冲突」、横批「码到成功」，鬼火飘着，偶尔闪一道雷。
- **Chat 壁纸：** 整条阅读栏变成一道符。深色模式下，两侧还会飘落卦象二进制雨。
- **输入框上的 Gemini 小人：** 阳是举符的小道长，阴是贴符蹦跳的小僵尸。平时站在输入框右段，每 32 秒沿输入框跑一个来回。
- **彩蛋：** 八卦就是三位二进制，☰ 乾 = 111 … ☷ 坤 = 000。

## 安装

需要 Antigravity App **2.42.0 或更高版本**（桌面版；网页版不支持主题插件）。

```bash
git clone https://github.com/lesliechan111/antigravity-bug-exorcist-theme.git
```

```bash
mkdir -p ~/.gemini/config/plugins && cp -R antigravity-bug-exorcist-theme/bug-exorcist ~/.gemini/config/plugins/
```

然后在 Antigravity 里：

1. **Plugins → Installed → 急急如律令 · Bug Exorcist**，在 **Themes** 的主题卡片上点 **Apply**。
2. 在 **Settings → Appearance** 切浅色 / 深色，就是在阳 / 阴之间切换。
3. 想换回原来的：**Settings → Appearance → Preset → Default**。

更新：`git pull` 之后再执行一次上面的 `cp`。

字体用的是 macOS 自带的行楷 / 楷体（Xingkai SC、Kaiti SC），缺字体时会回退到宋体。

## 目录

```
bug-exorcist/              ← 主题插件本体（复制到 ~/.gemini/config/plugins/）
  plugin.json
  themes/yang.json         ← 阳 · 黄符白昼（light）
  themes/yin.json          ← 阴 · 子时开坛（dark）
  assets/*.svg             ← Home / Chat / 阅读栏动态壁纸 + 图标
tools/build_wallpapers.py  ← 壁纸生成器（纯 Python 标准库）
tools/mascot.py            ← Gemini 小人（小道长 / 小僵尸）的矢量画法
preview/index.html         ← 模拟界面预览
```

## 自己改

```bash
python3 tools/build_wallpapers.py
```

改完重新生成，再把 `bug-exorcist/` 复制到插件目录，App 会自动刷新。

预览：在仓库根目录运行 `python3 -m http.server 4173`，然后打开 http://127.0.0.1:4173/preview/ 。

**输入框上的小人是怎么对齐的：** 小人画在 `chatColumn` 壁纸里，按实测几何对齐。

- 图层底边就是对话区底边。输入框距底 16px、单行高 99px，所以顶边在底边上方 115px，即 `EDGE`。
- 横向上，输入框占 `48px … 宽-48px`。
- 有 Chat 壁纸时，App 会去掉输入框上方的渐隐遮罩。
- 输入多行文字、输入框变高时，小人会被挡住一截。
- 跑动的周期是 `RUN_DUR`。跑动用 SMIL 实现，`keyTimes` 必须写成 `0.62`，Chromium 不认 `.62`。

**格式依据：** 来自 Antigravity App 2.42.0 内置的 `/theme` 技能。

- `themes/<id>.json` 是 JSONC 格式。
- `seeds` 有 5 个核心色和 13 个表面 / 状态色；`syntax` 有 18 个 Prism token。
- `wallpapers.home / chat / chatColumn` 支持 SVG（≤ 512 KiB）和 webp / png / jpg（≤ 4 MiB）。
- 浅色和深色两份用同一个 `label`，就会合并成同一个预设。

## License

MIT
