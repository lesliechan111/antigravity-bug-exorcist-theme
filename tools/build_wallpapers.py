#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""急急如律令 · Bug Exorcist —— SVG 动态壁纸生成器（仅用标准库）。

用法（在项目根目录）：python3 tools/build_wallpapers.py
输出：bug-exorcist/assets/*.svg

Antigravity 壁纸规则（来自 App 内置 /theme 技能）：
- SVG 以 <img src="data:image/svg+xml,..."> 渲染：脚本、外链资源被屏蔽，
  内联 CSS @keyframes 与 prefers-reduced-motion 正常生效；单文件 <= 512 KiB。
- home / chat 用 object-cover 居中裁切；chatColumn 用 object-fill 贴合阅读栏。
- 动画会让整张图逐帧重绘，所以这里不用 feGaussianBlur / feTurbulence 等重滤镜，
  光晕一律用径向渐变或加粗半透明描边模拟。
"""
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import mascot  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "bug-exorcist" / "assets"

# 只引用系统字体（不内嵌、不转曲），缺字体时依次回退
BRUSH = "'Xingkai SC','STXingkai','Kaiti SC','STKaiti','KaiTi','Songti SC','SimSun',serif"
KAI = "'Kaiti SC','STKaiti','KaiTi','Songti SC','SimSun',serif"
MONO = "'SF Mono','Menlo','Consolas',monospace"

# 先天八卦（南在上），从正上方顺时针排列。bits 由内到外 = 初爻→上爻，阳=1 阴=0
TRIGRAMS = [
    ("乾", "111"), ("巽", "011"), ("坎", "010"), ("艮", "001"),
    ("坤", "000"), ("震", "100"), ("离", "101"), ("兑", "110"),
]
# 罗盘二十四山，午（正南）在上
MOUNTAINS = "午丁未坤申庚酉辛戌乾亥壬子癸丑艮寅甲卯乙辰巽巳丙"

REDUCED = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"
SPIN = "@keyframes spin{to{transform:rotate(360deg)}}"


def n(x):
    """紧凑的数字输出。"""
    s = f"{x:.1f}"
    return s[:-2] if s.endswith(".0") else s


def text(s, x, y, size, family, fill, weight=400, anchor="middle", extra=""):
    return (f'<text x="{n(x)}" y="{n(y)}" font-family="{family}" font-size="{n(size)}" '
            f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" '
            f'dominant-baseline="central"{extra}>{s}</text>')


def svg_doc(body, css, defs="", w=1600, h=1000, fluid=False):
    if fluid:  # 无 viewBox：坐标即像素，用嵌套 <svg x="100%"> 锚定右/下边缘，拉伸不变形
        head = '<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%">'
    else:
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
                f'viewBox="0 0 {w} {h}" preserveAspectRatio="xMidYMid slice">')
    return f'{head}<style>{css}</style><defs>{defs}</defs>{body}</svg>\n'


# ---------------------------------------------------------------- 八卦罗盘
def taiji(r, dark, light, stroke=None, sw=1.5):
    h = r / 2
    d = (f"M0 {n(-r)}A{n(r)} {n(r)} 0 0 1 0 {n(r)}"
         f"A{n(h)} {n(h)} 0 0 1 0 0A{n(h)} {n(h)} 0 0 0 0 {n(-r)}Z")
    out = (f'<circle r="{n(r)}" fill="{light}"/><path d="{d}" fill="{dark}"/>'
           f'<circle cy="{n(-h)}" r="{n(r / 6)}" fill="{dark}"/>'
           f'<circle cy="{n(h)}" r="{n(r / 6)}" fill="{light}"/>')
    if stroke:
        out += f'<circle r="{n(r)}" fill="none" stroke="{stroke}" stroke-width="{sw}"/>'
    return out


def trigram_bars(bits, r_inner, step, half, thick, gap, extra=""):
    """以正上方为方向画一个卦：初爻在内（半径 r_inner），向外每爻 +step。"""
    out = []
    for k, b in enumerate(bits):
        y = -(r_inner + step * k) - thick / 2
        if b == "1":
            out.append(f'<rect x="{n(-half)}" y="{n(y)}" width="{n(2 * half)}" height="{n(thick)}" rx="1.2"{extra}/>')
        else:
            seg = half - gap
            out.append(f'<rect x="{n(-half)}" y="{n(y)}" width="{n(seg)}" height="{n(thick)}" rx="1.2"{extra}/>'
                       f'<rect x="{n(gap)}" y="{n(y)}" width="{n(seg)}" height="{n(thick)}" rx="1.2"{extra}/>')
    return "".join(out)


def bagua(R, line, label, name, tj_dark, tj_light, glow=False, mountains=True):
    """以 (0,0) 为圆心的「二进制八卦罗盘」。外圈卦象旁标注三位二进制。"""
    s = R / 280
    rings = (f'<circle r="{n(R)}" fill="none" stroke="{line}" stroke-width="{n(2.4 * s)}"/>'
             f'<circle r="{n(R - 8 * s)}" fill="none" stroke="{line}" stroke-width="{n(1 * s)}"/>'
             f'<circle r="{n(R - 128 * s)}" fill="none" stroke="{line}" stroke-width="{n(1.4 * s)}"/>')
    bars, labels = [], []
    for i, (nm, bits) in enumerate(TRIGRAMS):
        a = i * 45
        bars.append(f'<g transform="rotate({a})">'
                    + trigram_bars(bits, R - 86 * s, 18 * s, 44 * s, 10 * s, 7 * s) + '</g>')
        labels.append(f'<g transform="rotate({a})">'
                      + text(bits, 0, -(R - 27 * s), 15 * s, MONO, label, 600,
                             extra=f' letter-spacing="{n(3 * s)}"')
                      + text(nm, 0, -(R - 110 * s), 24 * s, KAI, name, 700) + '</g>')
    # 每两卦之间一个小刻度点
    dots = "".join(f'<g transform="rotate({i * 45 + 22.5})"><circle cy="{n(-(R - 68 * s))}" r="{n(2.2 * s)}" fill="{line}"/></g>'
                   for i in range(8))
    out = []
    if glow:  # 加粗半透明描边做光晕，比模糊滤镜省得多
        out.append(f'<g class="glow" fill="none" stroke="{line}" stroke-width="{n(9 * s)}" stroke-opacity=".22" stroke-linejoin="round">'
                   f'<circle r="{n(R)}"/><circle r="{n(R - 128 * s)}"/>'
                   + "".join(bars).replace("<rect ", '<rect fill="none" ') + '</g>')
    out.append(f'<g class="spinA">{rings}<g fill="{line}">{"".join(bars)}{dots}</g>{"".join(labels)}</g>')
    if mountains:
        ring = [f'<circle r="{n(R - 162 * s)}" fill="none" stroke="{line}" stroke-width="{n(1 * s)}" stroke-dasharray="{n(2 * s)} {n(5 * s)}"/>']
        for i, ch in enumerate(MOUNTAINS):
            ring.append(f'<g transform="rotate({i * 15})">'
                        + text(ch, 0, -(R - 145 * s), 13 * s, KAI, name, 600) + '</g>')
        out.append(f'<g class="spinB">{"".join(ring)}</g>')
    out.append(f'<g class="spinC">{taiji(R - 184 * s, tj_dark, tj_light, line, 1.6 * s)}</g>')
    return "".join(out)


# ---------------------------------------------------------------- 黄符
def talisman(top, main, ink="#B8251A", w=100, h=430):
    """以 (0,0) 为符纸上沿中点。竖排文字逐字摆放（img 模式里比 writing-mode 稳）。"""
    x0 = -w / 2
    p = [f'<rect x="{n(x0 + 5)}" y="7" width="{w}" height="{h}" rx="2" fill="#6B4A1A" opacity=".16"/>',
         f'<rect x="{n(x0)}" y="0" width="{w}" height="{h}" rx="1.5" fill="url(#paper)"/>',
         f'<rect x="{n(x0 + 7)}" y="7" width="{w - 14}" height="{h - 14}" fill="none" stroke="{ink}" stroke-width="2.2"/>',
         f'<rect x="{n(x0 + 11.5)}" y="11.5" width="{w - 23}" height="{h - 23}" fill="none" stroke="{ink}" stroke-width=".9"/>']
    # 符头：三清勾
    p.append(f'<path d="M-18 17v11l5-4M0 15v13l5-4M18 17v11l5-4" fill="none" stroke="{ink}" stroke-width="2.6" '
             f'stroke-linecap="round" stroke-linejoin="round"/>')
    y = 52
    for ch in top:
        p.append(text(ch, 0, y, 21, KAI, ink, 700))
        y += 25
    p.append(f'<path d="M-30 {n(y - 6)}q30 -5 60 0" fill="none" stroke="{ink}" stroke-width="2.4" stroke-linecap="round"/>')
    y += 22
    for ch in main:
        latin = ch.isascii()
        p.append(text(ch, 0, y, 33 if latin else 40, BRUSH, ink, 700))
        y += 33 if latin else 45
    # 符胆 + 符脚：一笔绕下来
    y -= 6
    p.append(f'<path d="M-16 {n(y)}q32 2 14 13t-12 13q30 2 12 13t-4 15" fill="none" stroke="{ink}" stroke-width="2.6" '
             f'stroke-linecap="round" stroke-linejoin="round"/>')
    p.append(f'<circle cx="16" cy="{n(y + 30)}" r="6" fill="none" stroke="{ink}" stroke-width="2"/>')
    # 朱印
    sy = h - 48
    p.append(f'<rect x="-14" y="{n(sy)}" width="28" height="28" rx="2" fill="{ink}"/>')
    p.append(text("敕", 0, sy + 14, 19, KAI, "#F8E7AE", 700))
    return "".join(p)


def coin(cy, hole_fill):
    return (f'<circle cy="{n(cy)}" r="9" fill="#B8862E" stroke="#7A5418" stroke-width="1.2"/>'
            f'<rect x="-3" y="{n(cy - 3)}" width="6" height="6" fill="{hole_fill}"/>')


def fiber_pattern(pid, color, seed, opacity=".22"):
    rnd = random.Random(seed)
    strokes = []
    for _ in range(16):
        x, y = rnd.uniform(0, 160), rnd.uniform(0, 160)
        dx, dy = rnd.uniform(-14, 14), rnd.uniform(-6, 6)
        strokes.append(f'M{n(x)} {n(y)}q{n(dx / 2)} {n(dy + rnd.uniform(-4, 4))} {n(dx)} {n(dy)}')
    specks = "".join(f'<circle cx="{n(rnd.uniform(0, 160))}" cy="{n(rnd.uniform(0, 160))}" r="{n(rnd.uniform(.5, 1.1))}"/>'
                     for _ in range(7))
    return (f'<pattern id="{pid}" width="160" height="160" patternUnits="userSpaceOnUse">'
            f'<g opacity="{opacity}"><path d="{"".join(strokes)}" fill="none" stroke="{color}" stroke-width=".8" stroke-linecap="round"/>'
            f'<g fill="{color}">{specks}</g></g></pattern>')


def cloud(stroke, fill):
    """如意祥云。"""
    return (f'<path d="M-90 20c-20 0-26-24-8-32c-6-22 22-36 38-20c6-24 46-28 54-2c18-12 44 0 38 22c20 2 22 30 0 32z" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
            f'<path d="M-62 4q-2-14 12-14q12 0 10 12q-2 8-10 6M6-8q0-14 14-14q14 0 12 14q-2 8-10 6" '
            f'fill="none" stroke="{stroke}" stroke-width="1.6" stroke-linecap="round"/>')


# ---------------------------------------------------------------- 阳 · Home
def yang_home():
    rnd = random.Random(11)
    css = (".spinA{animation:spin 240s linear infinite}"
           ".spinB{animation:spin 150s linear infinite reverse}"
           ".spinC{animation:spin 40s linear infinite}" + SPIN +
           ".sway{animation:sway 6s ease-in-out infinite alternate}"
           "@keyframes sway{from{transform:rotate(-1.8deg)}to{transform:rotate(1.8deg)}}"
           ".drift{animation:drift 22s ease-in-out infinite alternate}"
           "@keyframes drift{from{transform:translateX(-26px)}to{transform:translateX(26px)}}"
           ".ember{animation:rise 10s ease-in infinite}"
           "@keyframes rise{0%{transform:translateY(0);opacity:0}12%{opacity:.85}100%{transform:translateY(-300px);opacity:0}}"
           + REDUCED)
    defs = ('<radialGradient id="sun" cx="800" cy="320" r="470" gradientUnits="userSpaceOnUse">'
            '<stop offset="0" stop-color="#FFF7D6" stop-opacity=".95"/><stop offset=".55" stop-color="#FCEFC0" stop-opacity=".55"/>'
            '<stop offset="1" stop-color="#F1DFA4" stop-opacity="0"/></radialGradient>'
            '<linearGradient id="paper" x1="0" y1="0" x2="0" y2="1">'
            '<stop offset="0" stop-color="#F7D257"/><stop offset=".6" stop-color="#F2C53F"/><stop offset="1" stop-color="#E8B532"/></linearGradient>'
            + fiber_pattern("fiber", "#A07E3C", 3))
    b = ['<rect width="1600" height="1000" fill="#F1DFA4"/>',
         '<rect width="1600" height="1000" fill="url(#sun)"/>',
         '<rect width="1600" height="1000" fill="url(#fiber)"/>']
    # 香火金星，从罗盘底部升起
    for i in range(12):
        x, y = rnd.uniform(620, 980), rnd.uniform(560, 640)
        col = "#C8321F" if i % 3 else "#D9A21E"
        b.append(f'<circle class="ember" cx="{n(x)}" cy="{n(y)}" r="{n(rnd.uniform(1.6, 3))}" fill="{col}" '
                 f'style="animation-delay:{n(-rnd.uniform(0, 10))}s;animation-duration:{n(rnd.uniform(8, 13))}s"/>')
    b.append('<g transform="translate(800 320)" opacity=".8">'
             + bagua(262, "#B8251A", "#8C3B12", "#7A2A16", "#B8251A", "#FBF1D0") + '</g>')
    # 祥云托八卦：压在罗盘左下、右下
    b.append(f'<g transform="translate(600 575) scale(1.25)"><g class="drift" style="animation-duration:18s">{cloud("#B8251A", "#F8EDC8")}</g></g>')
    b.append(f'<g transform="translate(1000 590) scale(-1.15 1.15)"><g class="drift" style="animation-delay:-9s">{cloud("#B8251A", "#F8EDC8")}</g></g>')
    # 四道悬符：(x, 绳长, 符头, 主文, 摆动周期, 相位)
    for x, drop, top, main, dur, delay in [
        (300, 96, "敕令", "永无BUG", 6.4, -1.0),
        (445, 44, "奉敕", "编译通过", 5.6, -3.2),
        (1155, 44, "敕令", "需求冻结", 6.0, -0.4),
        (1300, 96, "奉敕", "准时下班", 6.8, -2.5),
    ]:
        b.append(f'<g transform="translate({x} 0)"><g class="sway" style="animation-duration:{dur}s;animation-delay:{delay}s">'
                 f'<path d="M0 -30V{drop}" stroke="#B8251A" stroke-width="1.6"/>'
                 + coin(drop - 24, "#F1DFA4")
                 + f'<g transform="translate(0 {drop})">{talisman(top, main)}</g></g></g>')
    return svg_doc("".join(b), css, defs)


# ---------------------------------------------------------------- 阴 · Home
def yin_home():
    rnd = random.Random(23)
    css = [".spinA{animation:spin 240s linear infinite}",
           ".spinB{animation:spin 150s linear infinite reverse}",
           ".spinC{animation:spin 40s linear infinite}", SPIN,
           ".glow{animation:pulse 4.5s ease-in-out infinite alternate}",
           "@keyframes pulse{from{opacity:.35}to{opacity:1}}",
           ".tw{animation:tw 4s ease-in-out infinite alternate}",
           "@keyframes tw{from{opacity:.15}to{opacity:.95}}",
           ".fog{animation:fog 30s ease-in-out infinite alternate}",
           "@keyframes fog{from{transform:translateX(-60px)}to{transform:translateX(60px)}}",
           ".bolt{opacity:0;animation:bolt 13s linear infinite}",
           "@keyframes bolt{0%,88%{opacity:0}88.4%{opacity:1}89%{opacity:.15}89.6%{opacity:.9}91%,100%{opacity:0}}",
           ".flash{opacity:0;animation:flash 13s linear infinite}",
           "@keyframes flash{0%,88%{opacity:0}88.4%{opacity:.09}89%{opacity:0}89.6%{opacity:.06}91%,100%{opacity:0}}",
           ".lit{animation:lit 13s linear infinite}",
           "@keyframes lit{0%,88%{opacity:.1}88.4%{opacity:.45}89%{opacity:.12}89.6%{opacity:.4}93%,100%{opacity:.1}}"]
    defs = ['<radialGradient id="sky" cx="800" cy="230" r="980" gradientUnits="userSpaceOnUse">'
            '<stop offset="0" stop-color="#2C1534"/><stop offset=".45" stop-color="#1A0F20"/><stop offset="1" stop-color="#0E0B10"/></radialGradient>',
            '<radialGradient id="halo"><stop offset="0" stop-color="#F5E6C8" stop-opacity=".28"/><stop offset="1" stop-color="#F5E6C8" stop-opacity="0"/></radialGradient>',
            '<radialGradient id="altar" cx="800" cy="345" r="420" gradientUnits="userSpaceOnUse">'
            '<stop offset="0" stop-color="#FF3B2A" stop-opacity=".22"/><stop offset="1" stop-color="#FF3B2A" stop-opacity="0"/></radialGradient>',
            '<radialGradient id="wisp"><stop offset="0" stop-color="#9FFFE3" stop-opacity=".9"/><stop offset=".25" stop-color="#67E0C0" stop-opacity=".5"/>'
            '<stop offset="1" stop-color="#67E0C0" stop-opacity="0"/></radialGradient>',
            '<radialGradient id="mist"><stop offset="0" stop-color="#4A2A5C" stop-opacity=".38"/><stop offset="1" stop-color="#4A2A5C" stop-opacity="0"/></radialGradient>',
            '<linearGradient id="red" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#B51A10"/><stop offset="1" stop-color="#7E0E0A"/></linearGradient>',
            '<mask id="crescent"><rect x="1000" y="0" width="300" height="300" fill="#fff"/><circle cx="1166" cy="110" r="35" fill="#000"/></mask>']
    b = ['<rect width="1600" height="1000" fill="url(#sky)"/>']
    # 星
    for i in range(46):
        x, y = rnd.uniform(40, 1560), rnd.uniform(10, 470)
        b.append(f'<circle class="tw" cx="{n(x)}" cy="{n(y)}" r="{n(rnd.uniform(.7, 1.7))}" fill="#EDE2CB" '
                 f'style="animation-duration:{n(rnd.uniform(2.6, 6.5))}s;animation-delay:{n(-rnd.uniform(0, 6))}s"/>')
    # 月
    b.append('<circle cx="1150" cy="122" r="190" fill="url(#halo)"/>')
    b.append('<circle cx="1150" cy="122" r="40" fill="#F5E6C8" mask="url(#crescent)"/>')
    # 雷
    bolt = "M1262 -10L1236 70L1250 74L1214 168L1230 170L1186 290"
    b.append(f'<g class="bolt"><path d="{bolt}" fill="none" stroke="#B9D8FF" stroke-width="9" stroke-opacity=".25" stroke-linejoin="round"/>'
             f'<path d="{bolt}" fill="none" stroke="#F2F7FF" stroke-width="2.2" stroke-linejoin="round"/></g>')
    # 坛火红光 + 罗盘
    b.append('<circle cx="800" cy="345" r="420" fill="url(#altar)"/>')
    b.append('<g transform="translate(800 345)">'
             + bagua(245, "#FF4B33", "#F3C24F", "#EDE2CB", "#FF4B33", "#120D15", glow=True) + '</g>')
    # 横批
    b.append('<rect x="640" y="12" width="320" height="66" rx="3" fill="#FF3B2A" opacity=".12" class="glow"/>')
    b.append('<rect x="660" y="20" width="280" height="54" rx="2" fill="url(#red)"/>'
             '<rect x="666" y="26" width="268" height="42" fill="none" stroke="#E9B949" stroke-opacity=".75" stroke-width="1.2"/>')
    for i, ch in enumerate("码到成功"):
        b.append(text(ch, 728 + i * 48, 48, 36, BRUSH, "#F3C24F", 700))
    # 对联：上联在左，下联在右（现代横批左起读的习惯）
    for cx, words in [(290, "三更上线不回滚"), (1310, "一键合并无冲突")]:
        b.append(f'<rect x="{cx - 54}" y="18" width="108" height="500" rx="4" fill="#FF3B2A" opacity=".1" class="glow"/>')
        b.append(f'<rect x="{cx - 42}" y="28" width="84" height="480" rx="2" fill="url(#red)"/>'
                 f'<rect x="{cx - 36}" y="34" width="72" height="468" fill="none" stroke="#E9B949" stroke-opacity=".75" stroke-width="1.2"/>')
        for i, ch in enumerate(words):
            b.append(text(ch, cx + 1.5, 80 + i * 63 + 1.5, 46, BRUSH, "#4A0703", 700))
            b.append(text(ch, cx, 80 + i * 63, 46, BRUSH, "#F3C24F", 700))
    # 雷光一闪时照亮对联
    b.append('<g class="lit" fill="#F2F7FF"><rect x="248" y="28" width="84" height="480"/><rect x="1268" y="28" width="84" height="480"/></g>')
    # 雾
    for cx, cy, rx, ry, d in [(420, 600, 520, 120, -4), (1180, 640, 600, 130, -17), (800, 720, 700, 150, -9)]:
        b.append(f'<ellipse class="fog" cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="url(#mist)" style="animation-delay:{d}s"/>')
    # 鬼火：每团一条自己的上浮轨迹
    for i in range(10):
        x = rnd.choice([rnd.uniform(380, 640), rnd.uniform(960, 1220), rnd.uniform(560, 1040)])
        y = rnd.uniform(620, 780)
        rise = rnd.uniform(380, 560)
        dx = [rnd.uniform(-40, 40) for _ in range(4)]
        dur, delay = rnd.uniform(13, 22), -rnd.uniform(0, 22)
        size = rnd.uniform(.7, 1.25)
        css.append(f"@keyframes w{i}{{0%{{transform:translate(0,0);opacity:0}}"
                   f"10%{{opacity:.95}}30%{{transform:translate({n(dx[0])}px,{n(-rise * .3)}px)}}"
                   f"45%{{opacity:.5}}55%{{transform:translate({n(dx[1])}px,{n(-rise * .55)}px);opacity:.9}}"
                   f"80%{{transform:translate({n(dx[2])}px,{n(-rise * .8)}px)}}"
                   f"100%{{transform:translate({n(dx[3])}px,{n(-rise)}px);opacity:0}}}}"
                   f".w{i}{{animation:w{i} {n(dur)}s ease-in-out infinite;animation-delay:{n(delay)}s}}")
        b.append(f'<g transform="translate({n(x)} {n(y)}) scale({n(size)})"><g class="w{i}">'
                 '<circle r="30" fill="url(#wisp)"/><circle r="3.2" fill="#E6FFF8"/></g></g>')
    b.append('<rect class="flash" width="1600" height="1000" fill="#DDEBFF"/>')
    css.append(REDUCED)
    return svg_doc("".join(b), "".join(css), "".join(defs))


# ---------------------------------------------------------------- Chat 背景（克制，正文直接压在上面）
def yang_chat():
    css = ".spinA{animation:spin 600s linear infinite}.spinB,.spinC{animation:none}" + SPIN + REDUCED
    defs = ('<radialGradient id="sun" cx="260" cy="120" r="700" gradientUnits="userSpaceOnUse">'
            '<stop offset="0" stop-color="#FFF7D6" stop-opacity=".7"/><stop offset="1" stop-color="#FFF7D6" stop-opacity="0"/></radialGradient>'
            + fiber_pattern("fiber", "#A07E3C", 5, ".18"))
    b = ['<rect width="1600" height="1000" fill="#F1DFA4"/>',
         '<rect width="1600" height="1000" fill="url(#sun)"/>',
         '<rect width="1600" height="1000" fill="url(#fiber)"/>',
         '<g transform="translate(1390 830)" opacity=".075">'
         + bagua(330, "#B8251A", "#B8251A", "#B8251A", "#B8251A", "#F1DFA4", mountains=False) + '</g>']
    return svg_doc("".join(b), css, defs)


def yin_chat():
    rnd = random.Random(31)
    css = [".spinA{animation:spin 600s linear infinite}.spinB,.spinC{animation:none}", SPIN]
    defs = ('<radialGradient id="sky" cx="300" cy="0" r="1100" gradientUnits="userSpaceOnUse">'
            '<stop offset="0" stop-color="#25122C"/><stop offset=".6" stop-color="#120D16"/><stop offset="1" stop-color="#0E0B10"/></radialGradient>'
            '<radialGradient id="speck"><stop offset="0" stop-color="#9FFFE3" stop-opacity=".8"/><stop offset="1" stop-color="#67E0C0" stop-opacity="0"/></radialGradient>')
    b = ['<rect width="1600" height="1000" fill="url(#sky)"/>',
         '<g transform="translate(1390 830)" opacity=".07">'
         + bagua(330, "#FF4B33", "#FF4B33", "#FF4B33", "#FF4B33", "#0E0B10", mountains=False) + '</g>']
    for i in range(14):
        x, y = rnd.uniform(0, 1600), rnd.uniform(200, 1000)
        rise, dx = rnd.uniform(240, 420), rnd.uniform(-50, 50)
        dur, delay = rnd.uniform(26, 44), -rnd.uniform(0, 44)
        css.append(f"@keyframes s{i}{{0%{{transform:translate(0,0);opacity:0}}20%{{opacity:.55}}"
                   f"70%{{opacity:.35}}100%{{transform:translate({n(dx)}px,{n(-rise)}px);opacity:0}}}}"
                   f".s{i}{{animation:s{i} {n(dur)}s linear infinite;animation-delay:{n(delay)}s}}")
        b.append(f'<g transform="translate({n(x)} {n(y)})"><circle class="s{i}" r="{n(rnd.uniform(5, 9))}" fill="url(#speck)"/></g>')
    css.append(REDUCED)
    return svg_doc("".join(b), "".join(css), defs)


# ---------------------------------------------------------------- 阅读栏：把整条对话变成一道符
CORNER = ('<symbol id="corner" viewBox="0 0 48 48" overflow="visible">'
          '<path d="M1 46V1H46M8 46V8H46M15 34V15H34V27H22V22" fill="none" stroke-width="1.6" stroke-linecap="square"/></symbol>')


def corners(color):
    u = f'<use href="#corner" x="14" y="14" width="42" height="42" stroke="{color}"/>'
    return (u  # 左上
            + f'<svg x="100%" y="0" overflow="visible"><g transform="scale(-1 1)">{u}</g></svg>'   # 右上
            + f'<svg x="0" y="100%" overflow="visible"><g transform="scale(1 -1)">{u}</g></svg>'   # 左下
            + f'<svg x="100%" y="100%" overflow="visible"><g transform="scale(-1 -1)">{u}</g></svg>')  # 右下


def edges(color, op_outer, op_inner, glow=None):
    g = ""
    if glow:
        g = (f'<rect x="0" y="0" width="10" height="100%" fill="{glow}" opacity=".07"/>'
             f'<svg x="100%" y="0" overflow="visible"><rect x="-10" y="0" width="10" height="100%" fill="{glow}" opacity=".07"/></svg>')
    return (g + f'<rect x="0" y="0" width="3" height="100%" fill="{color}" opacity="{op_outer}"/>'
            f'<rect x="7" y="0" width="1" height="100%" fill="{color}" opacity="{op_inner}"/>'
            f'<svg x="100%" y="0" overflow="visible">'
            f'<rect x="-3" y="0" width="3" height="100%" fill="{color}" opacity="{op_outer}"/>'
            f'<rect x="-8" y="0" width="1" height="100%" fill="{color}" opacity="{op_inner}"/></svg>')


# 输入框几何（实测 Antigravity 2.42）：chatColumn 图层底边 = 对话区底边，
# 输入框底部留 16px、单行高 99px → 顶边在底边上方 115px；横向占 48px … 宽-48px（两侧 3rem 页边）。
EDGE = 115
EDGE_CSS = (".band{width:calc(100% - 128px)}"
            ".rise{animation:rise 7s ease-out infinite}"
            "@keyframes rise{0%{transform:translateY(0);opacity:0}15%{opacity:.95}100%{transform:translateY(-56px);opacity:0}}"
            ".flame{animation:flame 1.1s ease-in-out infinite alternate}"
            "@keyframes flame{from{transform:scale(1,1);opacity:.8}to{transform:scale(.84,1.18);opacity:1}}"
            ".tuck{animation:tuck 4s ease-in-out infinite alternate}"
            "@keyframes tuck{from{transform:rotate(-12deg)}to{transform:rotate(-7deg)}}")


def edge_layer(mode):
    """贴着输入框顶边的特效，锚定在图层底部。"""
    rnd = random.Random(53 if mode == "yang" else 59)
    out = []
    if mode == "yang":
        out.append(f'<rect class="band" x="64" y="{-EDGE - 52}" height="52" fill="url(#auraY)"/>'
                   f'<rect class="band" x="64" y="{-EDGE - 1.6}" height="1.2" fill="#B8251A" opacity=".4"/>')
        # 卦象符文从输入框升起
        for i, pct in enumerate([9, 17, 26, 34, 43, 52, 60, 68, 77]):
            bits = "".join(rnd.choice("01") for _ in range(3))
            col = "#B8251A" if i % 3 == 0 else "#C08A12"
            out.append(f'<svg x="{pct}%" y="0" overflow="visible"><g class="rise" '
                       f'style="animation-duration:{rnd.uniform(5.5, 9):.1f}s;animation-delay:{-rnd.uniform(0, 9):.1f}s">'
                       + mascot._mini_trigram(0, -EDGE - 8, bits, col, w=9, t=1.6, g=1.8) + '</g></svg>')
        for pct in (13, 30, 47, 64, 72, 88):
            out.append(f'<svg x="{pct}%" y="0" overflow="visible"><circle class="rise" cy="{-EDGE - 4}" r="{rnd.uniform(1.2, 2):.1f}" '
                       f'fill="#E0A82E" style="animation-duration:{rnd.uniform(4, 7):.1f}s;animation-delay:{-rnd.uniform(0, 7):.1f}s"/></svg>')
    else:
        out.append(f'<rect class="band" x="64" y="{-EDGE - 56}" height="56" fill="url(#auraR)"/>'
                   f'<rect class="band" x="64" y="{-EDGE - 1.6}" height="1.2" fill="#FF4B33" opacity=".55"/>')
        # 插在输入框后面的一道符（下半截被输入框挡住）
        out.append(f'<g transform="translate(86 {-EDGE + 6})"><g class="tuck">'
                   '<rect x="-9" y="-46" width="18" height="70" rx="1" fill="#F2C744"/>'
                   '<rect x="-6.8" y="-43.8" width="13.6" height="66" fill="none" stroke="#C8321F" stroke-width="1"/>'
                   + text("敕", 0, -36, 9, KAI, "#C8321F", 700) + text("令", 0, -26, 9, KAI, "#C8321F", 700)
                   + '<path d="M-3 -19h6M0 -19v5q4 1.4 0 3.2t0 3.2q-4 1.4 0 3.2" fill="none" stroke="#C8321F" stroke-width="1.2" stroke-linecap="round"/>'
                   '</g></g>')
        # 鬼火烛：一排小火苗立在输入框顶边
        for pct in (16, 27, 38, 49, 60, 71, 92):
            s_ = rnd.uniform(.8, 1.15)
            out.append(f'<svg x="{pct}%" y="0" overflow="visible"><g transform="translate(0 {-EDGE + 1}) scale({s_:.2f})">'
                       '<circle cy="-7" r="11" fill="url(#wispHalo)"/>'
                       f'<g class="flame" style="animation-duration:{rnd.uniform(.8, 1.4):.2f}s;animation-delay:{-rnd.uniform(0, 1.4):.2f}s">'
                       '<path d="M0 -15C3.4 -10 5.4 -6.6 5.4 -3.2C5.4 .4 2.8 2 0 2C-2.8 2-5.4 .4-5.4 -3.2C-5.4 -6.6-3.4 -10 0 -15Z" fill="url(#wispG)"/>'
                       '</g></g></svg>')
        for pct in (21, 44, 55, 66, 83):
            out.append(f'<svg x="{pct}%" y="0" overflow="visible"><circle class="rise" cy="{-EDGE - 10}" r="{rnd.uniform(1.2, 2.2):.1f}" '
                       f'fill="#9FFFE3" style="animation-duration:{rnd.uniform(5, 8):.1f}s;animation-delay:{-rnd.uniform(0, 8):.1f}s"/></svg>')
    return f'<svg x="0" y="100%" overflow="visible">{"".join(out)}</svg>'


RUN_DUR = 32  # 秒：大部分时间在右段站着，偶尔沿输入框跑到左端再跑回来
HOME_DX, LEFT_DX = -118, 96  # 站位：距右缘 / 左缘（含 48px 页边）


def mascot_layer(mode):
    """Gemini 小人站在输入框右段，伙伴跟着飘；每 32 秒沿输入框顶边跑一个来回。

    用 SMIL 同步移动：外层 <svg x> 在 100% 与 0% 之间插值（自适应栏宽），
    内层 translate 同步在「距右缘」和「距左缘」两个偏移之间插值，两者线性叠加正好走直线。
    """
    kt = "0;0.62;0.75;0.79;0.92;1"
    xs = "100%;100%;0%;0%;100%;100%"
    tr = ";".join(f"{dx} {-EDGE}" for dx in (HOME_DX, HOME_DX, LEFT_DX, LEFT_DX, HOME_DX, HOME_DX))
    # 跑动时身体朝跑的方向前倾，并加快颠步
    lean = ('<animateTransform attributeName="transform" type="rotate" dur="{d}s" repeatCount="indefinite" '
            'keyTimes="0;0.62;0.635;0.735;0.75;0.79;0.805;0.905;0.92;1" values="0;0;-9;-9;0;0;9;9;0;0"/>').format(d=RUN_DUR)
    bounce = ('<animateTransform attributeName="transform" type="translate" dur="{d}s" repeatCount="indefinite" '
              'keyTimes="{k}" values="{v}"/>')
    ks, vs = [0, .62], ["0 0", "0 0"]
    for seg in ((.62, .75), (.79, .92)):  # 跑动段内每 0.004 一步颠一下
        t = seg[0]
        while t < seg[1] - .004:
            ks += [round(t + .002, 4), round(t + .004, 4)]
            vs += ["0 -6", "0 0"]
            t += .004
        ks.append(seg[1]); vs.append("0 0")
        if seg[0] == .62:
            ks.append(.79); vs.append("0 0")
    ks.append(1); vs.append("0 0")
    bounce = bounce.format(d=RUN_DUR, k=";".join(str(k) for k in ks), v=";".join(vs))
    if mode == "yang":
        who = f'<g transform="scale(.8)">{mascot.yang_chibi()}</g>'
        buddy = '<g transform="translate(-58 -82)">' + mascot.yang_buddy() + '</g>'
        flip = ""
    else:
        who = f'<g transform="scale(.8)">{mascot.yin_chibi()}</g>'
        buddy = '<g transform="translate(-74 -84)">' + mascot.yin_buddy() + '</g>'
        # 僵尸双臂朝左：折返时转身朝右
        flip = ('<animateTransform attributeName="transform" type="scale" dur="{d}s" repeatCount="indefinite" '
                'keyTimes="0;0.77;0.775;0.92;0.925;1" values="1 1;1 1;-1 1;-1 1;1 1;1 1"/>').format(d=RUN_DUR)
    return (f'<svg x="100%" y="100%" overflow="visible">'
            f'<animate attributeName="x" dur="{RUN_DUR}s" repeatCount="indefinite" keyTimes="{kt}" values="{xs}"/>'
            f'<g transform="translate({HOME_DX} {-EDGE})">'
            f'<animateTransform attributeName="transform" type="translate" dur="{RUN_DUR}s" repeatCount="indefinite" keyTimes="{kt}" values="{tr}"/>'
            f'<g>{bounce}<g>{lean}<g>{flip}{buddy}{who}</g></g></g></g></svg>')


AURA_DEFS = ('<linearGradient id="auraY" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#E0A82E" stop-opacity=".34"/>'
             '<stop offset="1" stop-color="#E0A82E" stop-opacity="0"/></linearGradient>'
             '<linearGradient id="auraR" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#FF3B2A" stop-opacity=".3"/>'
             '<stop offset="1" stop-color="#FF3B2A" stop-opacity="0"/></linearGradient>')


def yang_column():
    body = ('<rect width="100%" height="100%" fill="#F6D265" opacity=".26"/>'
            + edges("#B8251A", ".6", ".45") + corners("#B8251A")
            + edge_layer("yang") + mascot_layer("yang"))
    css = EDGE_CSS + mascot.CSS + REDUCED
    return svg_doc(body, css, CORNER + AURA_DEFS + mascot.DEFS, fluid=True)


def yin_column():
    rnd = random.Random(41)
    css = (".rain{animation:rain 64s linear infinite}.rain.up{animation-direction:reverse;animation-duration:80s}"
           "@keyframes rain{from{transform:translateY(-1600px)}to{transform:translateY(0)}}" + EDGE_CSS + mascot.CSS + REDUCED)
    glyphs = []
    for i in range(40):
        bits = "".join(rnd.choice("01") for _ in range(3))
        hot = rnd.random() < .12
        col, op = ("#FF4B33", ".42") if hot else ("#F3C24F", ".2")
        bars = []
        for k, ch in enumerate(bits):
            y = i * 40 + 8 + k * 5
            if ch == "1":
                bars.append(f'<rect x="0" y="{y}" width="16" height="2.6"/>')
            else:
                bars.append(f'<rect x="0" y="{y}" width="6.4" height="2.6"/><rect x="9.6" y="{y}" width="6.4" height="2.6"/>')
        glyphs.append(f'<g fill="{col}" opacity="{op}">{"".join(bars)}</g>')
    defs = CORNER + AURA_DEFS + mascot.DEFS + f'<g id="stack">{"".join(glyphs)}</g>'
    stack = '<use href="#stack"/><use href="#stack" y="1600"/><use href="#stack" y="3200"/>'
    body = (edges("#FF4B33", ".5", ".32", glow="#FF4B33") + corners("#FF4B33")
            + f'<g transform="translate(20 0)"><g class="rain">{stack}</g></g>'
            + f'<svg x="100%" y="0" overflow="visible"><g transform="translate(-36 0)"><g class="rain up">{stack}</g></g></svg>'
            + edge_layer("yin") + mascot_layer("yin"))
    return svg_doc(body, css, defs, fluid=True)


# ---------------------------------------------------------------- 插件图标
def logo():
    body = ('<rect x="4" y="4" width="120" height="120" rx="26" fill="#F2C744"/>'
            '<rect x="16" y="16" width="96" height="96" rx="6" fill="none" stroke="#B8251A" stroke-width="3.5"/>'
            '<rect x="22" y="22" width="84" height="84" rx="3" fill="none" stroke="#B8251A" stroke-width="1.4"/>'
            + text("敕", 64, 56, 54, KAI, "#B8251A", 700)
            + '<g fill="#B8251A" transform="translate(64 0)">' + trigram_bars("101", -87, -6, 13, 3.2, 3.4) + '</g>')
    return svg_doc(body, "", "", 128, 128)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    files = {
        "yang-home.svg": yang_home(), "yin-home.svg": yin_home(),
        "yang-chat.svg": yang_chat(), "yin-chat.svg": yin_chat(),
        "yang-column.svg": yang_column(), "yin-column.svg": yin_column(),
        "logo.svg": logo(),
    }
    for name, svg in files.items():
        (OUT / name).write_text(svg, encoding="utf-8")
        print(f"{name:16s} {len(svg.encode()) / 1024:7.1f} KiB")


if __name__ == "__main__":
    main()
