# -*- coding: utf-8 -*-
"""Gemini 小人（原创 Q 版猫耳少女）：阳 = 小道长，阴 = 小僵尸。

坐标系：原点在双脚正中（站立面），y 向上为负，身高约 145。
所有动画都是内联 CSS，transform-origin 依赖「父级 translate + 子级绕 0 0 变换」的写法。
"""

LINE = "#3A2A3F"
SKIN = "#FFE7D9"
SKIN_SHADE = "#F4CDBE"
SKIN_YIN = "#F2EDF4"
ROBE_YANG = "#34418C"
ROBE_YIN = "#21566B"
CINNABAR = "#C8321F"
GOLD = "#E9B949"
CLOTH = "#F6F1E2"
KAI = "'Kaiti SC','STKaiti','KaiTi','Songti SC','SimSun',serif"

SPARKLE = "M0 -6Q1 -1 6 0Q1 1 0 6Q-1 1 -6 0Q-1 -1 0 -6Z"

DEFS = (
    '<linearGradient id="hairG" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#7B9BF5"/><stop offset=".55" stop-color="#9C8DF3"/><stop offset="1" stop-color="#EBA6CF"/></linearGradient>'
    '<linearGradient id="hairTop" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#7393F2"/><stop offset="1" stop-color="#9A90F1"/></linearGradient>'
    '<linearGradient id="eyeG" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#2F3478"/><stop offset="1" stop-color="#8479F2"/></linearGradient>'
    '<linearGradient id="gemG" x1="0" y1="0" x2="1" y2="1">'
    '<stop offset="0" stop-color="#4C8DFF"/><stop offset=".45" stop-color="#9A6CF2"/><stop offset=".8" stop-color="#F26BA6"/><stop offset="1" stop-color="#FFC24B"/></linearGradient>'
    '<linearGradient id="tailG" x1="0" y1="0" x2="1" y2="1">'
    '<stop offset="0" stop-color="#8EAEF7"/><stop offset="1" stop-color="#E9A6CF"/></linearGradient>'
    '<linearGradient id="wispG" x1="0" y1="1" x2="0" y2="0">'
    '<stop offset="0" stop-color="#E4FFF8"/><stop offset=".45" stop-color="#7FEACB"/><stop offset="1" stop-color="#2FB89A" stop-opacity=".2"/></linearGradient>'
    '<radialGradient id="wispHalo"><stop offset="0" stop-color="#67E0C0" stop-opacity=".45"/><stop offset="1" stop-color="#67E0C0" stop-opacity="0"/></radialGradient>'
    '<radialGradient id="gemHalo"><stop offset="0" stop-color="#B49CFF" stop-opacity=".45"/><stop offset="1" stop-color="#B49CFF" stop-opacity="0"/></radialGradient>'
    '<radialGradient id="spellHalo"><stop offset="0" stop-color="#FFE38A" stop-opacity=".95"/><stop offset="1" stop-color="#FFE38A" stop-opacity="0"/></radialGradient>'
)

