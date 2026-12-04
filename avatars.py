"""Animated Master avatars, drawn as SVG with pure CSS animation.

No image files or JavaScript needed. Idle: breathing, blinking, glowing aura,
floating sparkles and a floating book. Talking: moving mouth + sound waves.
Change colours in THEMES below.
"""

import base64

THEMES = {
    "Male": {
        "skin": "#B97A57", "skin_dark": "#9C6243", "hair": "#2F2A28",
        "cloth": "#2E3A8C", "accent": "#E07A2F", "trim": "#E9B949",
        "aura": "#F6C770", "card": "linear-gradient(160deg,#FFF4E0 0%,#FCE1C0 100%)",
        "lip": "#7A2E2E",
    },
    "Female": {
        "skin": "#C98A64", "skin_dark": "#AD7050", "hair": "#1F1A1C",
        "cloth": "#0F766E", "accent": "#BE185D", "trim": "#E9B949",
        "aura": "#F4A6C6", "card": "linear-gradient(160deg,#FFF0F5 0%,#FBD9E6 100%)",
        "lip": "#B4436C",
    },
}

CARD_CSS = """
<style>
.sj-card{border-radius:22px;padding:14px 10px 12px;text-align:center;
  box-shadow:0 8px 24px rgba(80,40,10,.12);font-family:inherit}
.sj-name{font-weight:700;font-size:1.15rem;margin-top:2px;color:#2B2118}
.sj-pill{display:inline-block;margin-top:6px;padding:3px 12px;border-radius:999px;
  font-size:.8rem;background:rgba(255,255,255,.75);color:#5B3A1E}
.sj-pill.talk{background:#2B2118;color:#FFE8C7}
.sj-svg{width:100%;max-width:260px;height:auto;display:block;margin:0 auto}
</style>
"""

SVG_CSS = """
.sj-aura{transform-box:fill-box;transform-origin:center;animation:sj-aura 4s ease-in-out infinite}
.sj-body{animation:sj-breathe 4s ease-in-out infinite}
.sj-head{transform-origin:100px 150px;animation:sj-tilt 7s ease-in-out infinite}
.sj-talking .sj-head{animation:sj-nod 1.1s ease-in-out infinite}
.sj-eyes{transform-box:fill-box;transform-origin:center;animation:sj-blink 5s infinite}
.sj-mouth{transform-box:fill-box;transform-origin:center;animation:sj-talk .28s ease-in-out infinite}
.sj-ear-l{transform-origin:64px 108px;animation:sj-swing 2.6s ease-in-out infinite}
.sj-ear-r{transform-origin:136px 108px;animation:sj-swing 2.6s ease-in-out infinite .4s}
.sj-spark{animation:sj-float 4.5s linear infinite}
.sj-book{animation:sj-book 3.5s ease-in-out infinite}
.sj-wave{transform-box:fill-box;transform-origin:left center;animation:sj-wave 1.2s ease-out infinite}
@keyframes sj-aura{0%,100%{transform:scale(1);opacity:.55}50%{transform:scale(1.07);opacity:.95}}
@keyframes sj-breathe{0%,100%{transform:translateY(0)}50%{transform:translateY(-3px)}}
@keyframes sj-tilt{0%,100%{transform:rotate(-1.6deg)}50%{transform:rotate(1.6deg)}}
@keyframes sj-nod{0%,100%{transform:rotate(-1deg) translateY(0)}50%{transform:rotate(1deg) translateY(1.5px)}}
@keyframes sj-blink{0%,93%,100%{transform:scaleY(1)}96%{transform:scaleY(.1)}}
@keyframes sj-talk{0%,100%{transform:scaleY(.3)}50%{transform:scaleY(1)}}
@keyframes sj-swing{0%,100%{transform:rotate(-9deg)}50%{transform:rotate(9deg)}}
@keyframes sj-float{0%{transform:translateY(0);opacity:0}15%{opacity:1}100%{transform:translateY(-70px);opacity:0}}
@keyframes sj-book{0%,100%{transform:translateY(0) rotate(-7deg)}50%{transform:translateY(-7px) rotate(-2deg)}}
@keyframes sj-wave{0%{opacity:0;transform:scale(.7)}40%{opacity:1}100%{opacity:0;transform:scale(1.25)}}
@media (prefers-reduced-motion: reduce){*{animation:none!important}}
"""

STAR = "M0 -5 L1.3 -1.3 L5 0 L1.3 1.3 L0 5 L-1.3 1.3 L-5 0 L-1.3 -1.3 Z"


def _sparkles(color):
    spots = [(28, 150, 0), (172, 140, 1.2), (44, 90, 2.3), (160, 70, 3.1), (100, 200, 1.8)]
    return "".join(
        f'<g transform="translate({x} {y})"><g class="sj-spark" style="animation-delay:{d}s">'
        f'<path d="{STAR}" fill="{color}"/></g></g>'
        for x, y, d in spots
    )


