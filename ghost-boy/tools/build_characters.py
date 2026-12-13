#!/usr/bin/env python3
"""Generates the Ghost Boy option sheets (SVG) and lineup.html.

Run:  python3 -I tools/build_characters.py
Output: characters/*.svg, lineup.html

Every figure is built from named layers (<g id="...">): legs, shoes, torso, arms,
hood, head, hair, eyes, mouth, so parts can be pulled apart for animation later.
Ids are written as '@name' and prefixed per figure when the file is written.
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'characters')
INK = '#2b1d2f'
LILAC = '#c7b2ff'


# ---------- small helpers ----------
def P(d, fill, w=3.5, extra=''):
    return (f'<path d="{d}" fill="{fill}" stroke="{INK}" stroke-width="{w}" '
            f'stroke-linejoin="round" stroke-linecap="round" {extra}/>')


def E(cx, cy, rx, ry, fill, w=3.5, extra=''):
    return (f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{INK}" '
            f'stroke-width="{w}" {extra}/>')


def mirror(s):
    return f'<g transform="translate(400,0) scale(-1,1)">{s}</g>'


def lg(name, a, b, vertical=True):
    x2, y2 = (0, 1) if vertical else (1, 0)
    return (f'<linearGradient id="@{name}" x1="0" y1="0" x2="{x2}" y2="{y2}">'
            f'<stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>')


def rg(name, a, b, c=None, cx=.38, cy=.32, r=.8):
    mid = f'<stop offset=".55" stop-color="{b}"/>' if c else ''
    last = c if c else b
    return (f'<radialGradient id="@{name}" cx="{cx}" cy="{cy}" r="{r}">'
            f'<stop offset="0" stop-color="{a}"/>{mid}<stop offset="1" stop-color="{last}"/></radialGradient>')


def grain_defs():
    return ('<filter id="@grain" x="0" y="0" width="100%" height="100%">'
            '<feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="7"/>'
            '<feColorMatrix type="matrix" values="0 0 0 0 0.25  0 0 0 0 0.15  0 0 0 0 0.25  1.2 0 0 0 -0.5"/>'
            '</filter>')


# ---------- shared pieces ----------
def face(c, e, expr):
    """Face skin + features. e = dict of face geometry."""
    cx, fy = 200, e.get('fy', 205)
    rx, ry = e['frx'], e['fry']
    ex, erx, ery = e['edx'], e['erx'], e['ery']
    ey = fy + e.get('eoy', 0)
    my = fy + ry * 0.56
    s = []
    if e.get('ears'):
        for sx in (-1, 1):
            s.append(E(cx + sx * rx, fy + 10, 15, 21, 'url(#@skin)', 3))
    s.append(f'<g id="face">{E(cx, fy, rx, ry, "url(#@skin)", 3.5)}</g>')
    # nose + cheeks
    if e.get('nose', True):
        s.append(f'<path d="M{cx-5} {fy+ry*.27} Q{cx+1} {fy+ry*.4} {cx+8} {fy+ry*.29}" fill="none" '
                 f'stroke="{c["skin_shade"]}" stroke-width="3.5" stroke-linecap="round"/>')
    for sx in (-1, 1):
        s.append(f'<ellipse cx="{cx+sx*rx*.68}" cy="{fy+ry*.38}" rx="{e.get("cheek",21)}" ry="12" '
                 f'fill="#e66a78" opacity=".42"/>')
    # eyes
    eyes = []
    for sx in (-1, 1):
        x = cx + sx * ex
        tilt = e.get('tilt', 0) * sx
        if expr == 'laugh':
            eyes.append(f'<path d="M{x-erx*1.05} {ey+6} Q{x} {ey-erx*1.25} {x+erx*1.05} {ey+6}" fill="none" '
                        f'stroke="{INK}" stroke-width="5.5" stroke-linecap="round"/>')
        else:
            eyes.append(f'<ellipse cx="{x}" cy="{ey}" rx="{erx}" ry="{ery}" fill="#150d1c" '
                        f'transform="rotate({tilt} {x} {ey})"/>')
            eyes.append(f'<circle cx="{x+erx*.32}" cy="{ey-ery*.34}" r="{erx*.36}" fill="#fff"/>')
            eyes.append(f'<circle cx="{x-erx*.3}" cy="{ey+ery*.42}" r="{erx*.19}" fill="{LILAC}"/>')
            if e.get('lid'):  # tired half lid
                eyes.append(f'<path d="M{x-erx-1} {ey-ery*.15} Q{x} {ey-ery*.75} {x+erx+1} {ey-ery*.15}" '
                            f'fill="{c["skin_shade"]}" stroke="{INK}" stroke-width="2.5"/>')
        if e.get('brow', True):
            bw = e.get('brow_w', 6)
            lift = ery + 12 if expr != 'laugh' else erx + 14
            eyes.append(f'<path d="M{x-erx-5} {ey-lift+4} Q{x} {ey-lift-8} {x+erx+5} {ey-lift+2}" fill="none" '
                        f'stroke="{c["hair"]}" stroke-width="{bw}" stroke-linecap="round"/>')
    s.append(f'<g id="eyes">{"".join(eyes)}</g>')
    # mouth
    if e.get('mouth') == 'flat':
        m = (f'<path d="M{cx-20} {my+4} L{cx+20} {my+4}" stroke="{e.get("mouth_c", INK)}" '
             f'stroke-width="4.5" stroke-linecap="round"/>')
    elif expr == 'laugh':
        m = (f'<path d="M{cx-34} {my-8} Q{cx} {my+46} {cx+34} {my-8} Z" fill="#5a1a26" stroke="{INK}" stroke-width="3.5" '
             f'stroke-linejoin="round"/>'
             f'<path d="M{cx-30} {my-6} Q{cx} {my+8} {cx+30} {my-6} L{cx+26} {my+4} Q{cx} {my+15} {cx-26} {my+4}Z" fill="#fff"/>'
             f'<ellipse cx="{cx}" cy="{my+22}" rx="14" ry="8" fill="#d9677a"/>')
    elif e.get('mouth') == 'tired':
        m = (f'<path d="M{cx-18} {my+2} Q{cx} {my+13} {cx+20} {my}" fill="none" stroke="{INK}" '
             f'stroke-width="4" stroke-linecap="round"/>')
    else:
        m = (f'<path d="M{cx-22} {my} Q{cx} {my+17} {cx+22} {my}" fill="none" stroke="{INK}" '
             f'stroke-width="4.5" stroke-linecap="round"/>')
    s.append(f'<g id="mouth">{m}</g>')
    return ''.join(s)


def curl(fill='url(#@hair)'):
    """The signature swooping curl, upper left."""
    return (f'<g id="curl">{P("M112 104 C116 44 190 14 238 54 C214 52 196 64 190 88 C174 102 140 110 112 104 Z", fill, 3.5)}'
            f'<path d="M128 90 C140 58 176 42 206 52" fill="none" stroke="#fff" stroke-opacity=".28" '
            f'stroke-width="5" stroke-linecap="round"/></g>')


def strings():
    s = ''
    for x in (182, 218):
        s += (f'<path d="M{x} 352 L{x-2} 412" stroke="#f1e6cf" stroke-width="5" stroke-linecap="round"/>'
              f'<circle cx="{x-2}" cy="414" r="4.5" fill="#f1e6cf" stroke="{INK}" stroke-width="2"/>')
    return s


def shoe(a='#fbf8f4', accent='#d93b57', sole='#cfc7c0'):
    return (P('M124 636 Q122 610 150 608 L192 608 Q208 613 208 630 Q208 646 190 648 L134 648 Q124 648 124 636 Z', a, 3.5)
            + f'<path d="M138 624 Q166 616 198 626" fill="none" stroke="{accent}" stroke-width="8" stroke-linecap="round"/>'
            + f'<path d="M126 641 Q166 653 206 642" fill="none" stroke="{sole}" stroke-width="6" stroke-linecap="round"/>')


def arm(sleeve, cuff=True, skin='url(#@skin)', short=False, cuff_c=('#f6f0ea', '#d93b57')):
    s = P('M82 440 Q70 470 74 494 L110 494 Q112 462 112 430 Z', skin, 3.5)  # forearm
    if short:
        s += P('M106 342 Q70 366 70 424 L112 436 Q114 392 144 354 Z', sleeve, 3.5)
    else:
        s += P('M106 342 Q62 382 66 480 L114 492 Q116 410 146 356 Z', sleeve, 3.5)
        if cuff:
            s += (f'<g transform="translate(90,484) rotate(-8)"><rect x="-27" y="-14" width="54" height="30" rx="7" '
                  f'fill="{cuff_c[0]}" stroke="{INK}" stroke-width="3"/>'
                  f'<rect x="-27" y="-7" width="54" height="6" fill="{cuff_c[1]}"/>'
                  f'<rect x="-27" y="4" width="54" height="6" fill="{cuff_c[1]}"/></g>')
    s += E(90, 512, 23, 21, skin, 3.5)
    s += f'<ellipse cx="108" cy="506" rx="9" ry="12" fill="{skin}" stroke="{INK}" stroke-width="3"/>'
    return s


# ---------- Jay-Tee / Death-B body (locked outfit) ----------
def jt_body(c, num_fill='#ffffff'):
    legs = (
        '<g id="legs">'
        + P('M152 572 L184 572 L182 620 L154 620 Z', 'url(#@skin)', 3)
        + mirror(P('M152 572 L184 572 L182 620 L154 620 Z', 'url(#@skin)', 3))
        + P('M152 606 L184 606 L183 622 L153 622 Z', '#f6f1ea', 3)
        + mirror(P('M152 606 L184 606 L183 622 L153 622 Z', '#f6f1ea', 3))
        + P('M140 516 L202 516 L199 584 Q168 594 134 586 Q132 550 140 516 Z', 'url(#@shorts)', 3.5)
        + mirror(P('M140 516 L202 516 L199 584 Q168 594 134 586 Q132 550 140 516 Z', 'url(#@shorts)', 3.5))
        + '</g>')
    shoes = f'<g id="shoes">{shoe(c["shoe"], c["shoe_acc"])}{mirror(shoe(c["shoe"], c["shoe_acc"]))}</g>'
    torso = (
        '<g id="torso">'
        + P('M132 338 Q200 364 268 338 L276 530 Q200 550 124 530 Z', 'url(#@hoodie)', 3.5)
        + f'<text x="200" y="468" text-anchor="middle" font-family="Arial Black, Impact, DejaVu Sans, sans-serif" '
          f'font-weight="900" font-size="52" fill="{num_fill}" stroke="{INK}" stroke-width="1.5" '
          f'stroke-opacity=".5">21</text>'
        + strings()
        + P('M104 342 Q132 330 156 346 L170 538 Q140 546 114 534 Q92 440 104 342 Z', 'url(#@jacket)', 3.5)
        + mirror(P('M104 342 Q132 330 156 346 L170 538 Q140 546 114 534 Q92 440 104 342 Z', 'url(#@jacket)', 3.5))
        + ''.join(f'<circle cx="{x}" cy="{y}" r="4.5" fill="#e4ddd5" stroke="{INK}" stroke-width="2"/>'
                  for x, y in ((163, 410), (163, 478), (237, 410), (237, 478)))
        + '</g>')
    arms = (f'<g id="arms">{arm("url(#@jacket)")}{mirror(arm("url(#@jacket)"))}</g>')
    return legs, shoes, torso, arms


def jt_defs(c):
    return ''.join([
        rg('skin', c['skin_hi'], c['skin'], c['skin_shade']),
        lg('hair', c['hair_hi'], c['hair']),
        lg('hood', c['hood_hi'], c['hood']),
        lg('hoodie', c['hoodie_hi'], c['hoodie']),
        lg('jacket', c['jacket_hi'], c['jacket']),
        lg('shorts', c['shorts_hi'], c['shorts']),
        grain_defs()])


JT_COLORS = dict(skin='#8c5a3c', skin_hi='#b07a52', skin_shade='#6a3f29',
                 hair='#1d1420', hair_hi='#4a3550',
                 hood='#c93a58', hood_hi='#ee5c78', hoodie='#c8344f', hoodie_hi='#e5566f',
                 jacket='#1b2556', jacket_hi='#34479a', shorts='#17151f', shorts_hi='#34303f',
                 shoe='#fbf8f4', shoe_acc='#d93b57')


def hood_up(c, dark=False):
    inner = '#7a1731' if not dark else '#0b0810'
    return ('<g id="hood">'
            + P('M200 26 C304 26 348 110 342 200 C338 272 302 332 262 350 L138 350 C98 332 62 272 58 200 C52 110 96 26 200 26 Z',
                'url(#@hood)', 3.5)
            + f'<ellipse cx="200" cy="206" rx="116" ry="126" fill="{inner}"/>'
            + '</g>')


def hood_down(c):
    return ('<g id="hood">'
            + P('M122 338 Q200 322 278 338 Q294 360 268 372 Q200 382 132 372 Q106 360 122 338 Z', 'url(#@hood)', 3.5)
            + '</g>')


def hood_half(c):
    return ('<g id="hood">'
            + P('M82 196 Q66 80 200 62 Q334 80 318 196 Q336 300 304 352 L96 352 Q64 300 82 196 Z', 'url(#@hood)', 3.5)
            + '</g>')


def neck(c):
    return P('M176 312 L224 312 L226 350 Q200 364 174 350 Z', 'url(#@skin)', 3.5)


def hair_A():
    return ('<g id="hair">'
            + P('M104 196 C98 122 150 104 200 104 C256 104 304 126 298 196 C284 160 262 148 236 148 C214 168 170 154 150 152 C126 154 112 170 104 196 Z',
                'url(#@hair)', 3.5) + '</g>')


def hair_B():
    circles = [(128, 132, 34), (168, 104, 38), (214, 98, 38), (258, 110, 36), (284, 142, 28), (116, 168, 22)]
    s = '<g id="hair">'
    s += ''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#@hair)" stroke="{INK}" stroke-width="3.5"/>'
                 for x, y, r in circles)
    s += ''.join(f'<circle cx="{x}" cy="{y}" r="{r-2}" fill="url(#@hair)"/>' for x, y, r in circles)
    s += P('M112 178 Q132 142 170 146 Q204 160 236 146 Q276 140 292 176 Q276 150 236 160 Q204 176 170 160 Q136 156 112 178Z',
           'url(#@hair)', 0)
    s += '</g>'
    return s


def hair_C():
    return ('<g id="hair">'
            + P('M106 196 Q90 276 118 306 Q136 268 136 220 Z', 'url(#@hair)', 3.5)
            + mirror(P('M106 196 Q90 276 118 306 Q136 268 136 220 Z', 'url(#@hair)', 3.5))
            + P('M100 188 C94 100 160 82 212 90 C272 88 310 120 300 188 C282 152 252 134 224 142 C200 162 152 140 128 152 C108 160 102 176 100 188 Z',
                'url(#@hair)', 3.5)
            + '</g>')


def jt_head(c, opt, expr):
    e = dict(frx=104, fry=110, edx=48, erx=18, ery=25, brow=True, ears=False)
    if opt == 'B':
        e.update(frx=96, fry=108, edx=46, erx=14, ery=21, ears=True)
    if opt == 'C':
        e.update(frx=92, fry=108, edx=44, erx=13, ery=22, ears=True, tilt=5)
    parts = ''
    if opt == 'A':
        parts += hood_up(c) + neck(c) + face(c, e, expr) + hair_A() + curl()
    elif opt == 'B':
        parts += hood_down(c) + neck(c) + face(c, e, expr) + hair_B() + curl()
    else:
        parts += hood_half(c) + neck(c) + face(c, e, expr) + hair_C() + curl()
    return f'<g id="head">{parts}</g>'


# ---------- Rachel ----------
RC = {
    'A': dict(skin='#b57a55', skin_hi='#d09872', skin_shade='#8d5a3b', hair='#24161c', hair_hi='#54353f',
              accent='#f2b632', top='#efe3cd', top_hi='#fbf3e3', bottom='#456fa3', bottom_hi='#6c96c9',
              shoe='#fbf8f4', shoe_acc='#f2b632'),
    'B': dict(skin='#a9704b', skin_hi='#c68c64', skin_shade='#80512f', hair='#2a1a1f', hair_hi='#5a3a44',
              accent='#1fa8a0', top='#8a2c45', top_hi='#b24560', bottom='#5f86b6', bottom_hi='#86a9d4',
              shoe='#fbf8f4', shoe_acc='#1fa8a0'),
    'C': dict(skin='#bb8059', skin_hi='#d69e78', skin_shade='#925d3d', hair='#2b1b1a', hair_hi='#5b3b39',
              accent='#f2b632', top='#f4efe8', top_hi='#ffffff', bottom='#6b2f5c', bottom_hi='#8f4f7e',
              jacket='#5a86bb', jacket_hi='#8cb2dd', shoe='#7a4a2e', shoe_acc='#4f2f1b'),
}


def rc_defs(c, opt):
    d = [rg('skin', c['skin_hi'], c['skin'], c['skin_shade']),
         lg('hair', c['hair_hi'], c['hair']),
         lg('top', c['top_hi'], c['top']),
         lg('bottom', c['bottom_hi'], c['bottom']),
         lg('accent', '#ffd870' if opt != 'B' else '#4fd2c8', c['accent']),
         grain_defs()]
    if opt == 'C':
        d.append(lg('jacket', c['jacket_hi'], c['jacket']))
    return ''.join(d)


def rc_body(c, opt):
    sun = ''
    if opt == 'A':
        legs = ('<g id="legs">' + P('M140 520 L202 520 L199 616 L152 618 Q138 570 140 520 Z', 'url(#@bottom)', 3.5)
                + mirror(P('M140 520 L202 520 L199 616 L152 618 Q138 570 140 520 Z', 'url(#@bottom)', 3.5)) + '</g>')
        torso = ('<g id="torso">' + P('M134 338 Q200 362 266 338 L276 530 Q200 548 124 530 Z', 'url(#@top)', 3.5)
                 + ''.join(f'<path d="M{150+i*3} {400+i*22} Q200 {412+i*22} {250-i*3} {400+i*22}" fill="none" '
                           f'stroke="#d8c8a8" stroke-width="2.5" opacity=".7"/>' for i in range(5))
                 + P('M134 334 Q200 376 266 334 L270 368 Q200 408 130 368 Z', 'url(#@accent)', 3.5)
                 + P('M232 372 L268 384 L262 488 L228 480 Z', 'url(#@accent)', 3.5)
                 + '<path d="M240 392 L258 398 M238 420 L256 426 M236 448 L254 454" stroke="#c9901a" stroke-width="3" '
                   'stroke-linecap="round"/></g>')
        arms = f'<g id="arms">{arm("url(#@top)", cuff_c=("#efe3cd", "#d8c8a8"))}{mirror(arm("url(#@top)", cuff_c=("#efe3cd", "#d8c8a8")))}</g>'
    elif opt == 'B':
        legs = ('<g id="legs">' + P('M152 572 L184 572 L182 620 L154 620 Z', 'url(#@skin)', 3)
                + mirror(P('M152 572 L184 572 L182 620 L154 620 Z', 'url(#@skin)', 3))
                + P('M152 596 L184 596 L183 624 L153 624 Z', '#f6f1ea', 3)
                + mirror(P('M152 596 L184 596 L183 624 L153 624 Z', '#f6f1ea', 3))
                + P('M140 520 L202 520 L200 584 Q168 594 136 586 Q132 550 140 520 Z', 'url(#@bottom)', 3.5)
                + mirror(P('M140 520 L202 520 L200 584 Q168 594 136 586 Q132 550 140 520 Z', 'url(#@bottom)', 3.5)) + '</g>')
        torso = ('<g id="torso">' + P('M130 338 Q200 366 270 338 L282 536 Q200 556 118 536 Z', 'url(#@top)', 3.5)
                 + '<polygon points="200,418 207,436 226,437 211,449 216,468 200,457 184,468 189,449 174,437 193,436" '
                   'fill="#f1d27a" stroke="#2b1d2f" stroke-width="2.5" stroke-linejoin="round"/></g>')
        arms = f'<g id="arms">{arm("url(#@top)", short=True)}{mirror(arm("url(#@top)", short=True))}</g>'
    else:
        legs = ('<g id="legs">' + P('M152 586 L184 586 L182 622 L154 622 Z', 'url(#@skin)', 3)
                + mirror(P('M152 586 L184 586 L182 622 L154 622 Z', 'url(#@skin)', 3))
                + P('M130 508 L270 508 L300 596 Q200 618 100 596 Z', 'url(#@bottom)', 3.5) + '</g>')
        torso = ('<g id="torso">' + P('M134 338 Q200 362 266 338 L276 530 Q200 548 124 530 Z', 'url(#@top)', 3.5)
                 + P('M104 342 Q132 330 156 346 L170 530 Q140 538 114 526 Q92 440 104 342 Z', 'url(#@jacket)', 3.5)
                 + mirror(P('M104 342 Q132 330 156 346 L170 530 Q140 538 114 526 Q92 440 104 342 Z', 'url(#@jacket)', 3.5))
                 + '<g transform="translate(132,430)">'
                   '<circle r="18" fill="url(#@accent)" stroke="#2b1d2f" stroke-width="2.5"/>'
                 + ''.join(f'<path d="M0 -25 L0 -21" stroke="#c9901a" stroke-width="3.5" stroke-linecap="round" '
                           f'transform="rotate({a})"/>' for a in range(0, 360, 45))
                 + '</g></g>')
        arms = f'<g id="arms">{arm("url(#@jacket)", cuff=False)}{mirror(arm("url(#@jacket)", cuff=False))}</g>'
        sun = ''
    shoes = f'<g id="shoes">{shoe(c["shoe"], c["shoe_acc"])}{mirror(shoe(c["shoe"], c["shoe_acc"]))}</g>'
    return legs, shoes, torso, arms


def rc_head(c, opt, expr):
    e = dict(frx=98, fry=106, edx=46, erx=17, ery=24, brow=True, brow_w=4.5, ears=True, cheek=20)
    lash = ''
    parts = ''
    if opt == 'A':
        back = (f'<g id="hair-back">{E(200, 78, 62, 56, "url(#@hair)", 3.5)}</g>')
        hair = ('<g id="hair">' + P('M104 196 C98 118 150 100 200 100 C256 100 304 122 298 196 C286 158 262 142 238 146 '
                                    'C214 160 176 150 156 148 C128 150 114 168 104 196 Z', 'url(#@hair)', 3.5)
                + P('M136 70 C150 40 200 30 240 48 C214 48 198 58 192 76 C176 90 150 88 136 70Z', 'url(#@hair)', 0) + '</g>')
        parts = back + neck(c) + face(c, e, expr) + hair
    elif opt == 'B':
        back = ('<g id="hair-back">' + P('M96 150 Q60 300 104 372 Q150 340 150 230 Z', 'url(#@hair)', 3.5)
                + mirror(P('M96 150 Q60 300 104 372 Q150 340 150 230 Z', 'url(#@hair)', 3.5))
                + P('M100 170 C96 80 160 60 200 62 C250 60 306 84 300 170 L100 170Z', 'url(#@hair)', 3.5) + '</g>')
        hair = ('<g id="hair">' + P('M102 188 C100 112 156 98 200 100 C246 98 300 114 298 188 '
                                    'C280 140 238 134 200 150 C162 134 122 140 102 188Z', 'url(#@hair)', 3.5)
                + P('M98 140 Q200 60 302 140 L300 168 Q200 96 100 168 Z', 'url(#@accent)', 3.5)
                + ''.join(f'<circle cx="{x}" cy="{y}" r="16" fill="none" stroke="#e9b94f" stroke-width="4"/>'
                          for x, y in ((100, 250), (300, 250))) + '</g>')
        parts = back + neck(c) + face(c, e, expr) + hair
    else:
        circles = [(112, 150, 40), (150, 106, 44), (204, 94, 46), (256, 106, 44), (292, 150, 40), (100, 206, 30), (300, 206, 30)]
        back = ('<g id="hair-back">' + ''.join(
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#@hair)" stroke="{INK}" stroke-width="3.5"/>'
            for x, y, r in circles) + ''.join(
            f'<circle cx="{x}" cy="{y}" r="{r-2}" fill="url(#@hair)"/>' for x, y, r in circles) + '</g>')
        hair = ('<g id="hair">' + P('M104 192 C100 126 152 110 200 112 C250 110 300 128 296 192 C280 154 246 142 220 150 '
                                    'C196 164 150 148 128 156 C112 162 106 178 104 192Z', 'url(#@hair)', 3.5) + '</g>')
        parts = back + neck(c) + face(c, e, expr) + hair
    return f'<g id="head">{parts}</g>'


# ---------- Death ----------
def death_a_defs():
    return ''.join([
        lg('coat', '#2a2a3e', '#0b0a12'),
        lg('hoodD', '#34304f', '#12101c'),
        rg('void', '#241c38', '#0b0912', '#030206', cx=.5, cy=.45, r=.7),
        rg('aura', '#b79cff', '#7a5fd0', '#2a1a5000', cx=.5, cy=.45, r=.75),
        grain_defs()])


def death_a_figure():
    aura = ('<ellipse cx="200" cy="230" rx="186" ry="450" fill="url(#@aura)" opacity=".34"/>')
    coat = ('<g id="torso">'
            + P('M120 112 Q200 86 280 112 Q298 300 334 640 Q200 672 66 640 Q102 300 120 112 Z', 'url(#@coat)', 3.5)
            + '<path d="M278 118 Q296 300 332 636" fill="none" stroke="#b79cff" stroke-opacity=".55" stroke-width="3.5"/>'
            + '<path d="M200 128 L200 650" stroke="#1a1828" stroke-width="3" opacity=".7"/>'
            + '</g>')
    sleeves = ('<g id="arms">'
               + P('M122 114 Q64 220 74 380 Q100 402 134 384 Q134 250 156 144Z', 'url(#@coat)', 3.5)
               + mirror(P('M122 114 Q64 220 74 380 Q100 402 134 384 Q134 250 156 144Z', 'url(#@coat)', 3.5))
               + '</g>')
    hood = ('<g id="hood">'
            + P('M200 -190 C294 -190 334 -92 324 4 C318 64 292 114 262 128 L138 128 C108 114 82 64 76 4 C66 -92 106 -190 200 -190 Z',
                'url(#@hoodD)', 3.5)
            + '<path d="M300 -120 C326 -70 326 -10 306 56" fill="none" stroke="#b79cff" stroke-opacity=".6" stroke-width="3.5"/>'
            + '<ellipse cx="200" cy="-18" rx="86" ry="108" fill="url(#@void)" stroke="#3b2f66" stroke-width="2.5"/>'
            + '</g>')
    shadow = '<ellipse cx="200" cy="650" rx="150" ry="16" fill="#000" opacity=".35"/>'
    return shadow + aura + coat + sleeves + f'<g id="head">{hood}</g>'


def death_b_head(c):
    e = dict(frx=104, fry=110, edx=48, erx=18, ery=25, brow=False, mouth='flat', mouth_c='#4a3d6a', nose=False,
             cheek=0)
    # face drawn on near-black skin; eyes get a faint rim so they read
    f = face(c, e, 'smile').replace('fill="#150d1c"', 'fill="#000" stroke="#3d3260" stroke-width="2"')
    f = f.replace('opacity=".42"', 'opacity="0"')
    rim = ('<path d="M300 170 Q312 230 280 292" fill="none" stroke="#b79cff" stroke-opacity=".55" stroke-width="4" '
           'stroke-linecap="round"/>')
    return f'<g id="head">{hood_up(c, dark=True)}{neck(c)}{f}{rim}{hair_A()}{curl()}</g>'


DB_COLORS = dict(skin='#1c1426', skin_hi='#322744', skin_shade='#0e0914',
                 hair='#0c0810', hair_hi='#2c2240',
                 hood='#3d2038', hood_hi='#5d3256', hoodie='#4a2a3a', hoodie_hi='#6a4256',
                 jacket='#141428', jacket_hi='#262648', shorts='#0e0d14', shorts_hi='#222030',
                 shoe='#6f6a78', shoe_acc='#4a2a3a')

DC = dict(skin='#d6b79c', skin_hi='#ead2bb', skin_shade='#a98368', hair='#8e8e98', hair_hi='#c5c5cc')


def death_c_defs():
    return ''.join([
        rg('skin', DC['skin_hi'], DC['skin'], DC['skin_shade']),
        lg('hair', DC['hair_hi'], DC['hair']),
        lg('coat', '#4c566e', '#252b3d'),
        lg('scarf', '#ece3d0', '#c8bea8'),
        lg('trou', '#2c2f3a', '#16171e'),
        grain_defs()])


def death_c_figure():
    # taller, slimmer, ordinary man in a long coat, bareheaded, tired and kind
    e = dict(frx=82, fry=92, edx=36, erx=11, ery=13, brow=True, brow_w=5, ears=True, fy=70, lid=True,
             mouth='tired', cheek=14)
    e['eoy'] = 4
    legs = ('<g id="legs">' + P('M156 540 L196 540 L194 628 L158 628 Z', 'url(#@trou)', 3.5)
            + mirror(P('M156 540 L196 540 L194 628 L158 628 Z', 'url(#@trou)', 3.5)) + '</g>')
    shoes = ('<g id="shoes">' + P('M142 618 Q140 606 156 604 L196 604 Q204 618 202 634 L148 634 Q140 632 142 618Z', '#1b1b22', 3.5)
             + mirror(P('M142 618 Q140 606 156 604 L196 604 Q204 618 202 634 L148 634 Q140 632 142 618Z', '#1b1b22', 3.5)) + '</g>')
    coat = ('<g id="torso">'
            + P('M122 168 Q200 148 278 168 Q290 330 308 600 Q200 622 92 600 Q110 330 122 168 Z', 'url(#@coat)', 3.5)
            + '<path d="M200 170 L200 612" stroke="#1d2230" stroke-width="3"/>'
            + ''.join(f'<circle cx="{x}" cy="{y}" r="5" fill="#9aa3b8" stroke="{INK}" stroke-width="2"/>'
                      for x, y in ((186, 330), (186, 410), (186, 490)))
            + P('M120 168 Q200 214 280 168 L272 206 Q200 252 128 206 Z', 'url(#@scarf)', 3.5)
            + '</g>')
    arms = ('<g id="arms">'
            + P('M126 170 Q86 260 92 400 L128 408 Q132 290 156 190Z', 'url(#@coat)', 3.5)
            + E(110, 418, 17, 18, 'url(#@skin)', 3.5)
            + mirror(P('M126 170 Q86 260 92 400 L128 408 Q132 290 156 190Z', 'url(#@coat)', 3.5))
            + mirror(E(110, 418, 17, 18, 'url(#@skin)', 3.5)) + '</g>')
    hair_s = ('<g id="hair">'
              + P('M126 80 Q112 150 130 170 Q140 120 142 78Z', 'url(#@hair)', 3)
              + mirror(P('M126 80 Q112 150 130 170 Q140 120 142 78Z', 'url(#@hair)', 3))
              + P('M122 56 Q200 -14 278 56 Q246 10 200 8 Q154 10 122 56Z', 'url(#@hair)', 3) + '</g>')
    stub = ''.join(f'<circle cx="{200+dx}" cy="{150+dy}" r="1.6" fill="#7a6552" opacity=".7"/>'
                   for dx in range(-36, 40, 9) for dy in range(0, 24, 8) if abs(dx) + dy * 1.2 < 48)
    neck_ = P('M178 150 L222 150 L224 176 Q200 190 176 176 Z', 'url(#@skin)', 3.5)
    head = f'<g id="head">{neck_}{face(DC | dict(skin_shade=DC["skin_shade"]), e, "smile")}{stub}{hair_s}</g>'
    shadow = '<ellipse cx="200" cy="636" rx="120" ry="12" fill="#000" opacity=".3"/>'
    return shadow + legs + shoes + coat + arms + head


# ---------- figures ----------
def bighead(h):
    return ('<g id="head-scale" transform="translate(200,336) scale(1.28) translate(-200,-336)">' + h + '</g>')


def figure(char, opt, expr='smile'):
    """returns (defs, figure_group_string, fig_top, fig_bottom)"""
    if char == 'jt':
        c = JT_COLORS
        legs, shoes, torso, arms = jt_body(c)
        body = legs + shoes + torso + arms
        head = bighead(jt_head(c, opt, expr))
        return jt_defs(c), body + head, -85, 650
    if char == 'rc':
        c = RC[opt]
        legs, shoes, torso, arms = rc_body(c, opt)
        return rc_defs(c, opt), legs + shoes + torso + arms + bighead(rc_head(c, opt, expr)), -85, 650
    if char == 'dt':
        if opt == 'A':
            return death_a_defs(), death_a_figure(), -192, 660
        if opt == 'B':
            c = DB_COLORS
            legs, shoes, torso, arms = jt_body(c, num_fill='#8d8798')
            return jt_defs(c), legs + shoes + torso + arms + bighead(death_b_head(c)), -85, 650
        return death_c_defs(), death_c_figure(), -18, 650
    raise ValueError


def pfx_replace(s, p):
    return s.replace('@', p)


# ---------- sheet ----------
OPTIONS = {
    ('jt', 'A'): dict(
        title='JAY-TEE  ·  Option A  ·  "Round & Closest"',
        pitch='Ghost Boy\'s face with a living skin tone. Same round head, big dark eyes with the lilac glint, hood up, black curl swooping out front.',
        notes=['Most direct "same person" read next to Ghost Boy.',
               'Transformation = skin drains to white, hair + hood stay.',
               'Locked outfit: navy varsity, striped cuffs, red #21, shorts, sneakers.',
               'Weakest point: face is a little too close to the ghost design.'],
        palette=[('Skin', '#8c5a3c'), ('Hair', '#1d1420'), ('Hood', '#c93a58'), ('Jacket', '#1b2556'), ('Hoodie', '#c8344f'), ('Glint', LILAC)],
        faces=('A', 'smile', 'laugh')),
    ('jt', 'B'): dict(
        title='JAY-TEE  ·  Option B  ·  "Hood Down, Older Teen"',
        pitch='A slightly narrower, older-reading face with the hood down so his natural curly hair shows. The curl is part of his hair.',
        notes=['Reads about 16 to 17. Best for head turns and hair motion.',
               'Hood falls back, so "pulling the hood up" can be the curse beat.',
               'Same locked outfit and palette.',
               'Weakest point: less obviously the ghost in silhouette.'],
        palette=[('Skin', '#8c5a3c'), ('Hair', '#1d1420'), ('Hood', '#c93a58'), ('Jacket', '#1b2556'), ('Hoodie', '#c8344f'), ('Glint', LILAC)],
        faces=('B', 'smile', 'laugh')),
    ('jt', 'C'): dict(
        title='JAY-TEE  ·  Option C  ·  "Half Hood, Soft Fringe"',
        pitch='Hood pushed back on the head, longer curls with a fringe, softer eyes with a gentle tilt. Quieter and shyer.',
        notes=['Most shy, most "ordinary kid" of the three.',
               'Hood half up gives a halfway state before the full ghost hood.',
               'Longer hair is the most work to animate.',
               'Weakest point: the curl competes with the fringe.'],
        palette=[('Skin', '#8c5a3c'), ('Hair', '#1d1420'), ('Hood', '#c93a58'), ('Jacket', '#1b2556'), ('Hoodie', '#c8344f'), ('Glint', LILAC)],
        faces=('C', 'smile', 'laugh')),
    ('rc', 'A'): dict(
        title='RACHEL  ·  Option A  ·  "Sunshine Scarf"',
        pitch='Puff bun, cream knit, jeans. Signature item: a mustard-yellow scarf with a long tail that can drift through the ghost episodes.',
        notes=['Signature motif: yellow scarf, easy to spot at phone size.',
               'Yellow sits opposite the navy and red of Jay-Tee.',
               'The scarf tail is a free animation element (wind, ghost trail).',
               'Weakest point: scarf hides the neckline in close-ups.'],
        palette=[('Skin', '#b57a55'), ('Hair', '#24161c'), ('Scarf', '#f2b632'), ('Knit', '#efe3cd'), ('Jeans', '#456fa3'), ('Glint', LILAC)],
        faces=('A', 'smile', 'laugh')),
    ('rc', 'B'): dict(
        title='RACHEL  ·  Option B  ·  "Teal Wrap"',
        pitch='Long wavy hair with a teal head wrap, gold hoops, maroon tee and denim shorts. Signature item: the teal head wrap.',
        notes=['Teal is a cool counter-colour to Jay-Tee\'s red.',
               'Most grown-up and confident of the three.',
               'Head wrap can be tied to the ghost-episode motif.',
               'Weakest point: long hair adds animation work.'],
        palette=[('Skin', '#a9704b'), ('Hair', '#2a1a1f'), ('Wrap', '#1fa8a0'), ('Tee', '#8a2c45'), ('Denim', '#5f86b6'), ('Glint', LILAC)],
        faces=('B', 'smile', 'laugh')),
    ('rc', 'C'): dict(
        title='RACHEL  ·  Option C  ·  "Sun Patch"',
        pitch='Curls, denim jacket with a yellow sun patch, white tee, plum skirt and boots. Signature item: the sun patch.',
        notes=['The sun patch can reappear as a small icon in later scenes.',
               'Most "travel and adventure" look, fits the Gondwana trip.',
               'Skirt gives a different silhouette from Jay-Tee.',
               'Weakest point: patch is small at phone size.'],
        palette=[('Skin', '#bb8059'), ('Hair', '#2b1b1a'), ('Jacket', '#5a86bb'), ('Sun', '#f2b632'), ('Skirt', '#6b2f5c'), ('Glint', LILAC)],
        faces=('C', 'smile', 'laugh')),
    ('dt', 'A'): dict(
        title='DEATH  ·  Option A  ·  "Hooded Silhouette" (default)',
        pitch='Tall, faceless figure in a long hooded coat with a soft lilac glow. The rounded hood echoes Ghost Boy\'s hood. Not horror.',
        notes=['Safest for platforms: no face, no body detail.',
               'Hood echo links Death and Ghost Boy visually.',
               'Lilac rim light reuses the ghost\'s glint colour.',
               'Weakest point: very little acting, all done by pose and light.'],
        palette=[('Coat', '#20202e'), ('Hood', '#34304f'), ('Void', '#0b0912'), ('Glow', '#b79cff'), ('Rim', '#3b2f66')],
        faces=None),
    ('dt', 'B'): dict(
        title='DEATH  ·  Option B  ·  "Dark Mirror"',
        pitch='Ghost Boy\'s round face and hood language, drawn near-black with no smile and a faint lilac rim light. Not horror: still, not cruel.',
        notes=['Strongest visual link: Death looks like what he becomes.',
               'Flat mouth reads as calm and neutral, not menacing.',
               'Needs care so it does not look like a "evil Ghost Boy".',
               'Weakest point: dark on dark is hard to read on small screens.'],
        palette=[('Face', '#1c1426'), ('Hood', '#3d2038'), ('Jacket', '#141428'), ('Hoodie', '#4a2a3a'), ('Rim', '#b79cff')],
        faces=None),
    ('dt', 'C'): dict(
        title='DEATH  ·  Option C  ·  "Tired & Kind"',
        pitch='An ordinary tired man in a long coat and cream scarf, soft grey hair, gentle half-lidded eyes. Kind, not frightening.',
        notes=['Gentlest option; the scene carries the weight, not the design.',
               'Warm scarf ties to Rachel\'s scarf motif if you pick Option A.',
               'Easiest to act with: eyes, brows and mouth can all move.',
               'Weakest point: risks reading as a person, not Death, without light cues.'],
        palette=[('Coat', '#4c566e'), ('Scarf', '#ece3d0'), ('Skin', '#d6b79c'), ('Hair', '#8e8e98'), ('Trousers', '#2c2f3a')],
        faces=None),
}

SHEET_W, SHEET_H = 1000, 1380
CHAR_NAME = {'jt': 'jay-tee', 'rc': 'rachel', 'dt': 'death'}


def sheet(char, opt):
    meta = OPTIONS[(char, opt)]
    p = f'{char}{opt}_'
    defs, fig, top, bot = figure(char, opt)
    height = bot - top
    scale = min(930 / height, 1.5)
    fx = 40 + (500 - 400 * scale) / 2
    fy = 1050 - bot * scale
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
             f'viewBox="0 0 {SHEET_W} {SHEET_H}" width="{SHEET_W}" height="{SHEET_H}" font-family="Trebuchet MS, Verdana, DejaVu Sans, sans-serif">',
             f'<defs>{defs}<g id="@fig">{fig}</g>'
             f'<linearGradient id="@bgg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f7efe4"/><stop offset="1" stop-color="#eadccb"/></linearGradient>'
             f'<linearGradient id="@night" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#101a3a"/><stop offset="1" stop-color="#1c2a52"/></linearGradient>'
             f'<linearGradient id="@cone" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff4c9" stop-opacity=".85"/><stop offset="1" stop-color="#fff4c9" stop-opacity=".08"/></linearGradient>'
             f'</defs>',
             f'<rect width="{SHEET_W}" height="{SHEET_H}" fill="url(#@bgg)"/>',
             f'<text x="30" y="48" font-size="27" font-weight="700" fill="{INK}">{esc(meta["title"])}</text>',
             f'<text x="30" y="76" font-size="15" fill="#5a4658">{esc(meta["pitch"])}</text>',
             # main panel
             f'<rect x="30" y="96" width="520" height="980" rx="22" fill="#fffaf2" stroke="{INK}" stroke-width="2" opacity=".95"/>',
             f'<ellipse cx="290" cy="1056" rx="190" ry="14" fill="#000" opacity=".12"/>',
             f'<g transform="translate({fx:.1f},{fy:.1f}) scale({scale:.3f})"><use href="#@fig"/></g>',
             f'<text x="46" y="122" font-size="14" fill="#7a6577">FRONT  ·  layered SVG (legs, torso, arms, hood, head...)</text>']
    # head close-up panel
    parts.append(f'<rect x="570" y="96" width="400" height="360" rx="22" fill="#fffaf2" stroke="{INK}" stroke-width="2"/>')
    parts.append(f'<text x="586" y="122" font-size="14" fill="#7a6577">HEAD CLOSE-UP</text>')
    if meta['faces']:
        o, e1, e2 = meta['faces']
        for i, ex in enumerate((e1, e2)):
            d2, f2, _, _ = figure(char, opt, ex)
            # head group only: extract by wrapping figure and clipping to the head crop
            parts.append(f'<svg x="{580+i*196}" y="132" width="192" height="300" viewBox="10 -80 380 440">'
                         f'<g clip-path="none"><g>{pfx_head(f2, p)}</g></g></svg>')
            parts.append(f'<text x="{676+i*196}" y="446" font-size="13" text-anchor="middle" fill="#7a6577">{ex}</text>')
    else:
        crop = {'A': '70 -200 260 340', 'B': '10 -80 380 440', 'C': '100 -30 200 230'}[opt]
        parts.append(f'<svg x="600" y="130" width="340" height="310" viewBox="{crop}" preserveAspectRatio="xMidYMid meet">'
                     f'<use href="#@fig"/></svg>')
    # panel 2: service station (death) or notes
    parts.append(f'<rect x="570" y="474" width="400" height="300" rx="22" fill="#fffaf2" stroke="{INK}" stroke-width="2"/>')
    if char == 'dt':
        parts.append('<text x="586" y="500" font-size="14" fill="#7a6577">SERVICE STATION, NIGHT (lighting test)</text>')
        sc = 190 / height
        parts.append(
            '<svg x="580" y="512" width="380" height="250" viewBox="0 0 380 250">'
            '<rect width="380" height="250" rx="12" fill="url(#@night)"/>'
            '<rect x="0" y="0" width="380" height="30" fill="#d8dde8"/><rect x="20" y="26" width="340" height="8" fill="#fff8d6"/>'
            '<polygon points="30,34 350,34 372,222 8,222" fill="url(#@cone)"/>'
            '<rect x="0" y="222" width="380" height="28" fill="#161c30"/>'
            '<rect x="22" y="120" width="34" height="102" rx="4" fill="#394468"/><rect x="28" y="132" width="22" height="26" fill="#8fd0ff" opacity=".7"/>'
            f'<ellipse cx="260" cy="224" rx="60" ry="8" fill="#000" opacity=".35"/>'
            f'<g transform="translate({260-200*sc:.1f},{226-bot*sc:.1f}) scale({sc:.3f})"><use href="#@fig"/></g>'
            '</svg>')
    else:
        parts.append('<text x="586" y="500" font-size="14" fill="#7a6577">SIZE TEST AT PHONE WIDTH</text>')
        for (cxm, h) in ((630, 90), (750, 150), (880, 225)):
            sc = h / height
            parts.append(f'<g transform="translate({cxm-200*sc:.1f},{745-bot*sc:.1f}) scale({sc:.3f})"><use href="#@fig"/></g>')
        parts.append('<text x="586" y="762" font-size="12" fill="#7a6577">60 px · 100 px · 150 px tall</text>')
    # notes
    parts.append(f'<rect x="570" y="794" width="400" height="282" rx="22" fill="#fffaf2" stroke="{INK}" stroke-width="2"/>')
    parts.append('<text x="586" y="820" font-size="14" fill="#7a6577">NOTES</text>')
    y = 850
    for n in meta['notes']:
        words = n
        lines = wrap(words, 46)
        for li, ln in enumerate(lines):
            parts.append(f'<text x="{600 if li==0 else 614}" y="{y}" font-size="15" fill="{INK}">{"•  " if li==0 else ""}{esc(ln)}</text>')
            y += 22
        y += 10
    # palette
    parts.append(f'<rect x="30" y="1096" width="940" height="250" rx="22" fill="#fffaf2" stroke="{INK}" stroke-width="2"/>')
    parts.append('<text x="46" y="1124" font-size="14" fill="#7a6577">PALETTE</text>')
    for i, (nm, col) in enumerate(meta['palette']):
        x = 50 + i * 150
        parts.append(f'<rect x="{x}" y="1140" width="130" height="84" rx="14" fill="{col}" stroke="{INK}" stroke-width="2.5"/>')
        parts.append(f'<text x="{x+65}" y="1246" font-size="14" text-anchor="middle" fill="{INK}">{nm}</text>')
        parts.append(f'<text x="{x+65}" y="1264" font-size="12" text-anchor="middle" fill="#7a6577">{col}</text>')
    parts.append('<text x="46" y="1300" font-size="12" fill="#7a6577">Code-drawn option sheet: flat vector, soft gradients, grain overlay. Flatter than the painted art.</text>')
    parts.append('<text x="46" y="1318" font-size="12" fill="#7a6577">A painted version follows once an option is picked.</text>')
    parts.append(f'<text x="46" y="1336" font-size="12" fill="#7a6577">This sheet is an OPTION, not approved art. Ghost Boy locked reference: refs/.</text>')
    # grain overlay on whole sheet
    parts.append(f'<rect width="{SHEET_W}" height="{SHEET_H}" filter="url(#@grain)" opacity=".5" pointer-events="none"/>')
    parts.append('</svg>')
    svg = pfx_replace('\n'.join(parts), p)
    return svg


def pfx_head(fig_group, p):
    """Return the figure with only the head layer visible: draw everything, but crop via viewBox."""
    return pfx_replace(fig_group, p)


def esc(t):
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')


def wrap(t, n):
    words, lines, cur = t.split(), [], ''
    for w in words:
        if len(cur) + len(w) + 1 > n:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + ' ' + w).strip()
    if cur:
        lines.append(cur)
    return lines


def lineup_html():
    rows = []
    order = [('jt', 'A'), ('jt', 'B'), ('jt', 'C'), ('rc', 'A'), ('rc', 'B'), ('rc', 'C'), ('dt', 'A'), ('dt', 'B'), ('dt', 'C')]
    figs = []
    for char, opt in order:
        defs, fig, top, bot = figure(char, opt)
        p = f'{char}{opt}_'
        svg = (f'<svg viewBox="0 -215 400 880" height="430" xmlns="http://www.w3.org/2000/svg">'
               f'<defs>{defs}</defs>{fig}</svg>')
        label = OPTIONS[(char, opt)]['title'].split('·')
        figs.append(f'<figure><div class="fig">{pfx_replace(svg, p)}</div><figcaption><b>{esc(label[0].strip())}</b><br>'
                    f'{esc(label[1].strip())}<br><span>{esc(label[2].strip().strip(chr(34)))}</span></figcaption></figure>')
    html = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Ghost Boy: character lineup (options)</title>
<style>
body{{margin:0;background:#2b2433;color:#f4ece4;font-family:Trebuchet MS,Verdana,DejaVu Sans,sans-serif}}
header{{padding:24px 32px}} h1{{margin:0 0 6px;font-size:26px}} p{{margin:4px 0;color:#cdbfd0;max-width:900px;line-height:1.45}}
.strip{{display:flex;gap:18px;align-items:flex-end;overflow-x:auto;padding:24px 32px 36px;background:linear-gradient(#3a3046,#2b2433)}}
figure{{margin:0;flex:0 0 auto;text-align:center}} .fig{{background:radial-gradient(ellipse at 50% 85%,#4a3d5c,#31283d 70%);border-radius:18px;padding:8px 10px 0}}
figcaption{{margin-top:8px;font-size:13px;line-height:1.35;color:#e8dcea}} figcaption span{{color:#b9a9bd}}
.ref img{{height:400px;border-radius:14px;background:#fff}}
footer{{padding:18px 32px 40px;color:#b9a9bd;font-size:13px;max-width:900px;line-height:1.5}}
</style></head><body>
<header><h1>Ghost Boy: character options lineup</h1>
<p>All options at the same scale (Jay-Tee and Rachel are chibi-proportioned like Ghost Boy; Death A and C are taller). Ghost Boy's locked design is first for comparison.</p>
<p><b>Nothing here is approved.</b> Pick one option per character and I will build the full sheet (front, 3/4, side, expressions, phone-size test).</p></header>
<div class="strip">
<figure class="ref"><img src="refs/1-standing-full-body-LOCKED.jpg" alt="Ghost Boy locked design"><figcaption><b>GHOST BOY</b><br>locked reference<br><span>for scale and style</span></figcaption></figure>
{''.join(figs)}
</div>
<footer>These are code-drawn vector options. They show silhouette, costume, colour and personality, but they will look flatter than your painted art
(soft gradients and a thin outline only get part of the way). Once you pick, the painted look needs an image generator with the standing Ghost Boy as the style reference.</footer>
</body></html>'''
    return html


def main():
    os.makedirs(OUT, exist_ok=True)
    for (char, opt) in OPTIONS:
        name = f'{CHAR_NAME[char]}-option-{opt.lower()}.svg'
        with open(os.path.join(OUT, name), 'w') as f:
            f.write(sheet(char, opt))
        print('wrote', name)
    with open(os.path.join(ROOT, 'lineup-options.html'), 'w') as f:
        f.write(lineup_html())
    print('wrote lineup-options.html')


if __name__ == '__main__':
    main()