CSS = (
    ".blink{animation:blink 5.2s infinite}"
    "@keyframes blink{0%,93%,100%{transform:scaleY(1)}95.5%{transform:scaleY(.08)}}"
    ".tail{animation:tail 2.6s ease-in-out infinite alternate}"
    "@keyframes tail{from{transform:rotate(-9deg)}to{transform:rotate(11deg)}}"
    ".earL{animation:ear 7s ease-in-out infinite}.earR{animation:ear 7s ease-in-out infinite;animation-delay:-3.4s}"
    "@keyframes ear{0%,90%,100%{transform:rotate(0)}93%{transform:rotate(-9deg)}96%{transform:rotate(4deg)}}"
    ".float{animation:float 3.4s ease-in-out infinite alternate}"
    "@keyframes float{from{transform:translateY(0)}to{transform:translateY(-3px)}}"
    ".wave{animation:wave 1.6s ease-in-out infinite alternate}"
    "@keyframes wave{from{transform:rotate(-7deg)}to{transform:rotate(9deg)}}"
    ".spell{animation:spell 6s ease-out infinite}"
    "@keyframes spell{0%,70%{opacity:0;transform:scale(.4)}76%{opacity:1;transform:scale(1.1)}100%{opacity:0;transform:scale(1.6)}}"
    ".hop{animation:hop 1.15s cubic-bezier(.45,0,.55,1) infinite}"
    "@keyframes hop{0%,100%{transform:translateY(0) scale(1.07,.93)}12%{transform:translateY(0) scale(.95,1.06)}"
    "45%{transform:translateY(-17px) scale(1,1)}78%{transform:translateY(-1px) scale(.98,1.03)}}"
    ".fu{animation:fu 1.15s ease-in-out infinite}"
    "@keyframes fu{0%,100%{transform:rotate(-4deg)}45%{transform:rotate(14deg)}80%{transform:rotate(-10deg)}}"
    ".bob{animation:bob 2.8s ease-in-out infinite alternate}"
    "@keyframes bob{from{transform:translateY(0) rotate(-8deg)}to{transform:translateY(-7px) rotate(8deg)}}"
    ".flick{animation:flick 1.3s ease-in-out infinite alternate}"
    "@keyframes flick{from{transform:scale(1,1);opacity:.85}to{transform:scale(.92,1.08);opacity:1}}"
    ".twinkle{animation:twinkle 2.2s ease-in-out infinite}"
    "@keyframes twinkle{0%,100%{opacity:0;transform:scale(.3)}50%{opacity:1;transform:scale(1)}}"
)


def _eye_open(cx, cy):
    flick = "M5.6 -5.6l2.2 -1.4" if cx > 0 else "M-5.6 -5.6l-2.2 -1.4"
    return (f'<g transform="translate({cx} {cy})"><g class="blink">'
            '<ellipse rx="4.8" ry="6.2" fill="url(#eyeG)"/>'
            '<ellipse cy=".9" rx="2.4" ry="3.3" fill="#1D1A47"/>'
            '<circle cx="-1.7" cy="-2.4" r="1.75" fill="#fff"/><circle cx="1.6" cy="2.5" r=".85" fill="#fff" opacity=".9"/>'
            f'</g><path d="M-6.3 -5Q0 -9.6 6.3 -5" fill="none" stroke="{LINE}" stroke-width="2.3" stroke-linecap="round"/>'
            f'<path d="{flick}" stroke="{LINE}" stroke-width="1.6" stroke-linecap="round"/></g>')


def _eye_happy(cx, cy):
    return (f'<path transform="translate({cx} {cy})" d="M-5.2 1.8Q0 -5.2 5.2 1.8" fill="none" stroke="{LINE}" '
            'stroke-width="2.3" stroke-linecap="round"/>')


def _sparkle(x, y, s, fill, cls="", extra=""):
    c = f' class="{cls}"' if cls else ""
    return f'<g transform="translate({x} {y}) scale({s})"><path{c} d="{SPARKLE}" fill="{fill}"{extra}/></g>'


def _tail():
    return ('<g transform="translate(-8 -30)"><g class="tail">'
            '<path d="M0 0C-20 2-33-12-29-29C-27-37-18-38-19-30" fill="none" stroke="url(#tailG)" stroke-width="6.5" stroke-linecap="round"/>'
            '</g></g>')


def _back_hair():
    return ('<path d="M-27 -104C-37 -86-36 -62-31 -46Q-27 -38-21 -44Q-18 -40-13 -45L13 -45Q18 -40 21 -44Q27 -38 31 -46'
            'C36 -62 37 -86 27 -104Z" fill="url(#hairG)"/>')


def _ears(inner="#F6B4C8"):
    one = (f'<path d="M-23 -113L-27.5 -136L-9 -122Z" fill="#7E99F2"/>'
           f'<path d="M-21.5 -116L-24.6 -130.5L-13 -122Z" fill="{inner}"/>')
    return (f'<g transform="translate(-16 -117)"><g class="earL"><g transform="translate(16 117)">{one}</g></g></g>'
            f'<g transform="translate(16 -117)"><g class="earR"><g transform="translate(-16 117) scale(-1 1)">{one}</g></g></g>')


def _face(skin, blush, mouth):
    return (f'<rect x="-3.6" y="-74" width="7.2" height="8" fill="{SKIN_SHADE}"/>'
            f'<ellipse cx="0" cy="-96" rx="26.5" ry="24.5" fill="{skin}"/>'
            f'<ellipse cx="-16.5" cy="-84.5" rx="4.4" ry="2.3" fill="{blush}" opacity=".55"/>'
            f'<ellipse cx="16.5" cy="-84.5" rx="4.4" ry="2.3" fill="{blush}" opacity=".55"/>' + mouth)