def _book(t):
    return f"""
<g transform="translate(146 176) scale(.85)"><g class="sj-book">
  <ellipse cx="28" cy="12" rx="36" ry="20" fill="{t['trim']}" opacity=".25"/>
  <path d="M-2 2 L28 6 L58 2 L58 26 L28 30 L-2 26 Z" fill="{t['accent']}"/>
  <path d="M0 0 Q14 -6 28 0 L28 24 Q14 18 0 24 Z" fill="#FFFDF7" stroke="#8B5E34" stroke-width="1"/>
  <path d="M28 0 Q42 -6 56 0 L56 24 Q42 18 28 24 Z" fill="#FFFDF7" stroke="#8B5E34" stroke-width="1"/>
  <path d="M5 6 H22 M5 11 H22 M5 16 H18 M33 6 H50 M33 11 H50 M33 16 H46" stroke="#C9B79C" stroke-width="1.4"/>
</g></g>"""


def _face_common(t):
    return f"""
  <ellipse cx="64" cy="100" rx="6" ry="10" fill="{t['skin_dark']}"/>
  <ellipse cx="136" cy="100" rx="6" ry="10" fill="{t['skin_dark']}"/>
  <ellipse cx="100" cy="96" rx="36" ry="42" fill="{t['skin']}"/>
  <g class="sj-eyes">
    <ellipse cx="86" cy="97" rx="5.5" ry="4.2" fill="#fff"/><circle cx="86" cy="97" r="3" fill="#2B1B12"/><circle cx="87" cy="96" r="1" fill="#fff"/>
    <ellipse cx="114" cy="97" rx="5.5" ry="4.2" fill="#fff"/><circle cx="114" cy="97" r="3" fill="#2B1B12"/><circle cx="115" cy="96" r="1" fill="#fff"/>
  </g>
  <path d="M100 100 Q96 109 99 112 Q101 113 103 111" stroke="{t['skin_dark']}" stroke-width="1.8" fill="none" stroke-linecap="round"/>
  <circle cx="79" cy="111" r="6" fill="#E07A5F" opacity=".22"/><circle cx="121" cy="111" r="6" fill="#E07A5F" opacity=".22"/>"""


def _mouth(t, talking, y):
    if talking:
        return f'<ellipse class="sj-mouth" cx="100" cy="{y + 1}" rx="6.5" ry="4.5" fill="{t["lip"]}"/>'
    return (f'<path d="M91 {y} Q100 {y + 8} 109 {y}" stroke="{t["lip"]}" stroke-width="2.4" '
            f'fill="none" stroke-linecap="round"/>')


def _male(t, talking):
    return f"""
<g class="sj-body">
  <path d="M22 232 C26 180 60 158 100 156 C140 158 174 180 178 232 Z" fill="{t['cloth']}"/>
  <path d="M118 158 C140 162 162 178 170 232 L148 232 C144 200 134 180 114 168 Z" fill="{t['accent']}"/>
  <path d="M86 126 L86 156 Q100 166 114 156 L114 126 Z" fill="{t['skin_dark']}"/>
  <path d="M88 157 L100 178 L112 157" stroke="{t['trim']}" stroke-width="3" fill="none"/>
  <line x1="100" y1="178" x2="100" y2="232" stroke="{t['trim']}" stroke-width="2"/>
  <circle cx="100" cy="192" r="2" fill="{t['trim']}"/><circle cx="100" cy="206" r="2" fill="{t['trim']}"/>
  <g class="sj-head">
    {_face_common(t)}
    <path d="M63 96 C58 56 80 46 100 46 C122 46 142 56 137 96 C134 78 126 66 112 64 C100 70 84 66 74 70 C68 76 65 86 63 96 Z" fill="{t['hair']}"/>
    <path d="M64 92 C64 84 66 78 69 74 L70 90 Z M136 92 C136 84 134 78 131 74 L130 90 Z" fill="#9A9A9A" opacity=".8"/>
    <path d="M78 86 Q86 81 93 86" stroke="{t['hair']}" stroke-width="2.8" fill="none" stroke-linecap="round"/>
    <path d="M107 86 Q114 81 122 86" stroke="{t['hair']}" stroke-width="2.8" fill="none" stroke-linecap="round"/>
    <path d="M65 104 C66 140 84 158 100 158 C116 158 134 140 135 104 C130 120 124 129 114 129 C108 125 92 125 86 129 C76 129 70 120 65 104 Z" fill="#3A3532"/>
    <path d="M90 146 Q100 153 110 146 M84 138 Q88 142 90 141 M116 138 Q112 142 110 141" stroke="#A8A8A8" stroke-width="1.6" fill="none" stroke-linecap="round"/>
    <path d="M86 118 C92 112 98 113 100 116 C102 113 108 112 114 118 C108 117 104 119 100 119 C96 119 92 117 86 118 Z" fill="{t['hair']}"/>
    {_mouth(t, talking, 123)}
    <circle cx="86" cy="97" r="10" stroke="{t['trim']}" stroke-width="1.8" fill="#fff" fill-opacity=".1"/>
    <circle cx="114" cy="97" r="10" stroke="{t['trim']}" stroke-width="1.8" fill="#fff" fill-opacity=".1"/>
    <path d="M96 96 Q100 93 104 96 M76 95 L66 92 M124 95 L134 92" stroke="{t['trim']}" stroke-width="1.6" fill="none"/>
  </g>
</g>"""


def _female(t, talking):
    return f"""
<g class="sj-body">
  <g class="sj-head"><path d="M58 100 C54 50 80 40 100 40 C120 40 146 50 142 100 C146 130 150 160 142 176 L58 176 C50 160 54 130 58 100 Z" fill="{t['hair']}"/></g>
  <path d="M22 232 C26 180 60 158 100 156 C140 158 174 180 178 232 Z" fill="{t['cloth']}"/>
  <path d="M86 126 L86 156 Q100 166 114 156 L114 126 Z" fill="{t['skin_dark']}"/>
  <path d="M84 158 Q100 172 116 158" stroke="{t['trim']}" stroke-width="3" fill="none"/>
  <path d="M36 232 C50 196 72 166 98 160 L110 162 C90 178 72 204 62 232 Z" fill="{t['accent']}"/>
  <path d="M62 232 C72 204 90 178 110 162" stroke="{t['trim']}" stroke-width="2.4" fill="none" stroke-dasharray="4 3"/>
  <g class="sj-head">
    <circle cx="100" cy="40" r="15" fill="{t['hair']}"/>
    <circle cx="113" cy="31" r="3.2" fill="{t['trim']}"/><circle cx="118" cy="35" r="2.4" fill="#F9E7B0"/><circle cx="109" cy="27" r="2.4" fill="#F9E7B0"/>
    {_face_common(t)}
    <path d="M64 98 C60 60 80 50 100 50 C120 50 140 60 136 98 C132 76 120 64 104 62 C96 72 80 78 66 96 Z" fill="{t['hair']}"/>
    <path d="M79 86 Q86 80 93 84" stroke="{t['hair']}" stroke-width="2" fill="none" stroke-linecap="round"/>
    <path d="M107 84 Q114 80 121 86" stroke="{t['hair']}" stroke-width="2" fill="none" stroke-linecap="round"/>
    <path d="M80 94 L78 92 M120 94 L122 92" stroke="{t['hair']}" stroke-width="1.4" stroke-linecap="round"/>
    {_mouth(t, talking, 123)}
    <g class="sj-ear-l"><line x1="64" y1="108" x2="64" y2="115" stroke="{t['trim']}" stroke-width="1.4"/><circle cx="64" cy="119" r="4.2" fill="{t['trim']}"/></g>
    <g class="sj-ear-r"><line x1="136" y1="108" x2="136" y2="115" stroke="{t['trim']}" stroke-width="1.4"/><circle cx="136" cy="119" r="4.2" fill="{t['trim']}"/></g>
  </g>
</g>"""


def _waves(t):
    return f"""
<g class="sj-wave"><path d="M146 88 Q153 97 146 106" stroke="{t['accent']}" stroke-width="2.6" fill="none" stroke-linecap="round"/></g>
<g class="sj-wave" style="animation-delay:.3s"><path d="M153 82 Q164 97 153 112" stroke="{t['accent']}" stroke-width="2.6" fill="none" stroke-linecap="round"/></g>"""


def avatar_html(gender: str, name: str, talking: bool = False, status: str | None = None,
                include_css: bool = True) -> str:
    t = THEMES[gender]
    gid = f"sj-aura-{gender}"
    status = status or ("Explaining…" if talking else "Ready to teach")
    figure = _male(t, talking) if gender == "Male" else _female(t, talking)
    svg = f"""
<svg class="{'sj-talking' if talking else ''}" viewBox="0 0 200 232" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{name} avatar">
  <style>{SVG_CSS}</style>
  <defs><radialGradient id="{gid}"><stop offset="0%" stop-color="{t['aura']}" stop-opacity=".95"/>
    <stop offset="100%" stop-color="{t['aura']}" stop-opacity="0"/></radialGradient></defs>
  <circle class="sj-aura" cx="100" cy="104" r="96" fill="url(#{gid})"/>
  {_sparkles(t['trim'])}
  {figure}
  {_waves(t) if talking else ''}
  {_book(t)}
</svg>"""
    src = "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()
    return (CARD_CSS if include_css else "") + f"""
<div class="sj-card" style="background:{t['card']}">
  <img class="sj-svg" src="{src}" alt="{name}"/>
  <div class="sj-name">{name}</div>
  <div class="sj-pill {'talk' if talking else ''}">{status}</div>
</div>"""