def _bangs():
    return ('<path d="M-27.5 -97C-30 -118-14 -126.5 0 -126.5C14 -126.5 30 -118 27.5 -97'
            'L24 -104L20.5 -99L16 -108.5L11 -100.5L5.5 -109.5L0 -101.5L-5.5 -109.5L-11 -100.5L-16 -108.5L-20.5 -99L-24 -104Z" fill="url(#hairTop)"/>'
            '<path d="M-27.5 -100C-33 -88-31.5 -72-25.5 -62C-24.5 -72-23.5 -86-21 -98Z" fill="url(#hairG)"/>'
            '<path d="M27.5 -100C33 -88 31.5 -72 25.5 -62C24.5 -72 23.5 -86 21 -98Z" fill="url(#hairG)"/>'
            '<path d="M-12 -121Q-4 -125 4 -123" fill="none" stroke="#B9C8FF" stroke-width="1.6" stroke-linecap="round" opacity=".7"/>')


def _mini_trigram(x, y, bits, color, w=7.0, t=1.3, g=1.5):
    out = []
    for k, b in enumerate(bits):
        yy = y - k * (t + g)
        if b == "1":
            out.append(f'<rect x="{x - w / 2}" y="{yy}" width="{w}" height="{t}" fill="{color}"/>')
        else:
            s = w / 2 - .9
            out.append(f'<rect x="{x - w / 2}" y="{yy}" width="{s}" height="{t}" fill="{color}"/>'
                       f'<rect x="{x + .9}" y="{yy}" width="{s}" height="{t}" fill="{color}"/>')
    return "".join(out)


def _mini_taiji(cx, cy, r, dark, light):
    h = r / 2
    return (f'<g transform="translate({cx} {cy})"><circle r="{r}" fill="{light}"/>'
            f'<path d="M0 {-r}A{r} {r} 0 0 1 0 {r}A{h} {h} 0 0 1 0 0A{h} {h} 0 0 0 0 {-r}Z" fill="{dark}"/>'
            f'<circle cy="{-h}" r="{r / 6}" fill="{dark}"/><circle cy="{h}" r="{r / 6}" fill="{light}"/></g>')


def _cloud_seat():
    return ('<g transform="translate(0 2)">'
            '<path d="M-24 0C-31 0-32-8-25-10C-25-17-15-19-11-14C-8-21 6-21 8-13C13-18 24-15 22-8C29-8 30 0 23 0Z" '
            f'fill="#FBF3DA" stroke="{CINNABAR}" stroke-width="1.6" stroke-linejoin="round"/>'
            f'<path d="M-17 -5q-1 -5 4 -5q4 0 3 4M6 -7q0 -5 5 -5q4 0 3 4" fill="none" stroke="{CINNABAR}" stroke-width="1.2" stroke-linecap="round"/>'
            '</g>')


# ---------------------------------------------------------------- 阳：小道长
def yang_chibi():
    p = [_tail(), _back_hair()]
    # 腿与布鞋
    p.append('<rect x="-8.5" y="-16" width="6.5" height="12.5" rx="2" fill="#F7F4FF"/>'
             '<rect x="2" y="-16" width="6.5" height="12.5" rx="2" fill="#F7F4FF"/>')
    shoe = '<path d="M-11.5 -3.2Q-11.5 -6.4-8.2 -6.4L-2.4 -6.4Q0 -6.4 0 -3.4L0 -1.2Q0 0-1.4 0L-10.2 0Q-11.5 0-11.5 -1.4Z" fill="#2A2238"/>'
    p.append(shoe + f'<g transform="scale(-1 1)">{shoe}</g>')
    # 道袍下摆
    p.append(f'<path d="M-15 -51L15 -51L25.5 -14Q0 -9.5-25.5 -14Z" fill="{ROBE_YANG}"/>'
             f'<path d="M-23.8 -18Q0 -13.4 23.8 -18" fill="none" stroke="{CLOTH}" stroke-width="1.5"/>'
             f'<path d="M-25.5 -14Q0 -9.5 25.5 -14" fill="none" stroke="{CINNABAR}" stroke-width="2.6" stroke-linecap="round"/>'
             '<path d="M0.5 -51L-1.5 -11.5" stroke="#262F6E" stroke-width="1.1"/>'
             + _mini_trigram(11, -27, "101", GOLD))
    # 上身
    p.append(f'<path d="M-13 -67.5Q0 -71.5 13 -67.5L15 -51L-15 -51Z" fill="{ROBE_YANG}"/>'
             f'<path d="M-9.6 -67.8L0 -55.5L9.6 -67.8" fill="none" stroke="{CLOTH}" stroke-width="3.6" stroke-linejoin="round"/>'
             f'<path d="M-8.2 -64.6L0 -54L8.2 -64.6" fill="none" stroke="{CINNABAR}" stroke-width="1.1" stroke-linejoin="round"/>')
    # 腰带 + 太极结 + 飘带
    p.append(f'<rect x="-15.4" y="-53" width="30.8" height="5" rx="1" fill="{CINNABAR}"/>'
             f'<path d="M4.6 -48.5L1.8 -36L5.4 -37L8 -48.5Z" fill="{CINNABAR}"/>'
             '<path d="M8 -48.5L9.4 -38L12 -39.6L10.2 -48.5Z" fill="#A82518"/>'
             + _mini_taiji(6.5, -50.5, 3.4, CINNABAR, "#FBF1D0"))
    # 左臂（自然下垂，大袖）
    p.append(f'<path d="M-11.5 -66.5C-20 -62.5-25.5 -50.5-25.5 -40.5L-14 -38.5C-14 -48-12 -56-9.5 -61.5Z" fill="{ROBE_YANG}"/>'
             f'<path d="M-25.5 -40.5L-14 -38.5L-14.5 -35.4L-25.9 -37.4Z" fill="{CLOTH}"/>'
             f'<circle cx="-19.8" cy="-33.6" r="3.3" fill="{SKIN}"/>')
    # 头
    p.append(_ears())
    p.append('<circle cx="0" cy="-128" r="7.6" fill="url(#hairTop)"/>')  # 道髻
    mouth = (f'<path d="M-3.4 -82.4Q-1.7 -80.2 0 -82.4Q1.7 -80.2 3.4 -82.4" fill="none" stroke="#9A4646" '
             'stroke-width="1.3" stroke-linecap="round"/>')
    p.append(_face(SKIN, "#FF9BB0", mouth))
    p.append(_eye_open(-10, -93) + _eye_open(10, -93))
    p.append(_bangs())
    p.append('<path d="M-11.5 -133L11.5 -125" stroke="#8A5A2A" stroke-width="2.2" stroke-linecap="round"/>'
             f'<circle cx="11.5" cy="-125" r="1.9" fill="{CINNABAR}"/>')  # 木簪
    p.append(_sparkle(-17.5, -113, 1.05, "url(#gemG)"))  # 星星发夹
    # 右臂举符挥动（画在头发前面）
    fu = ('<g transform="translate(17 -26.5) rotate(12)">'
          '<circle cx="0" cy="-12" r="17" fill="url(#spellHalo)" class="spell"/>'
          f'<rect x="-5.4" y="-26" width="10.8" height="26" rx="1" fill="#F4C93E" stroke="{CINNABAR}" stroke-width=".8"/>'
          f'<text x="0" y="-20.2" font-family="{KAI}" font-size="6.6" font-weight="700" fill="{CINNABAR}" text-anchor="middle" dominant-baseline="central">敕</text>'
          f'<path d="M-2.4 -15h4.8M0 -15v4q3 1 0 2.6t0 2.6q-3 1 0 2.6" fill="none" stroke="{CINNABAR}" stroke-width=".9" stroke-linecap="round"/>'
          '</g>')
    p.append('<g transform="translate(12 -65)"><g class="wave">'
             f'<path d="M0 0C8 -1 16 -6 20 -16L13.5 -20.5C10 -12 5 -7-1.5 -4.5Z" fill="{ROBE_YANG}"/>'
             f'<path d="M20 -16L13.5 -20.5L11.8 -23L18.6 -18.6Z" fill="{CLOTH}"/>'
             + fu +
             f'<circle cx="16.8" cy="-23.6" r="3.4" fill="{SKIN}"/>'
             '</g></g>')
    body = "".join(p)
    return f'<g class="float">{_cloud_seat()}<g transform="translate(0 -7)">{body}</g></g>'


def yang_buddy():
    """Gemini 星灵：渐变四角星 + 小表情。"""
    return ('<g class="bob">'
            '<circle r="20" fill="url(#gemHalo)"/>'
            f'<g transform="scale(2.5)"><path d="{SPARKLE}" fill="url(#gemG)"/></g>'
            '<circle cx="-2.6" cy="-1" r="1.25" fill="#1D1A47"/><circle cx="2.6" cy="-1" r="1.25" fill="#1D1A47"/>'
            '<path d="M-1.8 1.8Q0 3.6 1.8 1.8" fill="none" stroke="#1D1A47" stroke-width="1" stroke-linecap="round"/>'
            '<ellipse cx="-4.4" cy="1.4" rx="1.4" ry=".8" fill="#FF8FB1" opacity=".7"/><ellipse cx="4.4" cy="1.4" rx="1.4" ry=".8" fill="#FF8FB1" opacity=".7"/>'
            + _sparkle(13, -11, .55, "#FFC24B", "twinkle")
            + _sparkle(-12, -14, .4, "#8FB3FF", "twinkle", ' style="animation-delay:-1.1s"')
            + '</g>')


# ---------------------------------------------------------------- 阴：小僵尸
def yin_chibi():
    p = [_tail(), _back_hair()]
    # 远侧手臂（在身体后面）
    p.append(f'<path d="M-8 -68.5L-33 -69.5L-33.5 -62.5L-8 -61Z" fill="#17404F"/>'
             f'<path d="M-33 -69.5L-37.5 -69L-38 -62L-33.5 -62.5Z" fill="#C9A23E"/>'
             f'<path d="M-38 -64.5q-4.6 .8-5.4 4.8q1.8 .9 3.6 -.8q0 2.8 1.9 3.6q1 -2.8 0 -6Z" fill="#E4DEE8"/>')
    # 并拢的腿 + 朝靴
    p.append('<rect x="-6.8" y="-16" width="13.6" height="11.5" rx="2" fill="#EDEAF5"/>'
             '<path d="M0 -15.5V-5" stroke="#CFC9DC" stroke-width=".8"/>'
             '<path d="M-9.2 -6H9.2V-1.4Q9.2 0 7.8 0H-7.8Q-9.2 0-9.2 -1.4Z" fill="#1B1622"/>'
             '<rect x="-9.4" y="-1.8" width="18.8" height="1.8" rx=".6" fill="#EDE2CB"/>')
    # 清式长袍
    p.append(f'<path d="M-14 -51L14 -51L19.5 -13Q0 -10-19.5 -13Z" fill="{ROBE_YIN}"/>'
             f'<path d="M-18.6 -17.5q3.1 -2.2 6.2 0t6.2 0t6.2 0t6.2 0t6.2 0t6.2 0" fill="none" stroke="{GOLD}" stroke-width="1"/>'
             f'<path d="M-19.5 -13Q0 -10 19.5 -13" fill="none" stroke="{GOLD}" stroke-width="2.3" stroke-linecap="round"/>'
             f'<path d="M-13 -67.5Q0 -71.5 13 -67.5L14 -51L-14 -51Z" fill="{ROBE_YIN}"/>'
             f'<path d="M-7.4 -68.3Q0 -63 7.4 -68.3" fill="none" stroke="{GOLD}" stroke-width="2.2" stroke-linecap="round"/>'
             f'<rect x="-14.2" y="-52.5" width="28.4" height="3.6" rx="1" fill="{GOLD}"/>'
             f'<rect x="-7.2" y="-64.5" width="14.4" height="11.4" fill="#143844" stroke="{GOLD}" stroke-width="1"/>'
             + _mini_taiji(0, -58.8, 3.6, "#FF4B33", "#F3E6C8"))
    # 近侧手臂前伸
    p.append(f'<path d="M-10 -66L-35 -64.5L-36 -56.5L-10 -57.5Z" fill="{ROBE_YIN}"/>'
             f'<path d="M-35 -64.5L-40.5 -64L-41.5 -56L-36 -56.5Z" fill="{GOLD}"/>'
             f'<path d="M-41.4 -59q-5 1-6 5.2q2 1 4 -1q0 3 2.1 4q1.1 -3 0 -6.4Z" fill="{SKIN_YIN}"/>')
    # 头
    mouth = (f'<path d="M-3.6 -82.2Q0 -79.4 3.6 -82.2" fill="none" stroke="#7A3E5A" stroke-width="1.3" stroke-linecap="round"/>'
             f'<path d="M.8 -81.3L1.9 -78.4L2.9 -81.6Z" fill="#fff" stroke="{LINE}" stroke-width=".5" stroke-linejoin="round"/>')
    p.append(_face(SKIN_YIN, "#D49BE6", mouth))
    p.append(_eye_happy(-10.5, -92) + _eye_happy(10.5, -92))
    p.append(_bangs())
    # 清代官帽
    tassels = "".join(f'<path d="M0 -139Q{x * .55:.1f} -131 {x} -118.5" fill="none" stroke="#C8321F" stroke-width="1.3" opacity=".95"/>'
                      for x in (-15, -10, -5, 0, 5, 10, 15))
    p.append('<path d="M-18.6 -117.5Q-18 -139.5 0 -140.5Q18 -139.5 18.6 -117.5Z" fill="#1F1826"/>' + tassels +
             '<path d="M-25.5 -116.2Q0 -125 25.5 -116.2Q26.6 -112.2 22.4 -112Q0 -118.6-22.4 -112Q-26.6 -112.2-25.5 -116.2Z" fill="#2B2233"/>'
             '<path d="M-23 -113.6Q0 -120 23 -113.6" fill="none" stroke="#8E1B12" stroke-width="1.4"/>'
             '<circle cx="0" cy="-142.5" r="3.6" fill="#FF4B33"/><circle cx="-1.1" cy="-143.6" r="1.1" fill="#FFD2C8"/>')
    p.append(_ears(inner="#E7A9C6"))
    # 额头黄符
    p.append('<g transform="translate(0 -116.5)"><g class="fu">'
             f'<rect x="-5.6" y="0" width="11.2" height="27.5" rx=".8" fill="#F2C744"/>'
             f'<rect x="-4.3" y="1.3" width="8.6" height="24.9" fill="none" stroke="{CINNABAR}" stroke-width=".7"/>'
             f'<text x="0" y="6.6" font-family="{KAI}" font-size="6.6" font-weight="700" fill="{CINNABAR}" text-anchor="middle" dominant-baseline="central">敕</text>'
             f'<path d="M-2.2 11.5h4.4M0 11.5v3.6q3.2 1.1 0 2.6t0 2.6q-3.2 1.1 0 2.6" fill="none" stroke="{CINNABAR}" stroke-width=".9" stroke-linecap="round"/>'
             '</g></g>')
    p.append(_sparkle(-22.5, -103, .95, "url(#gemG)"))
    return f'<g class="hop">{"".join(p)}</g>'


def yin_buddy():
    """鬼火小灵。"""
    return ('<g class="bob"><circle r="22" fill="url(#wispHalo)"/>'
            '<g class="flick"><path d="M0 -15C5 -9 9 -4 9 2C9 7.5 4.8 11 0 11C-4.8 11-9 7.5-9 2C-9 -4-5 -9 0 -15Z" fill="url(#wispG)"/></g>'
            '<circle cx="-2.8" cy="3" r="1.2" fill="#0E2B26"/><circle cx="2.8" cy="3" r="1.2" fill="#0E2B26"/>'
            '<ellipse cx="0" cy="6.4" rx="1.2" ry="1.5" fill="#0E2B26"/>'
            '</g>')


def sheet():
    """角色设定稿（调试用）。"""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="760" height="420" viewBox="0 0 380 210">'
            f'<style>{CSS}</style><defs>{DEFS}</defs>'
            '<rect width="190" height="210" fill="#F1DFA4"/><rect x="190" width="190" height="210" fill="#0E0B10"/>'
            f'<g transform="translate(110 185)">{yang_chibi()}</g><g transform="translate(55 120)">{yang_buddy()}</g>'
            f'<g transform="translate(300 185)">{yin_chibi()}</g><g transform="translate(240 120)">{yin_buddy()}</g>'
            '</svg>\n')
